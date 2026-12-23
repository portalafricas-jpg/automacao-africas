# Reels do Áfricas Play: "Resumo do dia" (todo dia, 19h) e "Resumo da semana" com 8 notícias (domingo, 19h).
# Monta o vídeo com as fotos das matérias, manchetes, transições e música (ffmpeg, gratuito)
# e publica no Facebook (vídeo) e no Instagram (Reels). Aprovado em 23/11/2026.

import glob
import html
import io
import json
import os
import random
import re
import subprocess
import tempfile
import time

import requests
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import redes as R

L, A = 1080, 1920            # vídeo em pé (9:16)
FPS = 30
DURACAO_GANCHO = 4.2         # capa (gancho): 2 s a mais, pedido em 23/11
DURACAO_TELA = 5.2           # segundos por matéria: ~4,8 s de texto parado (pedido em 23/11, total ~28 s)
TRANSICAO = 0.4
DURACAO_FINAL = 2.6          # tela final do Comente APP
BRILHO_MINIMO = 70           # abaixo disso (0 a 255) a foto é considerada escura
BRILHO_INUTIL = 25           # abaixo disso a foto está praticamente preta: não dá para clarear
PASTA_MUSICAS = os.path.join(R.PASTA, "musicas")
TRANSICOES = ["fade", "slideleft", "smoothleft", "circleopen", "slideup", "fadeblack", "wipeleft"]
ORDEM = {"breaking": 0, "alta": 1, "parceiro": 2, "nota7": 3}
DIAS_SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def log(t):
    R.log(t)


# ---------------- Escolha das matérias ----------------
def data_sp(iso):
    return datetime.fromisoformat(iso).astimezone(R.FUSO_SP)


_FICHAS = None


def ficha(post):
    """Ficha da matéria no robô do portal (estado/publicadas.json), achada pelo título. Não depende do site."""
    global _FICHAS
    if _FICHAS is None:
        _FICHAS = {}
        for m in R.ler_json(R.ARQ_PUBLICADAS, []):
            if m.get("titulo"):
                _FICHAS[R.normalizar(m["titulo"])] = m
    return _FICHAS.get(R.normalizar(post.get("titulo", "")), {})


def foto_ilustrativa(post):
    """Foto de banco (Unsplash etc.): num vídeo, a pessoa da foto vira 'a pessoa da notícia'.
    Não entra no Radar nem no Short (decisão de Washington em 29/11/2026)."""
    m = ficha(post)
    credito = (m.get("credito_imagem") or post.get("credito") or "").lower()
    return bool(m.get("imagem_banco") is True or "ilustrativa" in credito or "unsplash" in credito
                or "unsplash" in (m.get("imagem") or "") or "wikimedia" in credito or "wikip" in credito)


_IGNORAR_DOMINIO = {"www", "com", "br", "org", "net", "gov", "m", "amp", "news", "noticias", "api", "img", "images",
                    "imagens", "static", "cdn", "media", "thumb", "upload", "s2"}
_MESMA_FAMILIA = [("globo", "glbimg"), ("uol", "imguol"), ("terra", "trrsf"), ("estadao", "estadao")]
_PUBLICAS = ("ebc.com.br", "gov.br")  # 09/12/2026: Wikimedia e Wikipédia fora


def foto_de_outra_cobertura(post):
    """Trava 1 (29/11/2026): matéria sobre uma pessoa com foto tirada de OUTRO site (busca de 'outra cobertura')
    pode mostrar outra pessoa (caso Celo Dut). Essa foto não entra nos vídeos."""
    from urllib.parse import urlparse
    m = ficha(post)
    if not m.get("imagem") or not m.get("link"):
        return False
    if str(m.get("gente")).lower() != "true" and not (m.get("artista") or "").strip():
        return False                                   # não é matéria sobre uma pessoa
    hi = urlparse(m["imagem"]).netloc.lower()
    hl = urlparse(m["link"]).netloc.lower()
    if any(p in hi for p in _PUBLICAS) or "africas" in hi:
        return False
    tokens = [t for t in hl.replace("-", ".").split(".") if t not in _IGNORAR_DOMINIO and len(t) > 2]
    if any(t in hi for t in tokens):
        return False
    if any(a in hl and b in hi for a, b in _MESMA_FAMILIA):
        return False
    return True


def escolher(posts, dias, quantas, agora_sp, excluir=()):
    limite = agora_sp - timedelta(days=dias)
    if dias == 1:
        candidatas = [p for p in posts if not str(p.get("tipo") or "").startswith("reels") and p.get("publicado_em")
                      and R.dia_de_trabalho(data_sp(p["publicado_em"])) == R.dia_de_trabalho(agora_sp)]
    else:
        candidatas = [p for p in posts if not str(p.get("tipo") or "").startswith("reels") and p.get("publicado_em")
                      and data_sp(p["publicado_em"]) >= limite]
    vistos, unicas = set(), []
    for p in sorted(candidatas, key=lambda p: (ORDEM.get(p.get("prioridade"), 9), p["publicado_em"])):
        chave = R.normalizar(p["titulo"])
        if chave not in vistos and p.get("link") not in excluir:
            if foto_ilustrativa(p):
                print(f"Vídeo: pulei (foto ilustrativa de banco): {p['titulo'][:60]}", flush=True)
                continue
            if foto_de_outra_cobertura(p):
                print(f"Vídeo: pulei (foto de pessoa tirada de outro site): {p['titulo'][:60]}", flush=True)
                continue
            vistos.add(chave)
            unicas.append(p)
    return unicas[:quantas]


