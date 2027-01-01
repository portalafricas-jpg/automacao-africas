"""Redes sociais do Araraquara News (16/12/2026, pedido do Washington: sair do dlvr.it).

Regra de ouro (igual ao Áfricas): só vai para as redes o que aparece no RSS GERAL do site
(www.araraquaranews.com.br/noticias.xml). Estar no RSS = já publicado. Nunca publica a partir do banco do robô.
Vale também para o que entra direto no site (funerárias, assessorias que digitam no painel).

Imagem (araraquara/REGRAS-REDES.md):
  - normal: arte de post do site no feed e arte de story no story;
  - falecimento OU foto original com texto escrito: NUNCA as artes do site (tarja e título por cima);
    usa a foto ORIGINAL da matéria (feed e story), inteira e sem nada por cima, em foto única e em carrossel;
  - sem foto utilizável: não publica, fica como pendência.

Redes: Instagram @araraquara_news (feed + story), Facebook AraraquaraNews e Facebook "Portal Cidade, Araraquara"
(chamada própria). Cada rede tem modo em araraquara/redes-an-config.json: "desligado", "ensaio" (monta e mostra,
não publica) ou "publicar". Registro por matéria em araraquara/estado/redes-an.json (nunca duplica).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import html as H
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mesmo_fato  # noqa: E402  protocolo anti-repetição v2 (17/12/2026)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import olho  # noqa: E402  (confere a foto antes de usar)
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import legenda_interesse as interesse  # noqa: E402  regra única das legendas (22/12/2026)

PASTA = os.path.dirname(os.path.abspath(__file__))
RSS = "https://www.araraquaranews.com.br/noticias.xml"
ARQ_CONFIG = os.path.join(PASTA, "redes-an-config.json")
ARQ_ESTADO = os.path.join(PASTA, "estado", "redes-an.json")
ARQ_ENSAIO = os.path.join(PASTA, "previas", "redes-an-ensaio.json")
API = "https://graph.facebook.com/v26.0/"
MODELO = "claude-haiku-5-5"
SP = timezone(timedelta(hours=-3))
UA = {"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"}
POR_RODADA = 3            # no máximo 3 matérias novas por rodada (a cada 15 min), para não despejar tudo de uma vez
INTERVALO_MIN = 12        # minutos mínimos entre dois posts no feed do Instagram (breaking pula)
FALECIMENTO = re.compile(r"falec|vel[oó]rio|sepultament|nota de pesar|enterro|luto oficial|óbito|obito", re.I)
BREAKING = re.compile(r"urgente|agora:|ao vivo|interditad|incêndio|incendio|acidente grave|morre|morte", re.I)


def log(t):
    print(t, flush=True)


def ler(arq, padrao):
    try:
        return json.load(open(arq, encoding="utf-8"))
    except Exception:
        return padrao


def gravar(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    json.dump(dados, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in t if not unicodedata.combining(c))).strip()


# ---------------------------------------------------------------- RSS do site
def desembaralhar(t):
    """O RSS do site às vezes entrega acento embaralhado ("Assa√≠" no lugar de "Assaí"): conserta (22/12/2026)."""
    def troca(m):
        try:
            return m.group(0).encode("mac_roman").decode("utf-8")
        except Exception:
            return m.group(0)
    return re.sub("[√¬‚][^\\s\\w<>]{0,2}|√\\w", troca, t or "")


def campo(it, *nomes):
    for n in nomes:
        m = re.search(rf"<{n}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{n}>", it, re.S)
        if m and m.group(1).strip():
            return H.unescape(m.group(1).strip())
    return ""


def atributo(it, tag, attr="url"):
    m = re.search(rf"<{tag}[^>]*\b{attr}=\"([^\"]+)\"", it)
    return H.unescape(m.group(1)) if m else ""


def ler_rss():
    for vez in range(3):      # às vezes o site responde vazio: espera um pouco e pede de novo (24/12/2026)
        r = requests.get(RSS, timeout=40, headers=UA)
        x = desembaralhar(r.content.decode("utf-8", "replace"))
        if "<item>" in x:
            break
        log(f"RSS do site veio sem matérias (resposta {r.status_code}, {len(x)} letras): {re.sub(chr(92)+chr(115)+chr(43), chr(32), x)[:260]}")
        if vez < 2:
            time.sleep(25)
    itens = []
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        conteudo = campo(it, "content:encoded")
        imgs = re.findall(r"<img[^>]+src=\"([^\"]+)\"", conteudo)
        itens.append({
            "titulo": campo(it, "title"), "link": campo(it, "link"), "resumo": re.sub(r"<[^>]+>", " ", campo(it, "description")).strip(),
            "texto": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", conteudo)).strip(),
            "categoria": campo(it, "category"), "data": campo(it, "pubDate"),
            "foto": atributo(it, "media:content") or atributo(it, "enclosure") or (imgs[0] if imgs else ""),
            "arte_post": campo(it, "social:image"), "arte_story": campo(it, "social:storyImage"),
            "autor": campo(it, "dc:creator"), "publicou": campo(it, "dc:publisher"),
            "credito": campo(it, "media:description"),
            "fotos": list(dict.fromkeys([u for u in [atributo(it, "media:content")] + imgs if u])),
        })
    return itens, x


# ---------------------------------------------------------------- imagem
def tem_texto(url):
    """Lê o texto escrito na foto (tesseract, grátis, no GitHub). Considera 'com texto' a partir de 5 palavras."""
    if not url:
        return False, 0
    try:
        arq = os.path.join(tempfile.gettempdir(), "an-foto")
        open(arq, "wb").write(requests.get(url, timeout=40, headers=UA).content)
        out = subprocess.run(["tesseract", arq, "-", "-l", "por", "--psm", "11"], capture_output=True, text=True, timeout=60).stdout
        palavras = [p for p in re.findall(r"[A-Za-zÀ-ú]{3,}", out)]
        return len(palavras) >= 5, len(palavras)
    except Exception as e:
        log(f"  (não deu para ler o texto da foto: {type(e).__name__})")
        return False, 0


def proporcao_ok(url):
    """O feed do Instagram só aceita de 4:5 (em pé) a 1,91:1 (deitada)."""
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(requests.get(url, timeout=40, headers=UA).content))
        r = im.width / im.height
        return 0.8 <= r <= 1.91
    except Exception:
        return False


def encaixar_no_feed(m):
    """Correção (19/12/2026): foto com texto ou falecimento fora da proporção do feed (4:5 a 1,91:1) não ficava
    em lugar nenhum além do story. Agora a imagem vai INTEIRA, sem corte e sem nada por cima, centralizada numa
    tela 1080x1350 com fundo da própria foto desfocado e escurecido. Devolve o endereço público ou None."""
    try:
        import io
        from PIL import Image, ImageFilter, ImageEnhance
        bruta = Image.open(io.BytesIO(requests.get(m["foto"], timeout=40, headers=UA).content)).convert("RGB")
        larg, alt = 1080, 1350
        esc = max(larg / bruta.width, alt / bruta.height)
        fundo = bruta.resize((int(bruta.width * esc) + 1, int(bruta.height * esc) + 1))
        fundo = fundo.crop(((fundo.width - larg) // 2, (fundo.height - alt) // 2,
                            (fundo.width - larg) // 2 + larg, (fundo.height - alt) // 2 + alt))
        fundo = ImageEnhance.Brightness(fundo.resize((larg // 4, alt // 4)).filter(ImageFilter.GaussianBlur(12))
                                        .resize((larg, alt))).enhance(0.45)
        k = min(larg / bruta.width, alt / bruta.height)
        frente = bruta.resize((max(1, int(bruta.width * k)), max(1, int(bruta.height * k))), Image.LANCZOS)
        fundo.paste(frente, ((larg - frente.width) // 2, (alt - frente.height) // 2))
        return hospedar([(norm(m["titulo"]).replace(" ", "-")[:60] + "-inteira", fundo)], "Araraquara News: foto inteira no feed")[0]
    except Exception as e:
        log(f"  foto inteira para o feed não montada ({type(e).__name__}: {e})")
    return None


def escolher_imagem(m):
    falec = bool(FALECIMENTO.search(m["titulo"] + " " + m["categoria"] + " " + m["texto"][:400]))
    com_texto, n = tem_texto(m["foto"])
    # Correção (22/12/2026): placa ou painel ao fundo não é cartaz. O robô olha a imagem quando há letras nela.
    if not falec and m["foto"] and n >= 2:
        visto = olho.e_cartaz(m["foto"])
        if visto is not None:
            com_texto = visto
    if falec or com_texto:
        motivo = "falecimento" if falec else f"foto com texto escrito ({n} palavras)"
        if not m["foto"]:
            return None, None, motivo + ": sem foto original"
        feed = m["foto"] if proporcao_ok(m["foto"]) else encaixar_no_feed(m)
        return feed, m["foto"], motivo + ": usa a foto original" + ("" if feed else " (fora da proporção do feed: só story)")
    feed = m["arte_post"] or (m["foto"] if m["foto"] and proporcao_ok(m["foto"]) else None)
    story = m["arte_story"] or m["foto"] or None
    return feed, story, "arte do site" if m["arte_post"] else "foto original (sem arte do site)"


# ---------------------------------------------------------------- capa com título (17/12/2026)
# Defeito de 17/12 (post do Edinho): foto com texto ia crua como 1ª tela, sem título nem abertura.
# Regra: quando a arte do site não pode ser usada (foto com texto ou falecimento), o robô monta a CAPA
# PRÓPRIA: foto original em cima (sem nada por cima dela), faixa preta embaixo com o título em branco
# e o vermelho da marca. DESLIGADA em 17/12/2026 (18h): imagem com texto e falecimento vão sempre inteiras.
RAW_MIDIA = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/midia"


def desenhar_capa(foto_url, titulo):
    sys.path.insert(0, os.path.dirname(PASTA))
    import io
    import redes as R
    from PIL import Image, ImageDraw
    larg, alt = 1080, 1350
    alt_foto = 800
    bruta = Image.open(io.BytesIO(requests.get(foto_url, timeout=40, headers=UA).content))
    foto = R.cobrir(R.melhorar_foto(bruta), larg, alt_foto)
    img = Image.new("RGB", (larg, alt), R.COR_FUNDO)
    img.paste(foto, (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, alt_foto, larg, alt_foto + 14), fill=R.COR_VERMELHO)
    m = 80
    fr = R.fonte("forte", 34)
    d.text((m, alt_foto + 50), "ARARAQUARA NEWS", font=fr, fill=R.COR_VERMELHO)
    topo = alt_foto + 110
    f, linhas = R.caber(d, titulo, "extra", 76, larg - 2 * m, alt - topo - 70)
    y = topo
    for linha in linhas:
        d.text((m, y), linha, font=f, fill=R.COR_TEXTO)
        y += f.size * 1.18
    return img


def hospedar(pecas, msg="Araraquara News: telas"):
    """pecas = [(nome, imagem)]. Guarda no galho 'midia' (apagado em 7 dias) e devolve os endereços públicos
    na mesma ordem (None no lugar da que falhar)."""
    raiz = os.path.dirname(PASTA)
    rels = []
    for nome, img in pecas:
        # 23/12/2026: nomes iguais (ex.: "-inteira" de várias fotos) sobrescreviam o mesmo arquivo e o carrossel repetia uma foto
        import hashlib
        marca = hashlib.md5(img.tobytes()).hexdigest()[:10]
        rel = f"araraquara/capas/{nome}-{marca}.jpg"
        os.makedirs(os.path.join(raiz, os.path.dirname(rel)), exist_ok=True)
        img.save(os.path.join(raiz, rel), "JPEG", quality=90)
        rels.append(rel)
    subprocess.run(["bash", os.path.join(raiz, "guardar_midia.sh"), msg, *rels], check=True, timeout=240)
    urls = []
    for rel in rels:
        url = f"{RAW_MIDIA}/{rel}"
        ok = False
        for _ in range(40):   # espera o endereço público responder antes de entregar à Meta (o raw demora a aparecer)
            try:
                if requests.head(url, timeout=20).status_code == 200:
                    ok = True
                    break
            except Exception:
                pass
            time.sleep(5)
        urls.append(url if ok else None)
    return urls


def capa_titulo(m):
    """Capa com título; devolve o endereço público ou None se falhar."""
    if not m.get("foto"):
        return None
    try:
        img = desenhar_capa(m["foto"], m["titulo"])
        return hospedar([(norm(m["titulo"]).replace(" ", "-")[:60] + "-capa", img)], "Araraquara News: capa")[0]
    except Exception as e:
        log(f"  capa com título não montada ({type(e).__name__}: {e})")
    return None


# ---------------------------------------------------------------- telas com texto nas outras fotos (17/12/2026)
# Pedido do Washington: no carrossel, as fotos depois da capa não ficam "foto por foto" quando a matéria tem
# conteúdo. Cada uma ganha fundo levemente escurecido e texto no rodapé: uma FALA de quem aparece na matéria
# (entre aspas, com o nome) ou um NÚMERO grande com o que ele conta. Sem conteúdo bom, a foto vai limpa.
# Nada inventado: fala tem de estar no texto da matéria e número tem de aparecer na matéria.
FERRAMENTA_TELAS = {
    "name": "telas_fotos",
    "description": "Textos para as telas de foto do carrossel.",
    "input_schema": {"type": "object", "properties": {"telas": {"type": "array", "maxItems": 8, "items": {
        "type": "object", "properties": {
            "tipo": {"type": "string", "enum": ["fala", "numero"]},
            "texto": {"type": "string", "description": "fala: trecho copiado da matéria, até 110 caracteres, sem aspas. numero: só o número como aparece (ex.: 12 milhões, R$ 3,5 milhões, 40%)."},
            "apoio": {"type": "string", "description": "fala: SÓ o nome de quem disse e, se couber, o cargo curto (até 40 caracteres; nunca 'Segundo a assessoria...'). numero: o que o número conta, até 90 caracteres."}},
        "required": ["tipo", "texto", "apoio"]}}}, "required": ["telas"]}}
INSTRUCAO_TELAS = """Você prepara textos curtos para as telas de foto de um carrossel do Instagram do Araraquara News.
Para cada tela, escolha o que a matéria tem de mais forte:
- "fala": uma frase dita por alguém na matéria (copie as palavras exatas do texto, até 110 caracteres) e o nome de quem disse;
- "numero": um número marcante da matéria (dinheiro, quantidade, porcentagem, vagas, obras) e, em "apoio", o que ele conta.
Alterne fala e número quando der. Cada tela com conteúdo diferente. Número sempre em algarismo ("2", "12 milhões"),
nunca por extenso ("dois"); em "apoio", o assunto que ele conta, uma palavra ou duas ("assassinatos", "presos"). NUNCA invente fala, nome ou número:
só o que está escrito na matéria. Se a matéria não tiver material, devolva menos telas ou a lista vazia."""


def textos_telas(m, quantas, so_numeros=False):
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave or quantas < 1:
        return []
    fonte = f"{m['titulo']}\n{m['resumo']}\n{m['texto'][:7000]}"
    corpo = {"model": MODELO, "max_tokens": 900, "system": INSTRUCAO_TELAS,
             "messages": [{"role": "user", "content": f"Quero até {quantas} telas" + (" e todas do tipo numero" if so_numeros else "") + f".\nTítulo: {m['titulo']}\n"
                                                     f"Linha fina: {m['resumo']}\n\nTexto da matéria:\n{m['texto'][:7000]}"}],
             "tools": [FERRAMENTA_TELAS], "tool_choice": {"type": "tool", "name": "telas_fotos"}}
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", json=corpo, timeout=90,
                          headers={"x-api-key": chave, "anthropic-version": "2023-06-01"}).json()
        telas = next(b["input"] for b in r.get("content", []) if b.get("type") == "tool_use").get("telas") or []
    except Exception as e:
        log(f"  textos das telas: Claude falhou ({type(e).__name__}); fotos vão limpas")
        return []
    base = norm(fonte)
    boas = []
    for t in telas:
        texto, apoio = (t.get("texto") or "").strip().strip('"“”'), (t.get("apoio") or "").strip()
        if not texto or not apoio:
            continue
        if numeros_inventados(texto + " " + apoio, fonte):
            log(f"  tela recusada (número que não está na matéria): {texto[:50]}")
            continue
        if t.get("tipo") == "fala" and norm(texto) not in base:
            log(f"  tela recusada (fala que não está escrita na matéria): {texto[:50]}")
            continue
        if t.get("tipo") == "fala":
            apoio = re.sub(r"^(segundo|de acordo com|conforme)\s+(a\s+)?", "", apoio, flags=re.I).strip()
            if len(apoio) > 45:   # nome cortado no meio não sai: corta na última palavra inteira
                apoio = apoio[:45].rsplit(" ", 1)[0].rstrip(",;- ")
        if so_numeros and t.get("tipo") != "numero":
            continue
        boas.append({"tipo": t.get("tipo"), "texto": texto, "apoio": apoio})
    return boas[:quantas]


NUMERO_FORTE = re.compile(
    r"%|por cento|R\$\s?\d|\d[\d.,]*\s*(mil\b|milh|bilh)"
    r"|(?<![\d/:.,])(?!(?:19|20)\d\d\b)\d{2,}(?![\d/:h]|[.,]\d)", re.I)


def tem_numeros(texto):
    """Só números fortes (Washington, 26/12): porcentagem, dinheiro, mil/milhão, ou quantidade de dois dígitos ou mais; sem datas, horas e anos."""
    return bool(NUMERO_FORTE.search(texto or ""))


def telas_numeros(m, capa):
    """Carrossel com números grandes (Washington, 26/12): matéria com número e só uma foto usa a capa de fundo
    e monta telas de número. Devolve os endereços das telas ou lista vazia."""
    if not capa or not tem_numeros(m.get("texto", "") + " " + m.get("resumo", "")):
        return []
    itens = textos_telas(m, 3, so_numeros=True)
    if len(itens) < 2:
        return []
    base = norm(m["titulo"]).replace(" ", "-")[:50]
    pecas = []
    for i, item in enumerate(itens):
        try:
            pecas.append((f"{base}-numero{i + 1}", desenhar_tela_texto(capa, item, m.get("credito", ""))))
        except Exception as e:
            log(f"  tela de número {i + 1} sem texto ({type(e).__name__})")
    if len(pecas) < 2:
        return []
    try:
        urls = hospedar(pecas)
    except Exception as e:
        log(f"  telas de número não guardadas ({type(e).__name__})")
        return []
    return [u for u in urls if u]


def desenhar_tela_texto(foto_url, item, credito):
    sys.path.insert(0, os.path.dirname(PASTA))
    import io
    import redes as R
    from PIL import Image, ImageDraw, ImageEnhance
    larg, alt = 1080, 1350
    bruta = Image.open(io.BytesIO(requests.get(foto_url, timeout=40, headers=UA).content))
    img = R.cobrir(R.melhorar_foto(bruta), larg, alt)
    img = ImageEnhance.Brightness(img).enhance(0.82)
    img = R.degrade_escuro(img, inicio=0.35)
    d = ImageDraw.Draw(img)
    m = 80
    if item["tipo"] == "numero":
        f, linhas = R.caber(d, item["texto"], "extra", 190, larg - 2 * m, 420, entrelinha=1.02)
        fa, la = R.caber(d, item["apoio"], "forte", 54, larg - 2 * m, 140)
        y = alt - 130 - len(la) * fa.size * 1.18 - 20 - len(linhas) * f.size * 1.02
        for linha in linhas:
            d.text((m, y), linha, font=f, fill=R.COR_AMARELO, stroke_width=3, stroke_fill=(0, 0, 0))
            y += f.size * 1.02
        y += 20
        for linha in la:
            d.text((m, y), linha, font=fa, fill=R.COR_TEXTO)
            y += fa.size * 1.18
    else:
        texto = item["texto"] if item["tipo"] == "titulo" else f"“{item['texto']}”"
        if item["tipo"] == "titulo" and item.get("data"):
            # data do evento grande em cima, no padrão dos números (Washington, 28/12/2026)
            fd, ld = R.caber(d, item["data"], "extra", 150, larg - 2 * m, 260, entrelinha=1.02)
            yd = 110
            for linha in ld:
                d.text((m, yd), linha, font=fd, fill=R.COR_AMARELO, stroke_width=3, stroke_fill=(0, 0, 0))
                yd += fd.size * 1.02
        f, linhas = R.caber(d, texto, "forte", 64, larg - 2 * m - 36, 420)
        passo = f.size * 1.18
        fa = R.fonte("media", 36)
        y0 = alt - 130 - len(linhas) * passo - 60
        d.rectangle((m, y0 + 6, m + 10, y0 + len(linhas) * passo), fill=R.COR_AMARELO)
        y = y0
        for linha in linhas:
            d.text((m + 36, y), linha, font=f, fill=R.COR_TEXTO, stroke_width=2, stroke_fill=(0, 0, 0))
            y += passo
        d.text((m + 36, y + 14), item["apoio"], font=fa, fill=R.COR_AMARELO)
    if credito:
        fc = R.fonte("media", 26)
        txt = f"Foto: {credito}"
        d.text((larg - m - d.textlength(txt, font=fc), alt - 60), txt, font=fc, fill=R.COR_CINZA)
    return img


def telas_agenda(m, capa, originais):
    """Agenda (Washington, 28/12/2026): tela 1 = arte do site, limpa; da tela 2 em diante, cada foto original
    com o nome do evento por cima, no mesmo padrão de letra das telas de fala. Foto sem nome na fonte não entra."""
    titulos = {t.get("foto"): t for t in m.get("telas_titulos", []) if t.get("foto")}
    saida = []
    pecas = []
    for foto in originais:
        t = titulos.get(foto)
        if not t or not t.get("titulo"):
            continue
        item = {"tipo": "titulo", "texto": t["titulo"], "apoio": t.get("apoio", ""), "data": t.get("data", "")}
        try:
            pecas.append((f"{norm(m['titulo']).replace(' ', '-')[:40]}-evento{len(pecas) + 1}",
                          desenhar_tela_texto(foto, item, m.get("credito", ""))))
        except Exception as e:
            log(f"  tela de evento sem texto ({type(e).__name__})")
    if pecas:
        urls = hospedar(pecas)
        saida = [u for u in urls if u]
    return ([capa] if capa else []) + saida


def telas_com_texto(m, fotos):
    """Telas a partir da 2ª foto (Washington, 28/12/2026): foto original; onde a matéria tem número, a tela de número
    com o número em algarismo e o assunto embaixo. Sem número, a foto vai limpa. Nunca texto de fala por cima."""
    itens = textos_telas(m, len(fotos), so_numeros=True)
    if not itens:
        return fotos
    pecas = []
    base = norm(m["titulo"]).replace(" ", "-")[:50]
    for i, (foto, item) in enumerate(zip(fotos, itens)):
        try:
            pecas.append((i, f"{base}-tela{i + 2}", desenhar_tela_texto(foto, item, m.get("credito", ""))))
        except Exception as e:
            log(f"  tela {i + 2} sem texto ({type(e).__name__})")
    if not pecas:
        return fotos
    try:
        urls = hospedar([(n, img) for _, n, img in pecas])
    except Exception as e:
        log(f"  telas com texto não guardadas ({type(e).__name__}); fotos vão limpas")
        return fotos
    saida = list(fotos)
    for (i, _, _), u in zip(pecas, urls):
        if u:
            saida[i] = u
    log(f"  telas com texto: {sum(1 for u in urls if u)} de {len(fotos)} fotos")
    return saida


# ---------------------------------------------------------------- tela final (APP), igual à do Áfricas
# Sem os botões das lojas até o app do Araraquara News sair (pedido do Washington, 16/12/2026).
ARQ_TELA = os.path.join(PASTA, "assets", "tela-app-an.jpg")
URL_TELA = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/assets/tela-app-an.jpg"


def gerar_tela_app():
    sys.path.insert(0, os.path.dirname(PASTA))
    import io
    import redes as R
    from PIL import Image, ImageDraw
    larg, alt = 1080, 1350
    img = Image.new("RGB", (larg, alt), R.COR_FUNDO)
    d = ImageDraw.Draw(img)
    vermelho = R.COR_VERMELHO
    d.rectangle((0, 0, larg, 16), fill=vermelho)
    m = 140
    try:  # logo: a foto do perfil do @araraquara_news
        ig, tok = contas()["instagram"]
        u = meta("GET", ig, tok, {"fields": "profile_picture_url"}).get("profile_picture_url")
        logo = Image.open(io.BytesIO(requests.get(u, timeout=30).content)).convert("RGB").resize((220, 220))
        mask = Image.new("L", (220, 220), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 220, 220), fill=255)
        img.paste(logo, (m, 90), mask)
    except Exception as e:
        log(f"  tela do app sem logo ({type(e).__name__})")
        d.text((m, 110), "Araraquara News", font=R.fonte("extra", 70), fill=R.COR_TEXTO)
    y = alt * 0.30
    fm = R.fonte("forte", 68)
    for linha in ("Quer ler a matéria", "completa?"):
        d.text((m, y), linha, font=fm, fill=R.COR_TEXTO)
        y += fm.size * 1.2
    y += fm.size * 0.4
    fg = R.fonte("extra", 140)
    d.text((m, y), "Escreva", font=fg, fill=R.COR_TEXTO)
    y += fg.size * 1.05
    d.text((m, y), "APP", font=R.fonte("extra", 230), fill=vermelho)
    y += 230 * 1.2
    d.text((m, y), "Receba o link no direct.", font=R.fonte("forte", 52), fill=R.COR_TEXTO)
    os.makedirs(os.path.dirname(ARQ_TELA), exist_ok=True)
    img.save(ARQ_TELA, "JPEG", quality=90)
    log("Tela final do APP criada (entra no carrossel a partir da próxima rodada).")


def falecimento(m):
    return bool(FALECIMENTO.search(m["titulo"] + " " + m["categoria"] + " " + m["texto"][:400]))


def url_tela_app():
    """Só usa a tela depois de guardada no repositório (o endereço público precisa existir)."""
    if os.path.exists(ARQ_TELA):
        return URL_TELA
    try:
        gerar_tela_app()
    except Exception as e:
        log(f"  tela do app não criada ({type(e).__name__}: {e})")
    return None


def ig_carrosseis(ig, token, urls, legenda):
    """Instagram aceita até 10 telas por carrossel. Passando de 10, divide em partes iguais (nenhuma com uma tela só)
    e publica um carrossel por parte, cada um com a mesma legenda. Devolve o id do primeiro."""
    import math
    n = math.ceil(len(urls) / 10)
    tam = math.ceil(len(urls) / n)
    pids = []
    for i in range(0, len(urls), tam):
        pids.append(ig_carrossel(ig, token, urls[i:i + tam], legenda))
    return pids[0] if pids else None


def ig_carrossel(ig, token, urls, legenda):
    filhos = [meta("POST", f"{ig}/media", token, {"image_url": u, "is_carousel_item": "true"})["id"] for u in urls]
    for f in filhos:
        esperar(f, token)
    pai = meta("POST", f"{ig}/media", token, {"media_type": "CAROUSEL", "children": ",".join(filhos), "caption": legenda[:2200]})["id"]
    esperar(pai, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": pai})["id"]


CHAMATIVA = re.compile(r"urgente|assassin|homic[ií]dio|morto|morta|mata |matou|baleado|esfaque|preso|presa|pris[aã]o|"
                       r"prende|trag[eé]dia|acidente|capot|colis[aã]o|atropel|inc[eê]ndio|explos|desabamento|"
                       r"tiroteio|roubo|assalto|sequestr|estupro|feminic", re.I)


def chamativa(m):
    if FALECIMENTO.search(m["titulo"] + " " + m["categoria"] + " " + m["texto"][:400]):
        return True   # falecimento também ganha a tela do APP (Washington, 16/12/2026)
    return bool(CHAMATIVA.search(m["titulo"] + " " + m["resumo"]) or norm(m["categoria"]) == "policial")


def telas_carrossel(m, capa):
    """Capa (a mesma imagem do post) + TODAS as outras fotos da matéria (ex.: post da Prefeitura com várias
    imagens) + tela final do APP. Só monta carrossel se a matéria tiver 2 ou mais fotos."""
    # 23/12/2026 (Washington): foto fora da proporção do feed (ex.: 0,799) não pode cair do carrossel.
    # Vai inteira, encaixada em 1080x1350, como as outras telas.
    fotos = []
    for f in m.get("fotos", []):
        if f == capa:
            continue
        if proporcao_ok(f):
            fotos.append(f)
        else:
            enc = encaixar_no_feed({"foto": f, "titulo": m["titulo"]})
            if enc:
                fotos.append(enc)
    if len(m.get("fotos", [])) < 2 or not fotos:
        # matéria muito chamativa com uma foto só (urgente, crime, prisão, acidente, tragédia):
        # capa + tela do APP, para puxar o pedido do link (Washington, 16/12/2026). Falecimento também.
        # 22/12/2026 (relatório do Washington): a arte do site é sempre a 1ª tela; sem outra foto, a 2ª é a tela do APP.
        numeros = telas_numeros(m, capa)
        if numeros:
            tela = url_tela_app()
            return [capa] + numeros + ([tela] if tela else [])
        if chamativa(m) or (capa and capa == m.get("arte_post")):
            tela = url_tela_app()
            return [capa, tela] if tela else None
        return None
    telas = [capa] + telas_com_texto(m, fotos[:14])
    tela = url_tela_app()
    if tela:
        telas.append(tela)
    return telas[:10]


# ---------------------------------------------------------------- textos (Claude)
# Mesma fórmula do Áfricas (redes.py: INSTRUCAO + montar_legendas): gancho, 1 ou 2 parágrafos que criam
# expectativa sem entregar tudo, pergunta ao público, chamada APP, crédito de quem escreveu e da foto, hashtags.
CHAMADA_INSTAGRAM = "👉 Quer ler a matéria completa? Escreva APP que a gente te manda o link no direct."
CHAMADA_FACEBOOK = "👉 Leia a matéria completa: {link}"
HASHTAG_FIXA = "#AraraquaraNews"
LIMITE_LEGENDA = 700
FERRAMENTA = {"name": "textos_redes", "description": "Textos das redes para uma matéria do Araraquara News.",
    "input_schema": {"type": "object", "properties": {**interesse.CAMPOS,
        "legenda": {"type": "string", "description": "Gancho + 1 parágrafo curto, de 180 a 450 caracteres, sem pergunta, chamada, créditos ou hashtags."},
        "gancho_portal_cidade": {"type": "string", "description": "Outra 1ª linha, diferente do gancho da legenda, mais curiosa, até 125 caracteres."},
        "hashtags": {"type": "array", "items": {"type": "string"}, "description": "De 3 a 4 hashtags específicas da matéria."}},
        "required": ["legenda", "gancho_portal_cidade", "hashtags", "curiosidade", "risco", "orientacao"]}}
INSTRUCAO = """Você escreve os textos das redes sociais do Araraquara News (araraquaranews.com.br), jornal regional
de Araraquara e região (SP), próximo das pessoas e atento ao que acontece na cidade. Linha: chamar a atenção sem
mentir, provocar curiosidade sem enganar, ter impacto sem perder a educação. Pode: pergunta provocativa,
expressão popular, destacar o surpreendente e o que muda para o morador. Não pode: inventar fato, número, nome,
horário ou lugar; exagerar; acusar sem condenação (use suspeito ou investigado); citar cor da pele; usar
tragédia, vítima ou luto como isca. Narrador em 3ª pessoa. Nunca invente: use só o que está no texto.
Falecimento: tom sóbrio e respeitoso, NUNCA a causa da morte, nem horário ou endereço de velório e sepultamento.