def brilho(img):
    return sum(img.convert("L").resize((64, 64)).getdata()) / 4096


def fotos_da_pagina(link):
    """Outras fotos oficiais da própria matéria (compartilhamento no Facebook e no X)."""
    try:
        pagina = R.baixar(link).decode("utf-8", errors="replace")
    except Exception:
        return []
    urls = re.findall(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', pagina) + \
        re.findall(r'<meta[^>]+content="([^"]+)"[^>]+property="og:image"', pagina) + \
        re.findall(r'<meta[^>]+name="twitter:image"[^>]+content="([^"]+)"', pagina)
    # só as fotos declaradas da própria matéria (as imagens soltas da página podem ser de outras matérias)
    vistos, saida = set(), []
    for u in urls:
        u = html.unescape(u)
        if u not in vistos and "logo" not in u.lower() and "icon" not in u.lower():
            vistos.add(u)
            saida.append(u)
    return saida[:6]


NAVEGADOR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/131.0 Safari/537.36", "Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
             "Referer": "https://www.africas.com.br/"}


def abrir(url):
    """Baixa a foto. Se o site devolver outra coisa (proteção contra muitos acessos), espera e tenta de novo
    como navegador comum, até 3 vezes."""
    import fotos   # plano B (29/11/2026): primeiro a cópia do GitHub, depois o site, guardando a cópia
    dados = fotos.obter(url)
    if dados:
        img = Image.open(io.BytesIO(dados)).convert("RGB")
        return img if img.width >= 400 and img.height >= 250 else None
    ultimo, dados = "", b""
    for tentativa in range(1, 3):
        try:
            if tentativa == 0:
                dados = R.baixar(url)
            else:
                time.sleep(4 * tentativa)
                with urllib.request.urlopen(urllib.request.Request(url, headers=NAVEGADOR), timeout=40) as r:
                    dados = r.read()
            img = Image.open(io.BytesIO(dados)).convert("RGB")
            fotos.registrar(url, dados)
            return img if img.width >= 400 and img.height >= 250 else None
        except Exception as e:
            ultimo = f"{str(e)[:80]}; começo da resposta: {dados[:60]!r}" if "dados" in locals() else str(e)[:120]
    log(f"Foto não baixou ({ultimo}): {url[-70:]}")
    return None


def nomes_no_titulo(titulo):
    """Nomes próprios do título (ex.: "Gaby Amarantos"), para buscar uma foto livre da pessoa."""
    return re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wáéíóúâêôãõç]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wáéíóúâêôãõç]+)+", titulo)


def foto_similar(post):
    """Foto livre parecida: a da pessoa citada no título (Wikipédia, licença livre).
    09/12/2026 (Washington): SUSPENSA. Wikipédia e Wikimedia Commons não entram em vídeo."""
    return None
    try:
        import robo
    except Exception:
        return None
    for nome in nomes_no_titulo(post["titulo"]):
        try:
            achou = robo.foto_da_pessoa(nome)
        except Exception:
            achou = None
        if achou and achou[0]:
            img = abrir(achou[0])
            if img is not None and brilho(img) >= BRILHO_INUTIL:
                log(f"Reels: foto quase preta trocada por foto livre de {nome}")
                return img
    return None


def foto_do_post(post):
    """Foto da matéria (tratamento de 28/11/2026): entre a foto principal e as outras fotos declaradas da própria
    matéria, fica a de melhor qualidade (nitidez, tamanho, brilho, sem print de rede social).
    Não troca por foto achada pelo nome na Wikipédia: pode ser outra pessoa com o mesmo nome (regra foto × nome)."""
    import tratamento_foto as TF
    if not TF.ligado():
        return foto_do_post_antigo(post)
    principal = abrir(post["foto"]) if post.get("foto") else None
    if principal is None:   # site bloqueado: foto da fonte original da mesma matéria (plano B, 29/11/2026)
        import fotos
        orig = fotos.original_pelo_titulo(post.get("titulo"))
        principal = abrir(orig) if orig else None
    candidatas = [principal]
    if principal is None or TF.fraca(principal) or brilho(principal) < BRILHO_MINIMO:
        for url in fotos_da_pagina(post["link"])[:4]:
            if url != post.get("foto"):
                candidatas.append(abrir(url))
    candidatas = [c for c in candidatas if c is not None and brilho(c) >= BRILHO_INUTIL]
    if not candidatas:
        log(f"Reels: sem foto legível; matéria fica fora do vídeo: {post['titulo'][:50]}")
        TF.registrar_fraca(post["titulo"], 0)
        return None
    return conferir_foto(TF.escolher(candidatas, post["titulo"]), post["titulo"])


FERRAMENTA_FOTO = {
    "name": "conferir_foto", "description": "Conferência editorial da foto antes do vídeo",
    "input_schema": {"type": "object", "properties": {
        "tem_pessoas": {"type": "boolean"},
        "tem_pessoa_negra": {"type": "boolean"},
        "pessoa_negra_em_destaque": {"type": "boolean", "description": "a pessoa negra já é a figura principal"},
        "caixa_pessoa_negra": {"type": "array", "items": {"type": "number"},
                               "description": "[x0, y0, x1, y1] de 0 a 1 da pessoa negra principal (rosto e tronco); vazio se não houver"},
        "card_ou_print": {"type": "boolean", "description": "card com texto grande, arte, cartaz ou print de rede social"}},
        "required": ["tem_pessoas", "tem_pessoa_negra", "pessoa_negra_em_destaque", "caixa_pessoa_negra", "card_ou_print"]}}
INSTRUCAO_FOTO = (
    "Você confere fotos para os vídeos do Áfricas Play, veículo de jornalismo negro. Olhe a foto e responda só o "
    "que se vê, sem tentar dizer quem é a pessoa. Regra editorial: quando há pessoas negras e brancas, o foco vai "
    "para a pessoa negra. Marque card_ou_print se a imagem for um card com texto grande, arte, cartaz, montagem "
    "ou print de rede social (fotos com uma legenda pequena ou logotipo discreto não contam).")


def conferir_foto(img, titulo):
    """Trava 2 (29/11/2026): o Claude olha a foto. Card ou print: fora. Foto com pessoas e nenhuma pessoa negra: fora.
    Pessoa negra fora de destaque: o recorte vertical passa a ser centrado nela. Se a conferência falhar, segue."""
    if img is None:
        return None
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return img
    try:
        import base64
        import json as _json
        p = img.copy()
        p.thumbnail((768, 768))
        b = io.BytesIO()
        p.save(b, "JPEG", quality=85)
        corpo = _json.dumps({"model": R.MODELO, "max_tokens": 400, "system": INSTRUCAO_FOTO,
                             "tools": [FERRAMENTA_FOTO], "tool_choice": {"type": "tool", "name": "conferir_foto"},
                             "messages": [{"role": "user", "content": [
                                 {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                              "data": base64.b64encode(b.getvalue()).decode()}},
                                 {"type": "text", "text": f"Manchete da matéria: {titulo}"}]}]}).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
            "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as r:
            resp = _json.loads(r.read().decode("utf-8"))
        d = next(x["input"] for x in resp.get("content", []) if x.get("type") == "tool_use")
    except Exception as e:
        log(f"Foto: conferência por IA falhou ({str(e)[:80]}); segue a foto escolhida.")
        return img
    if d.get("card_ou_print"):
        log(f"Foto: card ou print de rede social; matéria fica fora do vídeo: {titulo[:50]}")
        return None
    if d.get("tem_pessoas") and not d.get("tem_pessoa_negra"):
        log(f"Foto: nenhuma pessoa negra na foto; matéria fica fora do vídeo: {titulo[:50]}")
        return None
    caixa = d.get("caixa_pessoa_negra") or []
    if d.get("tem_pessoas") and not d.get("pessoa_negra_em_destaque") and len(caixa) == 4:
        x0, y0, x1, y1 = [max(0.0, min(1.0, float(c))) for c in caixa]
        largura = min(img.width, int(img.height * 9 / 16))
        if largura < img.width:
            cx = (x0 + x1) / 2 * img.width
            esq = int(max(0, min(img.width - largura, cx - largura / 2)))
            log(f"Foto: recorte centrado na pessoa negra: {titulo[:50]}")
            return img.crop((esq, 0, esq + largura, img.height))
    return img


def foto_do_post_antigo(post):
    """Modelo antigo (enquanto a chave do tratamento estiver desligada), sem a troca por nome na Wikipédia."""
    candidatas = [post["foto"]] if post.get("foto") else []
    melhor, melhor_brilho = None, -1
    for tentativa in range(2):
        for url in candidatas:
            img = abrir(url)
            if img is None:
                continue
            b = brilho(img)
            if b >= BRILHO_MINIMO:
                return img
            if b > melhor_brilho:
                melhor, melhor_brilho = img, b
        if tentativa == 0:
            candidatas = [u for u in fotos_da_pagina(post["link"]) if u not in candidatas]
    if melhor is None or melhor_brilho < BRILHO_INUTIL:
        log(f"Reels: sem foto legível; matéria fica fora do vídeo: {post['titulo'][:50]}")
        return None
    fator = min(1.9, (BRILHO_MINIMO + 20) / max(melhor_brilho, 15))
    return ImageEnhance.Contrast(ImageEnhance.Brightness(melhor).enhance(fator)).enhance(1.08)


# ---------------- Telas ----------------
def fundo_foto(foto, escurecer=0.85, inicio=0.30):
    img = R.cobrir(foto, L, A)
    img = ImageEnhance.Brightness(img).enhance(escurecer)
    return R.degrade_escuro(img, inicio=inicio)


FERRAMENTA_MANCHETES = {
    "name": "manchetes_curtas",
    "description": "Manchetes curtas para ler em 3 segundos no Reels, na mesma ordem dos títulos recebidos.",
    "input_schema": {"type": "object", "properties": {"manchetes": {"type": "array", "items": {"type": "string"}}},
                     "required": ["manchetes"]},
}
INSTRUCAO_MANCHETES = (
    "Você é editor do portal Áfricas (jornalismo negro). Para cada título, escreva uma manchete curta para um "
    "vídeo de Reels, lida em 3 segundos: no máximo 8 palavras e 50 caracteres. Mantenha o fato principal, o nome "
    "da pessoa ou do lugar quando houver, e não invente nada que não esteja no título. Português do Brasil, "
    "tom direto e popular, sem emoji, sem ponto final. Nunca use 'escravo' (use 'escravizado'). "
    "A manchete também é lida em voz alta por um locutor, então: escreva tudo por extenso, sem abreviações e sem "
    "siglas de estados, cidades ou países (São Paulo, não SP; Rio de Janeiro, não RJ; Estados Unidos, não EUA); "
    "todo número diz o que está contando (aos 75 anos, 110 anos, 10 mil pessoas), nunca um número solto. "
    "Se precisar, use até 9 palavras.")