legenda (Instagram): siga a fórmula.
- 1ª linha (gancho): o fato mais forte, com a palavra-chave principal (nome, bairro, cidade, tema) nas primeiras
  palavras. Até 125 caracteres, porque só isso aparece antes do "mais".
- Depois, 1 ou 2 parágrafos curtos (1 a 2 frases cada): o quê e por que importa para o morador.
- O objetivo é despertar a vontade de ler a matéria completa. Entregue o fato, NÃO entregue o ouro.
  É PROIBIDO colocar na legenda: endereço, horário, preço, datas, programação detalhada, falas completas,
  números detalhados, nomes de todos os envolvidos e o desfecho. Isso fica para a matéria.
- Sem emojis, sem hashtags, sem @, sem link, sem créditos e sem chamada final (são colocados depois).
- ENTRE 350 E 650 CARACTERES no total. Separe os parágrafos com uma linha em branco.
gancho_portal_cidade: outra 1ª linha para a página Portal Cidade, diferente da do gancho, mais curiosa.
hashtags: de 3 a 4, específicas (tema, bairro, cidade), sem a do jornal."""


def numeros_inventados(saida, fonte):
    f = set(re.findall(r"\d+", fonte))
    return [n for n in re.findall(r"\d+", saida) if n not in f]


def cortar_legenda(corpo):
    if len(corpo) <= LIMITE_LEGENDA:
        return corpo
    partes, total = [], 0
    for p in corpo.split("\n\n"):
        if partes and total + len(p) > LIMITE_LEGENDA:
            break
        partes.append(p)
        total += len(p) + 2
    return "\n\n".join(partes)


def credito_texto(m):
    autor = (m.get("autor") or "").strip()
    if not autor or autor.lower() == "assessoria":
        autor = (m.get("publicou") or "").strip()
    return f"Texto: {autor} | Araraquara News" if autor else ""


def chamadas(m):
    fonte = f"{m['titulo']}\n{m['resumo']}\n{m['texto'][:7000]}"
    gerado, origem = None, "Claude"
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if chave:
        corpo = {"model": MODELO, "max_tokens": 1500, "system": INSTRUCAO + interesse.REGRA,
                 "messages": [{"role": "user", "content": f"Título: {m['titulo']}\nLinha fina: {m['resumo']}\nCategoria: {m['categoria']}\n"
                                                         f"Crédito da foto: {m.get('credito','')}\n\nTexto da matéria:\n{m['texto'][:7000]}"}],
                 "tools": [FERRAMENTA], "tool_choice": {"type": "tool", "name": "textos_redes"}}
        try:
            r = requests.post("https://api.anthropic.com/v1/messages", json=corpo, timeout=90,
                              headers={"x-api-key": chave, "anthropic-version": "2023-06-01"}).json()
            if not any(b.get("type") == "tool_use" for b in r.get("content", [])):
                log(f"  Claude sem texto ({str(r)[:300]})")
            gerado = next(b["input"] for b in r.get("content", []) if b.get("type") == "tool_use")
            for k in ("legenda", "gancho_portal_cidade"):
                if numeros_inventados(gerado.get(k, ""), fonte):
                    log(f"  {k} recusado (número que não está na matéria)")
                    gerado[k] = ""
        except Exception as e:
            origem = f"Claude falhou ({type(e).__name__})"
    gerado = gerado or {}
    falec = bool(FALECIMENTO.search(m["titulo"] + " " + m["categoria"] + " " + m["texto"][:400]))
    if falec:
        # Falecimento (Washington, 28/12/2026): a legenda leva só a chamada para o site; detalhes ficam na matéria.
        chamada_site = "Maiores informações no site. Digite APP e receba o link no direct."
        return {"instagram": chamada_site, "facebook": CHAMADA_FACEBOOK.format(link=m["link"]),
                "portal_cidade": CHAMADA_FACEBOOK.format(link=m["link"])}, origem
    corpo = interesse.corpo_final(gerado, cortar_legenda((gerado.get("legenda") or m["titulo"]).strip()),
                                  " ".join(str(m.get(k) or "") for k in ("titulo", "resumo", "texto")))
    tags = []
    for h in [HASHTAG_FIXA] + list(gerado.get("hashtags") or []):
        h = "#" + re.sub(r"[^\wÀ-ÿ]", "", h.lstrip("#"))
        if len(h) > 1 and h.lower() not in [t.lower() for t in tags]:
            tags.append(h)
    tags = tags[:5]
    creditos = "\n".join(c for c in [credito_texto(m), f"📸 Foto: {m['credito']}" if m.get("credito") else ""] if c)
    instagram = "\n\n".join(p for p in [corpo, interesse.chamada(gerado, falec), creditos, " ".join(tags)] if p)
    facebook = "\n\n".join(p for p in [corpo, CHAMADA_FACEBOOK.format(link=m["link"]), creditos, " ".join(tags[:3])] if p)
    gancho = (gerado.get("gancho_portal_cidade") or "").strip()
    corpo_pc = (gancho + "\n\n" + corpo.split("\n\n", 1)[1]) if gancho and "\n\n" in corpo else corpo
    portal = "\n\n".join(p for p in [corpo_pc, CHAMADA_FACEBOOK.format(link=m["link"]), creditos, " ".join(tags[:3])] if p)
    return {"instagram": instagram, "facebook": facebook, "portal_cidade": portal}, origem


# ---------------------------------------------------------------- Meta
class ErroMeta(Exception):
    pass


def meta(metodo, caminho, token, dados=None):
    dados = dict(dados or {}, access_token=token)
    r = (requests.get if metodo == "GET" else requests.post)(API + caminho, **({"params": dados} if metodo == "GET" else {"data": dados}), timeout=60)
    j = r.json()
    if "error" in j:
        raise ErroMeta(j["error"].get("message", "erro")[:200])
    return j


def contas():
    u = (os.environ.get("META_USER_TOKEN") or "").strip()
    d = requests.get(API + "me/accounts", timeout=60, params={"access_token": u, "limit": 100,
                     "fields": "id,name,access_token,instagram_business_account{id,username}"}).json().get("data", [])
    out = {}
    for p in d:
        ig = p.get("instagram_business_account") or {}
        if (ig.get("username") or "").lower() == "araraquara_news":
            out["facebook"] = (p["id"], p["access_token"])
            out["instagram"] = (ig["id"], p["access_token"])
        if p.get("id") == "100901431618151":      # 2ª página "AraraquaraNews" (~900 seguidores), enquanto a principal está travada pela Meta (01/01/2027)
            out["facebook_2"] = (p["id"], p["access_token"])
        if norm(p.get("name")).startswith("portal cidade"):
            out["portal_cidade"] = (p["id"], p["access_token"])
    return out


def esperar(container, token):
    for _ in range(25):
        st = meta("GET", container, token, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise ErroMeta(f"o Instagram recusou a imagem ({st})")
        time.sleep(4)
    raise ErroMeta("o Instagram demorou demais")


def ig_feed(ig, token, url, legenda):
    c = meta("POST", f"{ig}/media", token, {"image_url": url, "caption": legenda[:2200]})["id"]
    esperar(c, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]


def ig_story(ig, token, url):
    c = meta("POST", f"{ig}/media", token, {"image_url": url, "media_type": "STORIES"})["id"]
    esperar(c, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]


def fb_foto(pagina, token, url, texto, link):
    return meta("POST", f"{pagina}/photos", token, {"url": url, "message": texto})["id"]


# ---------------------------------------------------------------- principal
def ig_filme(ig, token, arquivo, legenda, capa):
    """Vídeo no Instagram (Reels que também aparece no feed), pelo envio oficial já usado nos Reels."""
    sys.path.insert(0, os.path.dirname(PASTA))
    import video
    return video.publicar_instagram(arquivo, legenda[:2200], token, ig, capa_url=capa)[0]


def fb_filme(pagina, token, arquivo, texto):
    """Vídeo na página do Facebook."""
    with open(arquivo, "rb") as f:
        j = requests.post(API + f"{pagina}/videos", data={"access_token": token, "description": texto},
                          files={"source": ("tempo.mp4", f, "video/mp4")}, timeout=300).json()
    if "error" in j:
        raise ErroMeta(j["error"].get("message", "erro")[:200])
    return j["id"]


def imagens_post(m):
    # Correção (17/12/2026, pedido do Washington): foto com texto escrito ou falecimento em FOTO ÚNICA vai
    # inteira, sem nada por cima (sem faixa preta, sem título, sem a arte do site), no Instagram, no Facebook e
    # no Portal Cidade. Também no carrossel: a 1ª tela é a imagem original inteira (ver telas_instagram).
    return escolher_imagem(m)


def telas_instagram(m, feed, motivo):
    """Telas do carrossel do Instagram, ou None para foto única.
    Correção (17/12/2026, 18h, Washington): foto com texto escrito e falecimento NUNCA ganham a faixa preta,
    nem em foto única nem em carrossel. A 1ª tela é a imagem original inteira, sem nada por cima (a própria
    imagem já traz as informações). A capa própria com faixa preta fica desligada (CAPA_PROPRIA_LIGADA)."""
    import vagas as pagina_vagas      # página de vagas: carrossel próprio, já montado (22/12/2026)
    import tempo_carrossel            # previsão do tempo: as 4 telas aprovadas (24/12/2026)
    prontas = pagina_vagas.do_post(m["titulo"]) or tempo_carrossel.do_post(m["titulo"])
    if prontas:
        return prontas[:10]
    if m.get("serie_fixa"):
        # Agenda (Washington, 28/12/2026): todas as fotos originais dos eventos (Sesc, prefeitura etc.), limpas.
        # Nada da arte do site (que tem título por cima) e nenhuma foto de fora da agenda.
        originais = [u for u in dict.fromkeys([m.get("imagem") or ""] + re.findall(r'<img[^>]+src="([^"]+)"', m.get("corpo_html") or "")) if u.startswith("http")]
        arte = arte_do_site(m["titulo"])
        telas = telas_agenda(m, arte, originais)   # foto sem nome do evento não entra (sem telas sem título)
        # a última tela é sempre a de chamada para o app (Washington, 28/12/2026: não se tira).
        # Até 10 telas (limite do Instagram): a tela do app fica no fim e as fotos cortam antes dela.
        tela_app = url_tela_app()
        if len([t for t in telas if t]) < 2:
            return None
        # 28/12/2026 (Washington): sem limite de telas; passando de 10, vira mais de um carrossel (ig_carrosseis).
        telas = [t for t in telas if t and t != tela_app]
        if tela_app:
            telas = telas + [tela_app]
        return telas
    if falecimento(m):
        # Falecimento (Washington, 28/12/2026): tela 1 = foto original, sem nada por cima;
        # tela 2 = a tela do app que já existe ("Quer ler a matéria completa? Escreva APP..."), sem alterações.
        # Nada de outras fotos ou números.
        tela = url_tela_app()
        return [feed, tela] if (feed and tela) else None
    telas = telas_carrossel(m, feed)
    # 1ª tela = a arte que o site cria para o Instagram (Washington, 28/12/2026), limpa, nos carrosséis do RSS
    if telas and m.get("arte_post"):
        telas[0] = m["arte_post"]
    if telas and CAPA_PROPRIA_LIGADA and "usa a foto original" in motivo:
        capa = capa_titulo(m)
        if capa:
            telas[0] = capa
    return telas


CAPA_PROPRIA_LIGADA = False


def arte_do_site(titulo):
    """Arte que o site cria para o Instagram (imagem do item no RSS do site, pelo título). None se não achar.
    Pedido do Washington (28/12/2026): tela 1 do carrossel = esta arte, limpa."""
    try:
        xml = requests.get("https://www.araraquaranews.com.br/noticias.xml", timeout=60, headers=UA).text
    except Exception:
        return None
    alvo = norm(titulo)
    for it in re.split(r"<item>", xml, flags=re.I)[1:]:
        t = re.search(r"<title[^>]*>(.*?)</title>", it, re.S)
        tit = re.sub(r"^<!\[CDATA\[|\]\]>$", "", t.group(1).strip()) if t else ""
        if norm(tit) != alvo:
            continue
        m = re.search(r"<media:content[^>]*url=[\"']([^\"']+)", it) or re.search(r"<enclosure[^>]*url=[\"']([^\"']+)", it) \
            or re.search(r"<img[^>]+src=[\"']([^\"']+)", it)
        return m.group(1).replace("&amp;", "&") if m else None
    return None


def fotos_da_origem(m):
    """Fotos do post de origem (Instagram) de uma matéria, na ordem do post, pelo título em publicadas.json."""
    import glob
    base = os.path.dirname(os.path.abspath(__file__))
    pub = ler(os.path.join(base, "estado", "publicadas.json"), [])
    sc = next((re.search(r"instagram\.com/p/([^/]+)/", p.get("link", "")) for p in pub
               if p.get("titulo") == m.get("titulo") and "instagram.com/p/" in p.get("link", "")), None)
    if not sc:
        # 23/12/2026: matéria de e-mail de assessoria: fotos na própria pasta materias/email-*, pelo título
        for mj in glob.glob(os.path.join(base, "materias", "email-*", "materia.json")) + \
                glob.glob(os.path.join(base, "materias", "*-moviecom-*", "materia.json")):   # 25/12/2026: cartazes do cinema
            try:
                if json.load(open(mj, encoding="utf-8")).get("titulo") == m.get("titulo"):
                    pastas = [os.path.dirname(mj)]
                    break
            except Exception:
                continue
        else:
            return []
        pasta = os.path.basename(pastas[0])
        arquivos = sorted(glob.glob(os.path.join(pastas[0], "foto-*.jpg")),
                          key=lambda p: int(re.search(r"foto-(\d+)", p).group(1)))
        return [f"https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/materias/{pasta}/{os.path.basename(a)}"
                for a in arquivos]
    pastas = glob.glob(os.path.join(base, "materias", "instagram", f"*-{sc.group(1)}"))
    if not pastas:
        return []
    pasta = os.path.basename(pastas[0])
    arquivos = sorted(glob.glob(os.path.join(pastas[0], "foto-*.jpg")),
                      key=lambda p: int(re.search(r"foto-(\d+)", p).group(1)))
    return [f"https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/materias/instagram/{pasta}/{os.path.basename(a)}"
            for a in arquivos]


def guardar_fotos_biblioteca(m):
    """Biblioteca do Araraquara News: todas as fotos da matéria, só as repetidas ficam de fora (23/12/2026)."""
    if m.get("tema_foto") in ("policia", "transito") or m.get("categoria") == "policial":
        return
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca", "indice.json")
    bib = ler(arq, {"regras": "Fotos liberadas das matérias do Araraquara News, por tema e cidade. "
                              "Foto de crime e de acidente não é gravada.", "itens": {}})
    tema = m.get("tema_foto") or "nenhum"
    cidade = unicodedata.normalize("NFKD", m.get("cidade_do_fato") or "").encode("ascii", "ignore").decode().lower()
    lista = bib["itens"].setdefault(f"{tema}|{cidade or 'sem-cidade'}", [])
    for url in m.get("fotos") or []:
        if not any(f["url"] == url for f in lista):
            lista.append({"url": url, "credito": m.get("credito_imagem", ""), "titulo": m.get("titulo", ""),
                          "link": m.get("link", ""), "data": datetime.now(SP).date().isoformat()})
    gravar(arq, bib)


def materia_da_pasta(link):
    """Monta a matéria para o refazer a partir da pasta salva (materias/*/materia.json), pelo endereço do site."""
    import glob
    base = os.path.dirname(os.path.abspath(__file__))
    slug = link.rstrip("/").split("/")[-1]
    for mj in glob.glob(os.path.join(base, "materias", "*", "materia.json")):
        try:
            d = json.load(open(mj, encoding="utf-8"))
        except Exception:
            continue
        titulo = d.get("titulo") or ""
        if slug and re.sub(r"[^a-z0-9]+", "-", titulo.lower()).strip("-") == slug:
            corpo = d.get("corpo_html") or ""
            texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", corpo)).strip()
            return {"titulo": titulo, "link": link, "resumo": d.get("linha_fina") or texto[:300], "texto": texto,
                    "categoria": d.get("categoria") or "cultura", "data": "", "foto": d.get("imagem") or "",
                    "arte_post": "", "arte_story": "", "autor": "", "publicou": "",
                    "credito": d.get("credito_imagem") or "Divulgação",
                    "fotos": [d.get("imagem")] if d.get("imagem") else [], "tema_foto": d.get("tema_foto") or "nenhum",
                    "cidade_do_fato": d.get("cidade_do_fato") or "", "imagem": d.get("imagem") or "",
                    "credito_imagem": d.get("credito_imagem") or ""}
    return None


def refazer_instagram(link, itens, estado):
    """Republica só no feed do Instagram uma matéria (o post anterior foi apagado pelo Washington).
    Não mexe em story, Facebook nem Portal Cidade."""
    m = next((x for x in itens if x["link"] == link), None)
    if not m:
        m = materia_da_pasta(link)   # 25/12/2026: matéria que já saiu do RSS geral: monta a partir da pasta dela
    if not m:
        log("Matéria não está mais no RSS geral do site; nada feito.")
        return
    # 23/12/2026: o RSS traz uma foto só; as fotos do post de origem ficam na pasta materias/instagram/<data>-<código>
    fotos_origem = fotos_da_origem(m)
    if len(fotos_origem) > len(m.get("fotos") or []):
        m["fotos"] = fotos_origem
        m["imagem"] = fotos_origem[0]
    log(f"== Refazer no Instagram: {m['titulo']} ({len(m.get('fotos') or [])} fotos)")
    feed, _, motivo = imagens_post(m)
    log(f"   imagem: {motivo}")
    if not feed:
        log("   sem imagem para o feed: não publica")
        return
    textos, _ = chamadas(m)
    ig, tok = contas()["instagram"]
    telas = telas_instagram(m, feed, motivo)
    pid = ig_carrosseis(ig, tok, telas, textos["instagram"]) if telas else ig_feed(ig, tok, feed, textos["instagram"])
    log(f"   {'carrossel com ' + str(len(telas)) + ' telas' if telas else 'foto única'}: publicado ({pid})")
    guardar_fotos_biblioteca(m)
    estado.setdefault("posts_ig", {})[pid] = m["link"]
    ficha = estado.setdefault("materias", {}).setdefault(m["link"], {"titulo": m["titulo"]})
    ficha.setdefault("redes", {})["instagram"] = pid
    ficha["refeito_ig"] = datetime.now(SP).isoformat()
    gravar(ARQ_ESTADO, estado)


def posts_do_site(acesso):
    """Posts que o compartilhamento do próprio site (AutoShareAraraquara) já pôs no Instagram. 22/12/2026: duas matérias
    saíram duas vezes, uma por ele e outra por nós. Devolve {título normalizado: id do post}."""
    try:
        ig, tok = acesso["instagram"]
        ultimos = meta("GET", f"{ig}/media", tok, {"fields": "id,caption", "limit": "25"}).get("data", [])
    except Exception as e:
        log(f"Não deu para ver os últimos posts do Instagram ({str(e)[:80]}).")
        return {}
    return {norm((p.get("caption") or "").split("\n")[0]): p["id"] for p in ultimos if "link da bio" in (p.get("caption") or "").lower()}


def main():
    cfg = ler(ARQ_CONFIG, {})
    modos = {r: cfg.get(r, "desligado") for r in ("instagram", "stories", "facebook", "portal_cidade", "facebook_2")}
    log(f"Modos: {modos}")
    if all(v == "desligado" for v in modos.values()):
        log("Tudo desligado (araraquara/redes-an-config.json).")
        return
    estado = ler(ARQ_ESTADO, {})
    try:
        itens, bruto = ler_rss()
    except Exception as e:
        log(f"RSS do site não respondeu ({type(e).__name__}); tenta na próxima rodada.")
        return
    log(f"RSS do site: {len(itens)} matérias.")
    if "--refazer-ig" in sys.argv:
        refazer_instagram(sys.argv[sys.argv.index("--refazer-ig") + 1], itens, estado)
        return
    if "--previa-capa" in sys.argv:
        alvo = sys.argv[sys.argv.index("--previa-capa") + 1]
        m = next((x for x in itens if x["link"] == alvo), None) or \
            {**estado.get("materias", {}).get(alvo, {}), "link": alvo}
        img = desenhar_capa(m["foto"], m["titulo"])
        os.makedirs(os.path.join(PASTA, "previas"), exist_ok=True)
        img.save(os.path.join(PASTA, "previas", "capa-previa.jpg"), "JPEG", quality=88)
        log(f"Prévia da capa gravada: {m['titulo']}")
        return
    if "--previa-tempo" in sys.argv:      # teste: monta o vídeo do tempo e não publica
        import tempo_video
        sys.path.insert(0, os.path.dirname(PASTA))
        import video
        arq, capa = tempo_video.do_dia("/tmp/tempo.mp4")
        log(f"Vídeo do tempo montado: {os.path.getsize(arq)} bytes; capa {requests.head(capa, timeout=30).status_code}; envio {video.publicar_instagram.__name__} pronto. Nada publicado.")
        return
    if "--amostra" in sys.argv:
        log(bruto[:3000])
        for m in itens[:3]:
            log(json.dumps({k: (v[:120] if isinstance(v, str) else v) for k, v in m.items()}, ensure_ascii=False))
        return
    mats = estado.setdefault("materias", {})
    if not estado.get("inicio"):
        # primeira rodada: o que já está no RSS é antigo e não vai para as redes
        estado["inicio"] = datetime.now(SP).isoformat()
        for m in itens:
            mats[m["link"]] = {"titulo": m["titulo"], "antiga": True}
        gravar(ARQ_ESTADO, estado)
        log(f"Primeira rodada: {len(itens)} matérias antigas marcadas; a partir de agora só as novas vão para as redes.")
        return
    novas = [m for m in reversed(itens) if m["link"] and m["link"] not in mats]
    novas = [m for m in novas if m["titulo"] not in (cfg.get("segurar") or [])]   # página com erro espera a correção (22/12/2026)
    if "--ultima" in sys.argv and itens and not (mats.get(itens[0]["link"]) or {}).get("redes"):
        novas = [itens[0]]   # teste: a matéria mais recente do RSS (só se ainda não foi para nenhuma rede)
    log(f"Novas no RSS: {len(novas)}.")
    ensaio = ler(ARQ_ENSAIO, [])
    acesso = contas() if any(v == "publicar" for v in modos.values()) else {}
    if modos["instagram"] == "publicar" and not os.path.exists(ARQ_TELA):
        url_tela_app()
    ultimo_feed = estado.get("ultimo_feed")
    feitos = 0
    do_site = posts_do_site(acesso) if novas and modos["instagram"] == "publicar" else {}
    for m in novas:
        if feitos >= POR_RODADA:
            break
        breaking = bool(BREAKING.search(m["titulo"]))
        if modos["instagram"] == "publicar" and ultimo_feed and not breaking:
            if datetime.now(SP) - datetime.fromisoformat(ultimo_feed) < timedelta(minutes=INTERVALO_MIN):
                log("Intervalo mínimo do feed: o resto fica para a próxima rodada.")
                break
        # Protocolo anti-repetição v2 (17/12/2026): o mesmo fato, a mesma pessoa sem virada ou a mesma foto
        # não vão duas vezes para as redes, mesmo que o site tenha duas matérias.
        tres_dias = (datetime.now(SP) - timedelta(days=3)).isoformat()
        ja_nas_redes = [{"titulo": f.get("titulo", ""), "linha_fina": f.get("resumo", ""), "imagem": f.get("foto", ""),
                         "link": l, "publicado_em": f.get("visto_em", "")}
                        for l, f in mats.items() if f.get("redes") and not f.get("antiga") and f.get("visto_em", "") >= tres_dias]
        rep, antiga = mesmo_fato.repetida({"titulo": m["titulo"], "linha_fina": m["resumo"], "imagem": m["foto"],
                                           "link": m["link"]}, ja_nas_redes)
        import tempo_carrossel
        if tempo_carrossel.do_post(m["titulo"]):      # sai uma vez por dia; nunca é repetida
            rep = False
        if rep:
            log(f"\n== Repetida (mesmo fato de \"{antiga.get('titulo', '')[:60]}\"), fora das redes: {m['titulo'][:70]}")
            mats[m["link"]] = {"titulo": m["titulo"], "visto_em": datetime.now(SP).isoformat(), "repetida_de": antiga.get("link", "")}
            continue
        if rep is None:
            log(f"\n== Suspeita de repetida sem conferência agora; tenta na próxima rodada: {m['titulo'][:70]}")
            continue
        feitos += 1
        log(f"\n== {m['titulo']}\n   {m['link']}")
        feed, story, motivo = imagens_post(m)
        textos, origem = chamadas(m)
        ficha = {"titulo": m["titulo"], "resumo": m["resumo"][:400], "foto": m["foto"],
                 "visto_em": datetime.now(SP).isoformat(), "imagem": motivo,
                 "feed": feed, "story": story, "redes": {}}
        log(f"   imagem: {motivo}\n   chamadas ({origem}): IG «{textos['instagram'][:90]}» | FB «{textos['facebook'][:90]}» | Portal Cidade «{textos['portal_cidade'][:90]}»")
        if not feed and not story:
            ficha["pendencia"] = "sem imagem utilizável: revisão humana"
        filme = capa_filme = None
        if tempo_carrossel.do_post(m["titulo"]):      # previsão do tempo sai em vídeo com música (24/12/2026)
            try:
                import tempfile
                import tempo_video
                filme, capa_filme = tempo_video.do_dia(os.path.join(tempfile.mkdtemp(), "tempo.mp4"))
            except Exception as e:
                filme = None
                log(f"   vídeo do tempo não saiu ({str(e)[:120]}); vão as imagens")
        ja_saiu = do_site.get(norm(m["titulo"]))
        for rede in ("instagram", "stories", "facebook", "portal_cidade", "facebook_2"):
            modo = modos[rede]
            if ja_saiu and rede in ("instagram", "facebook"):      # o site já postou nessas duas: não repete
                ficha["redes"][rede] = "já postado pelo compartilhamento do site"
                log(f"   {rede}: já postado pelo compartilhamento do site")
                if rede == "instagram":
                    estado.setdefault("posts_ig", {})[ja_saiu] = m["link"]      # o Comente APP responde nesse post
                continue
            img = story if rede == "stories" else feed
            if modo == "desligado":
                continue
            if not img:
                ficha["redes"][rede] = "pendente: sem imagem"
                continue
            if modo == "ensaio":
                ficha["redes"][rede] = "ensaio"
                continue
            try:
                if rede == "instagram":
                    ig, tok = acesso["instagram"]
                    pid = telas = None
                    if filme:
                        try:
                            pid = ig_filme(ig, tok, filme, textos["instagram"], capa_filme)
                            log("   vídeo com música")
                        except Exception as e:
                            log(f"   o Instagram não aceitou o vídeo ({str(e)[:120]}); vão as imagens")
                    if not pid:
                        telas = telas_instagram(m, img, motivo)
                        pid = ig_carrosseis(ig, tok, telas, textos["instagram"]) if telas else ig_feed(ig, tok, img, textos["instagram"])
                    if telas:
                        log(f"   carrossel com {len(telas)} telas")
                    estado.setdefault("posts_ig", {})[pid] = m["link"]
                    estado["ultimo_feed"] = ultimo_feed = datetime.now(SP).isoformat()
                elif rede == "stories":
                    ig, tok = acesso["instagram"]
                    pid = ig_story(ig, tok, img)
                else:
                    pag, tok = acesso[rede]
                    txt = textos["facebook"] if rede == "facebook_2" else textos[rede]
                    pid = fb_filme(pag, tok, filme, txt) if filme else fb_foto(pag, tok, img, txt, m["link"])
                ficha["redes"][rede] = pid
                log(f"   {rede}: publicado ({pid})")
            except Exception as e:
                ficha["redes"][rede] = f"erro: {str(e)[:150]}"
                log(f"   {rede}: ERRO {e}")
        mats[m["link"]] = ficha
        if any(v == "ensaio" for v in ficha["redes"].values()) or ficha.get("pendencia"):
            ensaio.append({**ficha, "link": m["link"], "textos": textos})
    gravar(ARQ_ESTADO, estado)
    gravar(ARQ_ENSAIO, ensaio[-60:])


if __name__ == "__main__":
    main()