ESTADOS = {"AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia", "CE": "Ceará",
           "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MT": "Mato Grosso",
           "MS": "Mato Grosso do Sul", "MG": "Minas Gerais", "PA": "Pará", "PB": "Paraíba", "PR": "Paraná",
           "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
           "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina", "SP": "São Paulo",
           "SE": "Sergipe", "TO": "Tocantins", "EUA": "Estados Unidos", "BH": "Belo Horizonte"}


def por_extenso(texto):
    """Rede de segurança para a narração: troca siglas de estados e cidades pelo nome completo."""
    import re as _re
    return _re.sub(r"\b(" + "|".join(ESTADOS) + r")\b", lambda m: ESTADOS[m.group(1)], texto)


def manchetes_curtas(titulos):
    """Pede ao Claude manchetes de até 8 palavras. Se der erro, usa os títulos originais."""
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return titulos
    try:
        corpo = json.dumps({
            "model": R.MODELO, "max_tokens": 800, "system": INSTRUCAO_MANCHETES,
            "messages": [{"role": "user", "content": "\n".join(f"{i}. {t}" for i, t in enumerate(titulos, 1))}],
            "tools": [FERRAMENTA_MANCHETES], "tool_choice": {"type": "tool", "name": "manchetes_curtas"},
        }).encode("utf-8")
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
            "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=90) as r:
            resposta = json.loads(r.read().decode("utf-8"))
        for bloco in resposta.get("content", []):
            if bloco.get("type") == "tool_use":
                curtas = bloco["input"].get("manchetes", [])
                if len(curtas) == len(titulos):
                    return [por_extenso(c.strip()) if c.strip() and len(c) <= 75 else t for c, t in zip(curtas, titulos)]
    except Exception as e:
        log(f"Reels: manchetes curtas falharam ({e}); usando os títulos originais.")
    return titulos


def tela_gancho(foto, semana, total, data_txt, etiqueta="RADAR"):
    """Primeiro quadro (vira a capa no YouTube Shorts): foto clara em cima e o gancho em letras grandes
    embaixo, no padrão das capas aprovado em 25/11."""
    img = Image.new("RGB", (L, A), R.COR_FUNDO)
    if foto is not None:
        # foto nítida em cima; embaixo, a cor da própria foto (sem desfoque e sem preto chapado, 25/11)
        # foto pequena ou borrada: nitidez e contraste antes de ampliar (ajuste de 25/11)
        topo = R.cobrir(foto, L, 1250)  # a foto já chega com nitidez (R.melhorar_foto)
        img = Image.new("RGB", (L, A), (30, 27, 25))  # preto leve, sempre o mesmo tom
        suave = Image.new("L", (1, 1250), 255)
        for y in range(850, 1250):
            suave.putpixel((0, y), int(255 * (1 - (y - 850) / 400)))
        img.paste(topo, (0, 0), suave.resize((L, 1250)))
        # escurece só o suficiente atrás do texto para a leitura
        mascara = Image.new("L", (1, A), 0)
        for y in range(A):
            mascara.putpixel((0, y), 0 if y < 700 else min(90, int(90 * (y - 700) / 400)))
        img = Image.composite(Image.new("RGB", (L, A), R.COR_FUNDO), img, mascara.resize((L, A)))
    d = ImageDraw.Draw(img)
    m = 90
    d.rectangle((0, 0, L, 14), fill=R.COR_AMARELO)
    R.colar_logo(img, m, 70, 300)
    y = 1000  # sem o selo do programa (pedido em 25/11): mais espaço para o gancho
    if semana:
        linhas = [(f"{total} NOTÍCIAS", R.COR_TEXTO, 140), ("PRETAS", R.COR_AMARELO, 140),
                  ("que marcaram", R.COR_TEXTO, 96), ("a semana", R.COR_TEXTO, 96)]
    else:
        linhas = [(f"{total} NOTÍCIAS", R.COR_TEXTO, 140), ("PRETAS", R.COR_AMARELO, 140),
                  ("que você precisa", R.COR_TEXTO, 96), ("saber", R.COR_TEXTO, 96)]
    for texto, cor, tam in linhas:
        f = R.fonte("extra", tam)
        while d.textlength(texto, font=f) > L - 2 * m and tam > 50:
            tam -= 4
            f = R.fonte("extra", tam)
        d.text((m, y), texto, font=f, fill=cor, stroke_width=3, stroke_fill=(0, 0, 0))
        y += tam * 1.12
    # sem data na capa: o vídeo é atemporal e vai para várias redes (a data fica na legenda e no título)
    return img


def fume(img, topo, forca=0.55):
    """Degradê suave: começa transparente bem acima da manchete e escurece aos poucos até o pé da tela.
    Sem faixa sólida, para a foto continuar aparecendo (ajuste pedido em 23/11)."""
    mascara = Image.new("L", (1, A))
    inicio = max(0, topo - 520)
    for y in range(A):
        v = 0.0 if y < inicio else ((y - inicio) / (A - inicio)) ** 1.15
        mascara.putpixel((0, y), int(255 * forca * v))
    preto = Image.new("RGB", (L, A), R.COR_FUNDO)
    return Image.composite(preto, img, mascara.resize((L, A)))


def tela_materia(foto, titulo, categoria, numero, total, cabecalho, data_txt):
    categoria = categoria or "Notícia"
    img = R.cobrir(foto, L, A) if foto is not None else Image.new("RGB", (L, A), R.COR_FUNDO)
    d = ImageDraw.Draw(img)
    m = 90
    # manchete (dentro da área segura do Reels: longe da legenda e dos botões)
    f, linhas = R.caber(d, titulo, "forte", 84, L - 2 * m - 60, 520)
    passo = f.size * 1.18
    y = 1480 - len(linhas) * passo
    img = fume(img, int(y - 110))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, L, 14), fill=R.COR_AMARELO)
    fcat = R.fonte("extra", 36)
    txt = categoria.upper()
    w = d.textlength(txt, font=fcat)
    d.rounded_rectangle((m, y - 90, m + w + 40, y - 30), radius=10, fill=R.COR_AMARELO)
    d.text((m + 20, y - 85), txt, font=fcat, fill=R.COR_FUNDO)
    for linha in linhas:
        d.text((m, y), linha, font=f, fill=R.COR_TEXTO, stroke_width=3, stroke_fill=(0, 0, 0))
        y += passo
    # rodapé: logo + "RESUMO DO DIA · 1/5"
    R.colar_logo(img, m, 1560, 300)
    frod = R.fonte("extra", 34)
    rodape = f"{cabecalho}  ·  {numero}/{total}"
    d.text((L - m - d.textlength(rodape, font=frod), 1568), rodape, font=frod, fill=R.COR_AMARELO)
    return img


# Chamadas da tela final: trocam a cada dia, para o vídeo não ficar com cara de robô.
CHAMADAS_FINAIS = [
    ("Quer ler as matérias", "completas?", "Receba os links no direct."),
    ("Quer saber mais?", "", "Os links chegam no seu direct."),
    ("Ficou curioso?", "", "A gente manda no seu direct."),
    ("Quer ler tudo?", "", "Receba os links no direct."),
]


def tela_final(variante=None, youtube=False):
    if variante is None:
        variante = datetime.now(R.FUSO_SP).timetuple().tm_yday % len(CHAMADAS_FINAIS)
    l1, l2, rodape = CHAMADAS_FINAIS[variante]
    if youtube:
        return tela_final_youtube(l1, l2)
    img = Image.new("RGB", (L, A), R.COR_FUNDO)
    d = ImageDraw.Draw(img)
    m = 110
    d.rectangle((0, 0, L, 14), fill=R.COR_AMARELO)
    R.colar_logo(img, m, 300, 420)
    fm = R.fonte("forte", 74)
    y = 600
    for linha in (l1, l2):
        if linha:
            d.text((m, y), linha, font=fm, fill=R.COR_TEXTO)
            y += 90
    y += 40
    d.text((m, y), "Comente", font=R.fonte("extra", 150), fill=R.COR_TEXTO)
    d.text((m, y + 160), "APP", font=R.fonte("extra", 280), fill=R.COR_AMARELO)
    d.text((m, y + 500), rodape, font=R.fonte("forte", 56), fill=R.COR_TEXTO)
    w1 = R.botao_loja(d, m, 1500, "DISPONÍVEL NO", "Google Play", 1.0)
    R.botao_loja(d, m + w1 + 30, 1500, "BAIXAR NA", "App Store", 1.0)
    return img


def tela_final_youtube(l1, l2):
    """No YouTube não há direct e o link da descrição do Shorts não é clicável: a chamada leva para o app."""
    img = Image.new("RGB", (L, A), R.COR_FUNDO)
    d = ImageDraw.Draw(img)
    m = 110
    d.rectangle((0, 0, L, 14), fill=R.COR_AMARELO)
    R.colar_logo(img, m, 300, 420)
    fm = R.fonte("forte", 74)
    y = 600
    for linha in (l1, l2):
        if linha:
            d.text((m, y), linha, font=fm, fill=R.COR_TEXTO)
            y += 90
    y += 40
    # link na descrição do Shorts não é clicável: a chamada leva para o app (29/11/2026)
    d.text((m, y), "APP", font=R.fonte("extra", 300), fill=R.COR_AMARELO)
    d.text((m, y + 330), "Áfricas Play", font=R.fonte("extra", 120), fill=R.COR_TEXTO)
    w1 = R.botao_loja(d, m, 1500, "DISPONÍVEL NO", "Google Play", 1.0)
    R.botao_loja(d, m + w1 + 30, 1500, "BAIXAR NA", "App Store", 1.0)
    return img


# ---------------- Montagem do vídeo (ffmpeg) ----------------
def montar_video(telas, musica, saida):
    pasta = tempfile.mkdtemp()
    entradas, filtros, duracoes = [], [], []
    for i, (img, dur) in enumerate(telas):
        caminho = os.path.join(pasta, f"t{i}.png")
        img.save(caminho)
        entradas += ["-i", caminho]
        quadros = int(dur * FPS)
        filtros.append(
            f"[{i}:v]scale={int(L * 1.12)}:{int(A * 1.12)},"
            f"zoompan=z='min(zoom+0.0003,1.04)':d={quadros}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":s={L}x{A}:fps={FPS},setsar=1,format=yuv420p[v{i}]")
        duracoes.append(dur)
    atual, offset = "v0", 0.0
    for i in range(1, len(telas)):
        offset += duracoes[i - 1] - TRANSICAO
        trans = TRANSICOES[(i - 1) % len(TRANSICOES)]
        filtros.append(f"[{atual}][v{i}]xfade=transition={trans}:duration={TRANSICAO}:offset={offset:.2f}[x{i}]")
        atual = f"x{i}"
    total = sum(duracoes) - TRANSICAO * (len(telas) - 1)
    n = len(telas)
    filtros.append(f"[{n}:a]atrim=0:{total:.2f},afade=t=in:d=0.5,afade=t=out:st={total - 1.8:.2f}:d=1.8,"
                   f"volume=0.85[a]")
    cmd = (["ffmpeg", "-y", "-v", "error"] + entradas + ["-i", musica, "-filter_complex", ";".join(filtros),
           "-map", f"[{atual}]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
           "-t", f"{total:.2f}", saida + ".bruto.mp4"])
    subprocess.run(cmd, check=True)
    import hyperframes_radar
    hyperframes_radar.volume_14(saida + ".bruto.mp4", saida)   # -14 LUFS em todos os vídeos (28/11/2026)
    os.remove(saida + ".bruto.mp4")
    return total


def radar_hyperframes_ligado():
    """Chave do visual novo do Radar (video-config.json). Só liga com o "sim" do Washington."""
    try:
        return bool(json.load(open(os.path.join(R.PASTA, "video-config.json"))).get("radar_hyperframes"))
    except Exception:
        return False


class SemNarracao(RuntimeError):
    """Vídeo de formato narrado sem narração: não publica (02/12/2026)."""


def narracao_ligada():
    """Chave da narração do Radar (video-config.json, aprovada em 29/11/2026)."""
    try:
        return bool(json.load(open(os.path.join(R.PASTA, "video-config.json"))).get("radar_narracao"))
    except Exception:
        return False


def fazer_video(posts, semana, agora_sp, saida, excluir=(), turno="noite", saida_yt=None):
    """Monta o vídeo. Devolve (lista de matérias usadas, duração) ou (None, 0) se não houver material."""
    quantas = 6 if semana else 5
    escolhidas, fotos = [], []
    for p in escolher(posts, 7 if semana else 1, quantas + 4, agora_sp, excluir):
        if len(escolhidas) == quantas:
            break
        foto = R.melhorar_foto(foto_do_post(p))
        if foto is not None:
            escolhidas.append(p)
            fotos.append(foto)
    if len(escolhidas) < (4 if semana else 3):
        log(f"Reels: só {len(escolhidas)} matérias; o vídeo fica para a próxima.")
        return None, 0
    if semana:
        cabecalho = "RADAR DA SEMANA"
        data_txt = f"{(agora_sp - timedelta(days=6)).strftime('%d/%m')} a {agora_sp.strftime('%d/%m/%Y')}"
    else:
        cabecalho = "RADAR"  # sem referência de tempo: o mesmo vídeo vai para YouTube, TikTok etc.
        data_txt = f"{DIAS_SEMANA[agora_sp.weekday()].capitalize()}, {agora_sp.strftime('%d/%m/%Y')}"
    telas = [(tela_gancho(fotos[0], semana, len(escolhidas), data_txt, cabecalho), DURACAO_GANCHO)]
    curtas = manchetes_curtas([p["titulo"] for p in escolhidas])
    escolhidas = [dict(p, curta=c) for p, c in zip(escolhidas, curtas)]  # a curta também vira título no YouTube
    for i, (p, foto, curta) in enumerate(zip(escolhidas, fotos, curtas), 1):
        log(f"Reels {i}: {curta}")
        telas.append((tela_materia(foto, curta, p.get("categoria", ""), i, len(escolhidas),
                                   cabecalho, data_txt), DURACAO_TELA))
    telas.append((tela_final(), DURACAO_FINAL))
    faixas = sorted(glob.glob(os.path.join(PASTA_MUSICAS, "noticias-*.mp3" if semana else "afrobeat-*.mp3"))) or \
        sorted(glob.glob(os.path.join(PASTA_MUSICAS, "*.mp3")))
    if not faixas:
        raise RuntimeError("nenhuma música na pasta musicas")
    musica = random.choice(faixas)
    duracao = None
    if radar_hyperframes_ligado():
        try:
            import hyperframes_radar
            karaoke = voz_ig = voz_yt = None
            if narracao_ligada():
                import narracao
                if narracao.disponivel():
                    pronta = narracao.preparar(escolhidas, os.path.join(os.path.dirname(saida), "narracao"),
                                               hyperframes_radar.T_GANCHO, hyperframes_radar.T_MATERIA,
                                               hyperframes_radar.T_FINAL, hyperframes_radar.VOZ_ATRASO)
                    if pronta:
                        karaoke, voz_ig, voz_yt = pronta
                        log("Reels: narração pronta.")
                else:
                    log("Reels: motor de voz não instalado nesta rodada; sai sem narração.")
            # Trava (02/12/2026, regra do Washington): formato narrado não sai sem narração.
            if narracao_ligada() and not voz_ig:
                raise SemNarracao("a narração não ficou pronta; o vídeo não sai só com música")
            duracao = hyperframes_radar.gerar(escolhidas, fotos, musica, saida, karaoke=karaoke, voz=voz_ig)
            log("Reels: montado no HyperFrames (visual novo).")
            if saida_yt:
                try:
                    hyperframes_radar.gerar(escolhidas, fotos, musica, saida_yt, youtube=True, karaoke=karaoke,
                                            voz=voz_yt)
                except Exception as e:
                    log(f"Versão do YouTube no HyperFrames falhou ({e}); o YouTube usa o vídeo normal.")
                    saida_yt = None
            log(f"Reels montado: {len(escolhidas)} matérias, {duracao:.0f}s, música {os.path.basename(musica)}")
            return escolhidas, duracao
        except SemNarracao:
            raise
        except Exception as e:
            log(f"Reels: HyperFrames falhou ({e}); usando o modelo antigo.")
    if narracao_ligada():
        # o modelo antigo não tem narração: com a narração ligada, melhor não publicar (02/12/2026)
        raise SemNarracao("o vídeo narrado não pôde ser montado; não sai versão muda")
    duracao = montar_video(telas, musica, saida)
    if saida_yt:
        try:
            montar_video(telas[:-1] + [(tela_final(youtube=True), DURACAO_FINAL)], musica, saida_yt)
        except Exception as e:
            log(f"Versão do YouTube falhou ({e}); o YouTube usa o vídeo normal.")
    log(f"Reels montado: {len(escolhidas)} matérias, {duracao:.0f}s, música {os.path.basename(musica)}")
    return escolhidas, duracao


def legenda(escolhidas, semana, agora_sp, turno="noite"):
    if semana:
        topo = f"📅 A semana em {len(escolhidas)} notícias: as notícias pretas que marcaram a semana no Áfricas Play."
    elif turno == "meio":
        topo = f"☀️ As primeiras notícias pretas do dia, {DIAS_SEMANA[agora_sp.weekday()]}, {agora_sp.strftime('%d/%m')}."
    else:
        topo = (f"🌆 Mais notícias pretas que marcaram {'este' if agora_sp.weekday() >= 5 else 'esta'} "
                f"{DIAS_SEMANA[agora_sp.weekday()]}, {agora_sp.strftime('%d/%m')}.")
    lista = "\n".join(f"{i}. {p['titulo']}" for i, p in enumerate(escolhidas, 1))
    tags = "#ÁfricasPlay #NotíciasPretas #CulturaNegra " + ("#ResumoDaSemana" if semana else "#ResumoDoDia")
    return f"{topo}\n\n{lista}\n\n👉🏿 Quer ler as matérias completas? Comente APP que a gente te manda os links no direct.\n📲 Manda pra quem precisa saber.\n\n{tags}"


# ---------------- Publicação ----------------
def publicar_instagram(caminho, texto, token, ig, colaboradores=(), capa_url=None):
    """Envio direto do arquivo ao Instagram (upload resumível, o caminho oficial para Reels)."""
    tamanho = os.path.getsize(caminho)
    dados = {"media_type": "REELS", "upload_type": "resumable", "caption": texto,
             "share_to_feed": "true", "thumb_offset": "800"}
    if colaboradores:
        dados["collaborators"] = json.dumps(list(colaboradores))
    if capa_url:  # capa escolhida (Araraquara News, 23/12/2026): é a imagem da grade do perfil
        dados["cover_url"] = capa_url
    c = R.meta("POST", f"{ig}/media", token, dados)
    with open(caminho, "rb") as f:
        r = requests.post(c["uri"], data=f.read(), timeout=300, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(tamanho)})
    if r.status_code >= 300:
        raise R.ErroMeta(f"o envio do vídeo ao Instagram falhou ({r.status_code}: {r.text[:200]})")
    inicio = time.time()
    while time.time() - inicio < 600:
        info = R.meta("GET", c["id"], token, {"fields": "status_code,status"})
        st = info.get("status_code")
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            raise R.ErroMeta(f"o Instagram recusou o vídeo ({info.get('status', st)})")
        time.sleep(10)
    else:
        raise R.ErroMeta("o Instagram demorou demais para processar o vídeo")
    midia = R.meta("POST", f"{ig}/media_publish", token, {"creation_id": c["id"]})["id"]
    try:
        link = R.meta("GET", midia, token, {"fields": "permalink"}).get("permalink", "")
    except R.ErroMeta:
        link = ""
    return midia, link


def publicar_facebook(caminho, texto, token, pagina):
    with open(caminho, "rb") as f:
        r = R.meta("POST", f"{pagina}/videos", token, {"description": texto, "published": "true"},
                   {"source": ("reels.mp4", f, "video/mp4")}, tentativas=1)
    try:  # LinkedIn da página do Áfricas (16/12/2026): o mesmo Reels; só age se estiver ligado
        import linkedin_pagina
        linkedin_pagina.publicar_reels(caminho, texto)
    except BaseException as e:
        R.log(f"  LinkedIn (página): {e}")
    return r["id"]


def fazer_e_publicar(posts, semana, token, pagina, ig, estado=None, hoje=None, turno="noite", excluir=(),
                     publicar_as=None, so_youtube=False):
    """Instagram primeiro; o Facebook só depois que o Instagram der certo, e uma vez por dia (sem duplicar).
    publicar_as: minuto do dia (horário de São Paulo) em que o vídeo pode ir ao ar; o robô monta antes e espera."""
    estado = estado if estado is not None else {}
    agora_sp = R.agora_sp()
    saida = os.path.join(tempfile.mkdtemp(), "reels.mp4")
    saida_yt = os.path.join(os.path.dirname(saida), "reels-youtube.mp4")
    escolhidas, _ = fazer_video(posts, semana, agora_sp, saida, excluir, turno, saida_yt)
    if not escolhidas:
        return None
    if publicar_as is not None:
        agora = R.agora_sp()
        falta = publicar_as * 60 - (agora.hour * 3600 + agora.minute * 60 + agora.second)
        if 0 < falta <= 40 * 60:
            log(f"Reels pronto; esperando {falta // 60} min para publicar no horário.")
            time.sleep(falta)
    if so_youtube:   # Radar do meio-dia: só no YouTube (decisão de 29/11/2026)
        video_yt = publicar_no_youtube(saida_yt if os.path.exists(saida_yt) else saida,
                                       escolhidas, semana, agora_sp, turno, estado, hoje)
        if not video_yt:
            raise RuntimeError("o Short do meio-dia não subiu no YouTube")
        log(f"SHORT DO MEIO-DIA PUBLICADO NO YOUTUBE: https://youtube.com/shorts/{video_yt}")
        return {"tipo": "reels_youtube", "titulo": f"Radar do meio-dia {agora_sp.strftime('%d/%m')} (só YouTube)",
                "link": "https://www.africas.com.br",
                "links": [{"titulo": p["titulo"], "link": p["link"]} for p in escolhidas],
                "yt_video": video_yt, "prioridade": "reels", "publicado_em": datetime.now(timezone.utc).isoformat()}
    texto = legenda(escolhidas, semana, agora_sp, turno)
    midia, link = publicar_instagram(saida, texto, token, ig)
    titulo = ("Resumo da semana" if semana else "Radar do meio-dia" if turno == "meio" else "Resumo do dia") + f" {agora_sp.strftime('%d/%m')}"
    log(f"REELS PUBLICADO: {titulo} {link}")
    video_yt = publicar_no_youtube(saida_yt if os.path.exists(saida_yt) else saida,
                                   escolhidas, semana, agora_sp, turno, estado, hoje)
    video_fb = ""
    chave_fb = "reels_fb_dia" if turno == "noite" else f"reels_fb_{turno}"
    if estado.get(chave_fb) != hoje:
        try:
            video_fb = publicar_facebook(saida, texto, token, pagina)
            estado[chave_fb] = hoje
            log("Reels publicado também no Facebook.")
        except Exception as e:
            log(f"Reels no Facebook falhou: {e}")
    return {"tipo": "reels", "titulo": titulo, "link": "https://www.africas.com.br",
            "links": [{"titulo": p["titulo"], "link": p["link"]} for p in escolhidas],
            "ig_media": midia, "ig_link": link, "fb_post": video_fb, "yt_video": video_yt, "prioridade": "reels",
            "publicado_em": datetime.now(timezone.utc).isoformat()}


def texto_youtube(escolhidas, semana, agora_sp, turno):
    """Título (até 60 caracteres) e descrição pesquisáveis, sem data: o vídeo fica no ar por muito tempo."""
    manchete = (escolhidas[0].get("curta") or escolhidas[0]["titulo"]).strip()
    if len(manchete) > 60:
        manchete = manchete[:59].rsplit(" ", 1)[0].rstrip(" ,.:;-–") + "…"
    titulo = manchete
    lista = "\n".join(f"{i}. {p['titulo']}\n{p['link']}" for i, p in enumerate(escolhidas, 1))
    descricao = ("Notícias pretas: as principais pautas da população negra no Brasil e no mundo, "
                 f"no Radar do Áfricas Play.\n\n{lista}\n\n"
                 + youtube_links() + "\n\n"
                 "#NotíciasPretas #ÁfricasPlay #CulturaNegra #Shorts")
    tags = ["notícias pretas", "Áfricas Play", "população negra", "cultura negra", "movimento negro",
            "igualdade racial", "notícias", "Radar Áfricas"]
    return titulo, descricao, tags


def youtube_links():
    import youtube
    return youtube.bloco_links("🔔 Inscreva-se no canal para receber o Radar.")


def publicar_no_youtube(saida, escolhidas, semana, agora_sp, turno, estado, hoje):
    """Envia o mesmo vídeo como Shorts. Uma vez por turno por dia; falha aqui não atrapalha as outras redes."""
    try:
        import youtube
    except Exception as e:
        log(f"YouTube indisponível: {e}")
        return ""
    chave = f"yt_{turno}"
    if not youtube.configurado() or (estado is not None and estado.get(chave) == hoje):
        return ""
    try:
        titulo, descricao, tags = texto_youtube(escolhidas, semana, agora_sp, turno)
        vid, priv = youtube.enviar_video(saida, titulo, descricao, tags)
        if estado is not None:
            estado[chave] = hoje
        log(f"Reels enviado também ao YouTube: https://youtu.be/{vid} (situação: {priv})")
        try:
            if priv != "ja_enviado":
                youtube.adicionar_na_playlist(vid, "Radar")
                log("Vídeo colocado na playlist Radar do YouTube.")
        except Exception as e:
            log(f"Playlist Radar falhou: {e}")
        if priv != "ja_enviado":   # mesmo vídeo do Shorts vai para a mesa do TikTok (16/12/2026)
            import tiktok
            tiktok.na_fila(saida, tiktok.legenda(titulo), "Radar", f"radar-{vid}")
        return vid
    except Exception as e:
        log(f"Envio ao YouTube falhou: {e}")
        return ""


def teste(semana=False):
    """Só monta o vídeo (não publica) e guarda em ensaio/reels-teste.mp4."""
    posts = R.ler_json(R.ARQ_POSTS, [])
    os.makedirs(R.PASTA_ENSAIO, exist_ok=True)
    saida = os.path.join(R.PASTA_ENSAIO, "reels-semana-teste.mp4" if semana else "reels-teste.mp4")
    escolhidas, dur = fazer_video(posts, semana, R.agora_sp(), saida)
    if escolhidas:
        print(legenda(escolhidas, semana, R.agora_sp()))


if __name__ == "__main__":
    import sys
    teste(semana="semana" in sys.argv)
