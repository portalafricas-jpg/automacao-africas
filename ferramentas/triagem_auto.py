"""Robô da triagem do redacao@, ETAPA 2 (automática, 09/12/2026). Roda a cada 15 minutos (triagem.yml, acionado
pelo robô do portal via ferramentas/garantir_painel.py). Regras: assessorias/PROTOCOLO.md e emails/modelos.md.

Para cada e-mail novo (ainda não processado) da caixa:
  - classifica (triagem.py, Claude Haiku pela API);
  - assessoria nova, primeira pauta, com foto real que passa na conferência foto × nome: escreve a matéria, monta tudo
    com ferramentas/materia_assessoria.py (matéria em materias/prontas/ -> painel_acoes.py agenda em 30 minutos com o
    botão Pausar; texto 1 em emails/aguardando-site/ -> sai quando a matéria aparece no RSS geral do site);
  - assessoria nova sem foto real (ou com fotos que não passam): texto 5 com a página de pedido de fotos; a pauta fica em
    estado/triagem/espera-fotos/ e a matéria é montada sozinha quando as fotos chegarem pela página;
  - já recebeu convite ou e-mail nosso: TAMBÉM vira matéria (10/12/2026, Washington: "o robô tem de ver todos os e-mails e
    criar as pautas"), com o texto 1 padrão depois que ela estiver no site (link + pedido de material pela página);
  - convite de verdade (podcast, reunião, parceria): cartão no painel com resposta sugerida (Washington decide); se o
    e-mail também traz release com protagonismo negro, a matéria sai do mesmo jeito;
  - Araraquara News (10/12/2026): vai para araraquara/triagem_an.py, que só captura o que é relevante e publica no site
    do Araraquara News, sem responder ninguém (Sesc, Sesi, Moviecom, Uniara, prefeituras, câmaras, encaminhados);
  - spam, newsletter, fora da linha, evento que já passou, pauta já publicada: ignora, sem responder.
Nada vai para o Washington além do que precisa de decisão. E-mail só pelo robô (emails/fila-envio -> enviar_email.py).
"""
import base64
import email
import glob
import hashlib
import imaplib
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parseaddr, parsedate_to_datetime

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import triagem as T          # noqa: E402
import textos_assessoria as TX   # noqa: E402
import logging
logging.getLogger("pypdf").setLevel(logging.ERROR)   # avisos de imagem interna do PDF não interessam
sys.path.insert(0, os.path.join(PASTA, "araraquara"))
import triagem_an as AN   # noqa: E402

SP = timezone(timedelta(hours=-3))
DIAS = int(os.environ.get("TRIAGEM_DIAS", "3"))
MAX_POR_RODADA = 8
FORM = "https://formulario-africas.africasplay.workers.dev"
ARQ_PROC = os.path.join(PASTA, "estado", "triagem", "processados.json")
ARQ_FORCAR = os.path.join(PASTA, "estado", "triagem", "forcar.json")
# 10/12/2026: páginas de pedido de fotos já enviadas por e-mail numa rodada que não salvou; o robô só recria a espera
ARQ_RECUPERAR = os.path.join(PASTA, "estado", "triagem", "recuperar.json")
# conversas para tratar de novo mesmo já tendo resposta nossa (ex.: receberam só o texto 2 e agora a pauta deve ser publicada)
ARQ_REPROCESSAR = os.path.join(PASTA, "estado", "triagem", "reprocessar.json")
PASTA_ESPERA = os.path.join(PASTA, "estado", "triagem", "espera-fotos")
PASTA_FILA_PAINEL = os.path.join(PASTA, "estado", "painel", "fila")
FILA_EMAIL = os.path.join(PASTA, "emails", "fila-envio")
TMP = os.path.join(PASTA, ".tmp-triagem")
LINK_UTIL = re.compile(r"sympla|ingresse|eventim|ticket|bilheteria|ingresso|inscri|forms\.gle|docs\.google\.com/forms|shotgun|bileto|uhuu|eventbrite|even3|doity", re.I)


def ler(c, p):
    try:
        return json.load(open(c, encoding="utf-8"))
    except Exception:
        return p


def gravar(c, d):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    json.dump(d, open(c, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def agora():
    return datetime.now(SP)


def slug(t, limite=60):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if len(t) > limite:
        t = t[:limite].rsplit("-", 1)[0]
    return t


def novo_token():
    import secrets
    return secrets.token_urlsafe(10).replace("-", "x").replace("_", "y")[:14]


# ---------------------------------------------------------------- caixa
def quem_ja_recebeu():
    """E-mail -> nomes dos arquivos (enviados, cobranças, agendados, esperando o site, na fila)."""
    saida = {}
    for sub in ("enviados", "cobrar", "agendados", "aguardando-site", "fila-envio"):
        for f in glob.glob(os.path.join(PASTA, "emails", sub, "*.json")):
            d = ler(f, {})
            if d.get("para"):
                saida.setdefault(d["para"].lower(), []).append(os.path.basename(f))
    for f in glob.glob(os.path.join(PASTA_ESPERA, "*.json")):
        d = ler(f, {})
        if d.get("de"):
            saida.setdefault(d["de"].lower(), []).append(os.path.basename(f))
    return saida


def candidatos(imap):
    imap.select(T.pasta_por_marcador(imap, "\\All", '"[Gmail]/All Mail"'), readonly=True)
    _, ids = imap.search(None, "X-GM-RAW", f'"newer_than:{DIAS}d -in:sent -in:drafts -in:spam -in:trash -category:promotions -category:social"')
    nums = ids[0].split() if ids and ids[0] else []
    saida = []
    for i in range(0, len(nums), 100):
        _, resp = imap.fetch(b",".join(nums[i:i + 100]), "(X-GM-THRID BODY.PEEK[HEADER.FIELDS (FROM SUBJECT TO CC BCC DELIVERED-TO X-FORWARDED-TO X-ORIGINAL-TO)])")
        for r in resp:
            if not isinstance(r, tuple):
                continue
            m = re.search(rb"^(\d+) .*X-GM-THRID (\d+)", r[0])
            if not m:
                continue
            cab = email.message_from_bytes(r[1])
            de = parseaddr(cab.get("From", ""))[1].lower()
            assunto = T.texto_cab(cab.get("Subject", ""))
            destinos = " ".join(cab.get(h, "") for h in ("To", "Cc", "Bcc", "Delivered-To", "X-Forwarded-To", "X-Original-To")).lower()
            # 10/12/2026: o que o Washington encaminha (WhatsApp -> e-mail) para o Araraquara News também é pauta
            encaminhado_an = de in T.NOSSOS and "araraquaranews" in destinos and re.match(r"\s*(fwd?|enc|encaminhad)", assunto, re.I)
            if (de in T.NOSSOS and not encaminhado_an) or T.AUTOMATICO.search(de) or assunto.startswith(("painel-", "aovivo-status", "AFRICAS-")):
                continue
            if encaminhado_an:
                saida.append((m.group(1), m.group(2).decode(), de, True))
                continue
            # 10/12/2026: o contato@araraquaranews repassa para o portalafricas@gmail; por isso vale só o Para/Cc do e-mail
            para_cc = " ".join(cab.get(h, "") for h in ("To", "Cc")).lower()
            e_an = "araraquaranews" in destinos and not re.search(r"africas\.com\.br|portalafricas@gmail", para_cc)  # Para/Cc ou cópia oculta
            saida.append((m.group(1), m.group(2).decode(), de, e_an))
    return list(reversed(saida))   # mais novos primeiro


def mensagem_da_conversa(imap, tid, de=""):
    imap.select(T.pasta_por_marcador(imap, "\\All", '"[Gmail]/All Mail"'), readonly=True)
    _, ids = imap.search(None, "X-GM-THRID", tid)
    for num in (ids[0].split() if ids and ids[0] else []):
        _, partes = imap.fetch(num, "(BODY.PEEK[])")
        msg = email.message_from_bytes(partes[0][1])
        if not de or parseaddr(msg.get("From", ""))[1].lower() == de:
            return msg
    return None


# ---------------------------------------------------------------- conversa inteira + documentos anexos (10/12/2026)
def mensagens_do_remetente(imap, tid, de):
    """Todas as mensagens da conversa enviadas pela assessoria (ex.: texto num e-mail, fotos no "Re:" seguinte)."""
    _, ids = imap.search(None, "X-GM-THRID", tid)
    saida = []
    for n in (ids[0].split() if ids and ids[0] else []):
        _, partes = imap.fetch(n, "(BODY.PEEK[])")
        m = email.message_from_bytes(partes[0][1])
        if parseaddr(m.get("From", ""))[1].lower() == de:
            saida.append(m)
    return saida


def documentos(msg):
    """Texto e fotos de dentro dos anexos .docx e .pdf (o release muitas vezes vem só no Word). Devolve (texto, [(nome, bytes)])."""
    import zipfile
    textos, fotos = [], []
    for p in msg.walk():
        nome = T.texto_cab(p.get_filename() or "")
        low = nome.lower()
        if not low.endswith((".docx", ".pdf")):
            continue
        dados = p.get_payload(decode=True) or b""
        try:
            if low.endswith(".docx"):
                z = zipfile.ZipFile(io.BytesIO(dados))
                xml = z.read("word/document.xml").decode("utf-8", "ignore")
                xml = re.sub(r"</w:p>", "\n", xml)
                txt = re.sub(r"<[^>]+>", "", xml)
                for arq in z.namelist():
                    if arq.startswith("word/media/") and arq.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                        fotos.append((f"{nome} - {arq.rsplit('/', 1)[-1]}", z.read(arq)))
            else:
                from pypdf import PdfReader
                leitor = PdfReader(io.BytesIO(dados))
                txt = "\n".join((pg.extract_text() or "") for pg in leitor.pages[:15])
                # 11/12/2026 (caso Arteris): a foto do release muitas vezes vem DENTRO do PDF
                for n_pg, pg in enumerate(leitor.pages[:15], 1):
                    try:
                        for k, im in enumerate(pg.images):
                            if len(im.data) > 30_000:
                                fotos.append((f"{nome} - p{n_pg}-{k}.{(im.name or 'img.jpg').rsplit('.', 1)[-1]}", im.data))
                    except Exception:
                        pass
            import html as H
            txt = re.sub(r"\n{3,}", "\n\n", H.unescape(txt)).strip()
            if txt:
                textos.append(f"[Anexo: {nome}]\n{txt[:12000]}")
        except Exception as e:
            print(f"  Anexo {nome} não abriu: {type(e).__name__}")
    return "\n\n".join(textos), fotos


def conteudo_completo(imap, msg, tid, de):
    """Junta corpo, anexos, links e fotos de todas as mensagens da assessoria na conversa, mais o texto dos .docx/.pdf."""
    try:
        msgs = mensagens_do_remetente(imap, tid, de) or [msg]
    except Exception:
        msgs = [msg]
    textos, anexos, links, fotos = [], [], [], []
    for m in msgs:
        t, a, l = T.corpo_e_anexos(m)
        dt, df = documentos(m)
        textos.append("\n\n".join(x for x in (t, dt) if x))
        anexos += a
        links += l
        fotos += imagens_do_email(m, l) + df
    vistos, unicas = set(), []
    for nome, dados in fotos:
        h = hashlib.sha1(dados).hexdigest()
        if h not in vistos:
            vistos.add(h)
            unicas.append((nome, dados))
    return "\n\n--- mensagem seguinte da mesma conversa ---\n\n".join(x for x in textos if x), anexos, links, unicas[:12]


def ja_espera_fotos(tid, de=""):
    """Já existe pedido de fotos para esta conversa (ou para este remetente): não manda outro."""
    for arq in glob.glob(os.path.join(PASTA_ESPERA, "*.json")):
        e = ler(arq, {})
        if e.get("conversa") == tid or (de and e.get("de") == de):
            return True
    return False


def encerrar_esperas(tid):
    for arq in glob.glob(os.path.join(PASTA_ESPERA, "*.json")):
        if ler(arq, {}).get("conversa") == tid:
            os.remove(arq)


def imagens_do_email(msg, links):
    """Fotos anexas (e inline com nome) e arquivos únicos do Google Drive. Devolve [(nome, bytes)]."""
    out = []
    for p in msg.walk():
        if p.is_multipart() or not p.get_content_type().startswith("image/"):
            continue
        dados = p.get_payload(decode=True) or b""
        if len(dados) < 12_000:      # ícones, logos e assinaturas (10/12: foto do WhatsApp é leve e tem de passar)
            continue
        out.append((T.texto_cab(p.get_filename() or "") or f"imagem-{len(out) + 1}.jpg", dados))
    for l in links:
        m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?id=)([\w-]{20,})", l)
        if not m or len(out) >= 10:
            continue
        try:
            req = urllib.request.Request(f"https://drive.google.com/uc?export=download&id={m.group(1)}", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                if r.headers.get_content_type().startswith("image/"):
                    out.append((f"drive-{m.group(1)[:8]}.jpg", r.read(15_000_000)))
        except Exception as e:
            print("  Drive não baixou:", type(e).__name__)
    return out[:10]


def preparar(fotos):
    """Abre, gira e filtra (lado menor >= 700 px). Devolve [(nome, caminho_local)]."""
    from PIL import Image, ImageOps
    os.makedirs(TMP, exist_ok=True)
    boas = []
    for nome, dados in fotos:
        try:
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(dados))).convert("RGB")
        except Exception:
            continue
        if min(im.size) < 360:       # 10/12/2026: antes 700, barrava foto de WhatsApp e capa de livro
            continue
        cam = os.path.join(TMP, hashlib.sha1(dados).hexdigest()[:12] + ".jpg")
        im.save(cam, "JPEG", quality=90)
        boas.append((nome, cam))
    return boas


# ---------------------------------------------------------------- Claude
FERR_FOTOS = {
    "name": "conferir_fotos",
    "description": "Confere cada foto contra a pauta (conferência foto × nome do Áfricas Play).",
    "input_schema": {"type": "object", "properties": {
        "fotos": {"type": "array", "items": {"type": "object", "properties": {
            "indice": {"type": "integer"},
            "usar": {"type": "boolean"},
            "quem": {"type": "string", "description": "Quem aparece, só se o e-mail, o nome do arquivo ou a legenda informada disser; 'cena do evento, sem ninguém em destaque' quando for o caso; vazio se não dá para saber."},
            "legenda": {"type": "string", "description": "Legenda curta para a matéria (ex.: 'Gilberto Gil'); sem inventar."},
            "problema": {"type": "string", "enum": ["nenhum", "sem_identificacao", "nao_e_foto_real", "fora_da_pauta", "ruim"],
                         "description": "sem_identificacao = foto real e da pauta, só falta saber o nome de quem aparece"},
            "motivo": {"type": "string"}}, "required": ["indice", "usar", "problema", "motivo"]}},
        "capa": {"type": "integer", "description": "Índice da melhor foto para capa entre as aprovadas (pessoa negra principal em foco); -1 se nenhuma."},
        "credito": {"type": "string", "description": "Crédito das fotos se o e-mail ou a página informar (ex.: 'Foto: Maria Silva'); vazio se não informar."}},
        "required": ["fotos", "capa"]},
}

REGRAS_FOTOS = """Você confere fotos para uma matéria do Áfricas Play (portal de cultura e protagonismo negro).
Regra inegociável: foto de uma pessoa com o nome de outra não pode acontecer. Em qualquer dúvida, NÃO use a foto.
Aprovar (usar = true) só se TODAS valerem:
1. É foto real (não é cartaz, flyer, card de divulgação com texto, logo, arte gráfica, print de tela nem montagem).
   EXCEÇÃO: a capa oficial de um livro, disco, EP, single ou filme PODE ser usada (usar = true) quando a pauta trata desse
   livro, disco ou filme OU quando ele é a base do assunto (ex.: pauta sobre terreiros tombados que cita o livro com os laudos);
   nesse caso a regra 1 e o tamanho pequeno não barram a capa, desde que dê para ler o título. Legenda: "Capa do livro <título>".
2. Tem a ver com a pauta (a pessoa, o grupo, o lugar ou o evento de que a matéria trata).
3. Está nítida e não pixelada.
4. Fotos mandadas pela própria assessoria junto com a pauta valem, mesmo sem o nome de quem aparece (10/12/2026, Washington:
   não travar a matéria por isso; os nomes são pedidos depois, no e-mail que avisa que a matéria subiu). Nesse caso:
   legenda "Divulgação" (sem nome nenhum) e "quem" vazio. Só ponha nome na legenda se o e-mail, o nome do arquivo ou a
   legenda informada disser quem é. Continua proibido: foto que claramente não é da pauta, ou dar a uma pessoa o nome de outra.
Não invente nomes: use só o que está no texto, no nome do arquivo ou na legenda informada."""


def conferir_fotos(fotos, contexto, nomes_informados=None):
    """fotos: [(nome_arquivo, caminho)]. Devolve (aprovadas [(caminho, legenda)], crédito) com a capa primeiro."""
    from PIL import Image
    import robo as R
    if not fotos:
        return [], ""
    blocos = []
    for i, (nome, cam) in enumerate(fotos[:8]):
        im = Image.open(cam)
        im.thumbnail((1024, 1024))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=80)
        info = f"Foto {i} | arquivo: {nome}"
        if nomes_informados and i < len(nomes_informados) and nomes_informados[i]:
            info += f" | quem aparece, segundo a assessoria: {nomes_informados[i]}"
        blocos.append({"type": "text", "text": info})
        blocos.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}})
    blocos.append({"type": "text", "text": "PAUTA E E-MAIL (pode estar cortado):\n" + contexto[:5000]})
    r = R.enviar_claude(REGRAS_FOTOS, blocos, FERR_FOTOS, max_tokens=1500)
    for f in r.get("fotos", []):     # registro do motivo de cada foto (para conferir por que uma foi recusada)
        if isinstance(f.get("indice"), int) and 0 <= f["indice"] < len(fotos[:8]):
            print(f"    foto {fotos[f['indice']][0][:50]}: {'usar' if f.get('usar') else 'NÃO usar'} ({(f.get('motivo') or '')[:300]})")
    for f in r.get("fotos", []):     # 10/12/2026 (Washington): falta de nome não trava; entra com crédito Divulgação, sem nome
        # foto real da assessoria só fica de fora se não for foto real, estiver ruim ou for de outro assunto (Washington, 10/12:
        # "mesmo se recebeu foto sem identificar coloque com Divulgação, não perca"; foto de grupo sem nomes entra)
        if not f.get("usar") and f.get("problema") not in ("nao_e_foto_real", "ruim", "fora_da_pauta"):
            f["usar"], f["legenda"] = True, "Divulgação"
    ok = {f["indice"]: f for f in r.get("fotos", []) if f.get("usar") and isinstance(f.get("indice"), int) and 0 <= f["indice"] < len(fotos[:8])}
    ordem = sorted(ok, key=lambda i: (i != r.get("capa"), i))
    return [(fotos[i][1], ok[i].get("legenda") or "") for i in ordem], (r.get("credito") or "").strip()


FERR_MATERIA = {
    "name": "entregar_materia_assessoria",
    "description": "Entrega a matéria escrita a partir do release da assessoria, mais os dados do e-mail para a assessoria.",
    "input_schema": {"type": "object", "properties": {
        "aprovada": {"type": "boolean"},
        "motivo": {"type": "string"},
        "titulo": {"type": "string", "description": "até 90 caracteres"},
        "linha_fina": {"type": "string", "description": "até 350 caracteres"},
        "corpo_html": {"type": "string", "description": "HTML só com p, h2, strong e a href; pirâmide invertida; até 3.500 caracteres; com o link de ingresso ou inscrição, se houver"},
        "artista": {"type": "string", "description": "Como chamar o protagonista no e-mail para a assessoria (ex.: 'Gilberto Gil', 'a Arena Cultural Dicró', 'o Coletivo Nosso Kilombo')."},
        "evento_nome": {"type": "string", "description": "Nome do evento com artigo (ex.: 'o Ocupa Dicró 2027'); vazio se não for evento."},
        "fala": {"type": "string", "description": "Só se for evento futuro: sugestão de fala de 20 a 40 segundos para o vídeo-convite, em primeira pessoa, sem abreviações nem siglas, sem data relativa ('hoje', 'amanhã'), terminando com 'Mais informações no Áfricas Play.'"},
        "perguntas": {"type": "array", "items": {"type": "string"}, "description": "Se não for evento futuro: 6 perguntas de entrevista para o YouTube, tiradas da pauta."}},
        "required": ["aprovada", "motivo"]},
}

INSTRUCAO_MATERIA = """

## Sua função agora: REDATOR de pauta de assessoria
Você recebe um release que uma assessoria de imprensa mandou para o Áfricas (é material cedido para publicar: não recuse por exclusividade).
Escreva a matéria seguindo a linha editorial acima, em português do Brasil, formato de jornal (pirâmide invertida), sem inventar nenhum dado:
use só o que está no release. Se houver link de ingresso, inscrição ou compra, ele vai SEMPRE no corpo, como <a href>.
Não cite a assessoria no texto. Não termine a matéria com rodapé ou chamada tipo "Quer mais informações? Acesse o site da Câmara", "site oficial", "leia mais no site" ou "para saber mais, acesse". Fonte e link só dentro do texto, quando for indispensável (ex.: link de inscrição, ingresso ou documento). Nunca mande o leitor para outro site no fim da matéria; o texto precisa estar completo sem isso. Datas por extenso no corpo ("15 de maio"), sem "hoje", "amanhã" ou "nesta quinta".
Recuse (aprovada = false) só se o release não tiver informação suficiente (o quê, quem, onde, quando) ou for publicidade de produto.
Entregue pela ferramenta entregar_materia_assessoria."""


def escrever_materia(contexto, links_uteis, evento_futuro):
    import robo as R
    linha = open(R.ARQ_LINHA, encoding="utf-8").read()
    pedido = (f"É evento futuro: {'sim' if evento_futuro else 'não'}\n"
              f"Links úteis do release (ingressos, inscrições, informações): {json.dumps(links_uteis, ensure_ascii=False)}\n\n{contexto[:12000]}")
    return R.enviar_claude(INSTRUCAO_MATERIA, pedido, FERR_MATERIA, max_tokens=4000, fixo=linha)


def inserir_fotos(corpo, n_meio):
    """Fotos do meio depois do 2º e do 4º parágrafo (poucas e simétricas)."""
    partes = re.split(r"(?<=</p>)", corpo)
    pos = [2, 4]
    for k in range(min(n_meio, 2), 0, -1):
        i = min(pos[k - 1], len(partes))
        partes.insert(i, "{FOTO%d}" % (k + 1))
    return "".join(partes)


# ---------------------------------------------------------------- ações
def cartao_painel(chave, tipo, titulo, texto, selo):
    os.makedirs(PASTA_FILA_PAINEL, exist_ok=True)
    gravar(os.path.join(PASTA_FILA_PAINEL, f"tri2-{hashlib.sha1(chave.encode()).hexdigest()[:10]}.json"),
           {"tipo": tipo, "titulo": titulo, "texto": texto, "quando": agora().strftime("%d/%m"), "aba": "assessorias",
            "fase": "info", "selo": selo, "fotos": []})


def na_fila(nome, para, assunto, texto, html, assin, responder_a="", extra=None):
    d = {"para": para, "assunto": assunto, "texto": texto, "html": html, "assinatura": assin}
    if responder_a:
        d["responder_a"] = responder_a
    d.update(extra or {})
    gravar(os.path.join(FILA_EMAIL, f"{agora():%Y-%m-%d}-{nome}.json"), d)


def ja_publicada(titulo, resumo):
    """Pauta que o robô do portal (ou a redação) já publicou por outra fonte: não publica de novo."""
    try:
        import mesmo_fato
    except Exception:
        return False
    lista = ler(os.path.join(PASTA, "estado", "publicadas.json"), [])[-300:]
    lista += [ler(f, {}) for f in glob.glob(os.path.join(PASTA, "materias", "*.json")) + glob.glob(os.path.join(PASTA, "materias", "prontas", "*.json"))]
    try:
        res, _ = mesmo_fato.repetida({"titulo": titulo, "linha_fina": resumo}, [m for m in lista if isinstance(m, dict)])
        return bool(res)
    except Exception:
        return False


def montar_e_publicar(p, fotos_aprovadas, credito, origem, token=""):
    """p: dados da pauta (de, saudacao, assessoria, contexto, classificacao, links_uteis, assinatura).
    Devolve o slug ou motivo de recusa."""
    import materia_assessoria as MA
    c = p["classificacao"]
    hoje = agora().strftime("%Y-%m-%d")
    evento_futuro = bool(c.get("evento") and (c.get("data_evento") or "9999") >= hoje)
    m = escrever_materia(p["contexto"], p.get("links_uteis", []), evento_futuro)
    if not m.get("aprovada") or not m.get("titulo") or not m.get("corpo_html"):
        return None, m.get("motivo") or "o redator recusou"
    cat = (c.get("categoria") or "cultura").lower()
    if re.search(r"expo [áa]frica brasil", p["contexto"], re.I):
        cat = "mundo"     # regra fixa
    s = slug(m["titulo"])
    if os.path.exists(os.path.join(PASTA, "materias", "prontas", f"{s}.json")) or glob.glob(os.path.join(PASTA, "materias", f"*-{s}.json")):
        return None, "já existe matéria com esse endereço"
    ficha = {"slug": s, "titulo": m["titulo"].strip(), "linha_fina": (m.get("linha_fina") or "").strip(),
             "corpo_html": inserir_fotos(m["corpo_html"], len(fotos_aprovadas) - 1), "categoria": cat,
             "fotos": [cam for cam, _ in fotos_aprovadas[:3]], "fotos_legendas": [leg for _, leg in fotos_aprovadas[:3]],
             "credito": credito or f"Fotos: Divulgação {p['assessoria']}",
             "assessoria": {"email": p["de"], "nome": p["assessoria"], "empresa": p["assessoria"], "saudacao": p["saudacao"]},
             "artista": m.get("artista") or c.get("pessoa_principal") or "vocês",
             "pedido": "convite" if evento_futuro else "entrevista", "evento": m.get("evento_nome", ""),
             "fala": m.get("fala", ""), "perguntas": (m.get("perguntas") or [])[:6], "assinatura": p["assinatura"],
             "fotos_texto": p.get("fotos_texto") or "Obrigado pelas fotos que vieram no release. Se tiverem mais, mandem com o nome de quem aparece.",
             "secao": {"protagonista": "Protagonistas", "politica": "Política"}.get(cat, cat.capitalize()),
             "origem": origem, "evento_em": c.get("data_evento", "") if evento_futuro else "", "gravar_pagina": True}
    if token:
        ficha["token"] = token
    r = MA.montar(ficha)
    return r["slug"], ""


def pedir_fotos(p, motivo):
    """Texto 5 + página de pedido de fotos; a pauta fica esperando em estado/triagem/espera-fotos/."""
    import cloudflare_publicar as CF
    c = p["classificacao"]
    rec = ler(ARQ_RECUPERAR, {})
    if p["de"] in rec:       # já recebeu o texto 5: só recria a espera para os links que ele recebeu, sem e-mail novo
        for tk in rec.pop(p["de"]):
            gravar(os.path.join(PASTA_ESPERA, f"{tk}.json"), {**p, "token": tk, "pagina": f"{FORM}/?t={tk}", "motivo": motivo,
                                                             "criado_em": agora().isoformat(timespec="seconds"), "recuperada": True})
        gravar(ARQ_RECUPERAR, rec)
        print(f"  Espera recuperada (sem e-mail novo) para {p['de']}")
        return
    token = novo_token()
    artista = c.get("pessoa_principal") or p.get("artista") or "vocês"
    titulo = c.get("titulo_pauta") or p.get("assunto", "")
    dados = {"nome": p["saudacao"], "assessoria": p["assessoria"], "email": p["de"], "materia": titulo, "artista": artista,
             "link": "", "redes": ["instagram", "facebook", "threads", "youtube"], "pedido": "fotos"}
    CF.gravar_pagina(token, dados)
    pag, rec = f"{FORM}/?t={token}", f"{FORM}/recusar?t={token}&tipo=sem_interesse"
    # trava: o texto 5 só sai se o formulário no ar já tem a página de pedido de fotos (versão de 09/12/2026)
    try:
        req = urllib.request.Request(pag, headers={"User-Agent": "Mozilla/5.0 (robo-africas)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            no_ar = "Falta pouco para a sua pauta" in r.read().decode("utf-8", "ignore")
    except Exception:
        no_ar = False
    if not no_ar:
        raise RuntimeError("o formulário no ar ainda não tem a página de pedido de fotos; o texto 5 espera")
    assunto, texto, html = TX.texto5(p["saudacao"], p.get("titulo_email") or titulo, artista, pag, rec, p["assinatura"])
    na_fila(f"texto5-{slug(titulo, 40)}", p["de"], assunto, texto, html, p["assinatura"], extra={"token": token})
    gravar(os.path.join(PASTA_ESPERA, f"{token}.json"), {**p, "token": token, "pagina": pag, "motivo": motivo,
                                                          "criado_em": agora().isoformat(timespec="seconds")})
    print(f"  Texto 5 (pedido de fotos) na fila para {p['de']}: {motivo}")


def tratar(imap, num, tid, de, para_arq, cadastro, recebeu, proc):
    _, partes = imap.fetch(num, "(BODY.PEEK[])")
    msg = email.message_from_bytes(partes[0][1])
    assunto = T.texto_cab(msg.get("Subject", ""))
    nome_rem = T.texto_cab(parseaddr(msg.get("From", ""))[0])
    try:
        data = parsedate_to_datetime(msg.get("Date")).astimezone(SP).strftime("%d/%m/%Y %H:%M")
    except Exception:
        data = ""
    dom = de.split("@")[-1]
    rec = recebeu.get(de, []) + [n for e, ns in recebeu.items() if dom not in T.GENERICOS and e.endswith("@" + dom) for n in ns]
    if T.ja_tratada(rec, data) and tid not in ler(ARQ_REPROCESSAR, []):
        return "ja_tratada"
    texto, anexos, links, fotos_email = conteudo_completo(imap, msg, tid, de)
    mat = T.material(anexos, links)
    mat["fotos_anexas"] = max(mat["fotos_anexas"], len(fotos_email))
    c, _ = T.classificar(f"{nome_rem} <{de}>", assunto, data, texto, mat)
    if para_arq and c.get("tipo") in ("pauta_assessoria", "nao_pauta"):
        c["araraquara"] = True
    # 10/12/2026: conversa nova (nunca respondemos nela) não é resposta a e-mail nosso; com material, é pauta
    if c.get("tipo") == "resposta_com_material":
        c["tipo"] = "pauta_assessoria"
    quem, como = T.no_cadastro(de, cadastro)
    hoje = agora().strftime("%Y-%m-%d")
    acao, explica, _ = T.acao_proposta(c, quem, como, bool(rec), mat, hoje)
    # 10/12/2026: pedido comercial ao Araraquara News (agência de mídia, governo) vai sempre para o painel, mesmo se o
    # classificador achar que é newsletter (caso DPZ / Governo de SP: confirmação de valores de anúncio)
    if para_arq and re.search(r"confirma[cç][aã]o de valores|\bcpm\b|or[cç]amento|cota[cç][aã]o|pedido de inser|\bPI\b|m[ií]dia ?kit|tabela de (pre[cç]os|valores)|autoriza[cç][aã]o de (veicula|m[ií]dia)", assunto, re.I) \
            and not T.AUTOMATICO.search(de):
        c["convite_real"], c["tipo"] = True, "nao_pauta"
        c.setdefault("resumo", "Pedido comercial de mídia para o Araraquara News.")
    # Araraquara News: e-mail do Araraquara News, dos dois veículos, ou fora da linha do Áfricas mas da região
    vai_an = acao == "araraquara" or c.get("veiculo") == "ambos" or (para_arq and c.get("convite_real")) or \
        (acao in ("fora_linha", "painel_resposta") and c.get("tipo") in ("pauta_assessoria", "nao_pauta") and AN.e_da_regiao(assunto + " " + texto))
    if de in T.NOSSOS:          # encaminhado pelo Washington para o Araraquara News: só o Araraquara News
        acao, vai_an = "araraquara", True
    assessoria = c.get("assessoria_nome") or (quem or {}).get("empresa") or nome_rem or dom
    saudacao = c.get("nome_contato") or (nome_rem.split()[0].capitalize() if nome_rem and "@" not in nome_rem and len(nome_rem.split()) <= 4 else f"equipe da {assessoria}")
    p = {"conversa": tid, "de": de, "assunto": assunto, "titulo_email": assunto, "saudacao": saudacao, "assessoria": assessoria,
         "classificacao": c, "assinatura": TX.assinatura(de), "message_id": msg.get("Message-ID", ""),
         "contexto": f"Assunto: {assunto}\nDe: {nome_rem} <{de}>\nData: {data}\n\n{texto}",
         "links_uteis": sorted({l.split('"')[0][:200] for l in links if LINK_UTIL.search(l)})[:6]}
    print(f"- {data} | {de} | {c.get('tipo')} | {acao}{' + Araraquara News' if vai_an else ''} | {assunto[:70]}")
    res_an = ""
    if vai_an:
        # 10/12/2026: o Araraquara News não responde ninguém, mas proposta comercial, anúncio e convite de verdade vão
        # para o painel do Washington (caso DPZ / Governo de SP pedindo valores de anúncio)
        if c.get("convite_real") or (c.get("tipo") == "nao_pauta" and re.search(r"anúnci|anunci|m[ií]dia|cpm|or[cç]amento|valores|tabela|proposta|patroc|publicidade|campanha", assunto + " " + texto[:3000], re.I)):
            try:
                import alerta_celular as AL
                AL.agendar(f"agenda-{tid}", f"Araraquara News: responder {nome_rem or de}", f"{c.get('resumo', '')}\n\nAssunto: {assunto}\nDe: {nome_rem} <{de}>")
                AL.alerta(f"an-{tid}", f"Araraquara News: {assunto[:60]}", f"{c.get('resumo', '')} · De: {nome_rem} <{de}>")
            except Exception as e:
                print(f"  Agenda não marcada ({type(e).__name__})")
            cartao_painel(tid, "Araraquara News: para você responder", c.get("titulo_pauta") or assunto,
                          f"{c.get('resumo', '')} · De: {nome_rem} <{de}>, {data}. Resposta sugerida: {c.get('resposta_sugerida') or '—'}", "Para responder")
            return "an:painel"
        res_an = AN.tratar(msg, de, assunto, p["contexto"], links, preparar(fotos_email), conferir_fotos,
                           f"e-mail de {de} ({data})")
        if acao in ("araraquara", "fora_linha") or de in T.NOSSOS:
            return res_an

    if acao == "painel_resposta":
        if c.get("convite_real") and not c.get("araraquara"):
            try:
                import alerta_celular as AL
                AL.agendar(f"agenda-{tid}", f"Responder convite: {nome_rem or de}", f"{c.get('resumo', '')}\n\nAssunto: {assunto}\nDe: {nome_rem} <{de}>\nResposta sugerida: {c.get('resposta_sugerida') or '—'}")
            except Exception as e:
                print(f"  Agenda não marcada ({type(e).__name__})")
            cartao_painel(tid, "Convite para responder", c.get("titulo_pauta") or assunto,
                          f"{c.get('resumo', '')} · De: {nome_rem} <{de}>, {data}. Resposta sugerida: {c.get('resposta_sugerida') or '—'}", "Para responder")
            # 10/12/2026 (caso Alice Buratto): convite que traz release com protagonismo negro também vira matéria
            passou = bool(c.get("evento") and c.get("data_evento") and c["data_evento"] < hoje)
            tem_release = mat["fotos_anexas"] > 0 or bool(mat["links_nuvem"]) or len(texto) > 1500
            if not (c.get("protagonismo_negro") and tem_release and not passou):
                return "convite_painel"
            acao = "publicar"
        else:
            return res_an or "ignorado"
    if acao == "lembrete":
        # 10/12/2026 (Washington): quem já é cadastrado ou já recebeu e-mail nosso também tem a pauta publicada;
        # depois vai o e-mail padrão (texto 1: link da matéria + pedido de material pela página). Substitui o texto 2.
        acao = "publicar"
    if acao not in ("publicar", "pedir_fotos"):
        return res_an or acao          # ignorar, araraquara, fora_linha, passou, nada, material
    if ja_publicada(c.get("titulo_pauta", ""), c.get("resumo", "")):
        return "ja_publicada"
    fotos = preparar(fotos_email)
    aprovadas, credito = conferir_fotos(fotos, p["contexto"]) if fotos else ([], "")
    if aprovadas and any(not (leg or "").strip() or "divulga" in (leg or "").lower() for _, leg in aprovadas):
        p["fotos_texto"] = ("Obrigado pelas fotos que vieram no release; publicamos com crédito de Divulgação. Para a legenda ficar "
                            "completa, pode nos dizer o nome de quem aparece em cada uma? Se tiverem mais fotos, mandem também.")
    if not aprovadas and ja_espera_fotos(tid, de):     # o pedido de fotos já foi para esta pauta: não manda de novo
        return "espera_fotos"
    if not aprovadas:
        pedir_fotos(p, "sem foto real" if not fotos else "fotos não passaram na conferência foto × nome")
        return "texto5"
    s, motivo = montar_e_publicar(p, aprovadas, credito, f"triagem automática {agora():%d/%m/%Y} ({'assessoria nova, primeira pauta' if not rec and not quem else 'assessoria conhecida, pauta por e-mail'})")
    if not s:
        print("  Não montada:", motivo)
        return "recusada:" + motivo[:60]
    encerrar_esperas(tid)      # a matéria saiu: o pedido de fotos antigo desta pauta não vale mais
    print("  Matéria pronta (entra sozinha em 30 minutos):", s)
    return "publicada:" + s


# ---------------------------------------------------------------- espera das fotos pela página
def fotos_da_pagina(token):
    import cloudflare_publicar as CF
    d = CF._dados()
    base = f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}"
    chaves = CF.api("GET", f"{base}/keys?prefix={urllib.parse.quote('f:' + token + ':')}&limit=100")["result"]
    saida = []
    for k in chaves:
        meta = json.loads(CF.api("GET", f"{base}/values/{urllib.parse.quote(k['name'], safe='')}", cru=True))
        dados = CF.api("GET", f"/accounts/{d['conta']}/r2/buckets/{CF.NOME_R2}/objects/{urllib.parse.quote(meta['key'], safe='/')}", cru=True)
        saida.append((meta, dados))
    return saida


def cuidar_esperas(imap):
    arquivos = sorted(glob.glob(os.path.join(PASTA_ESPERA, "*.json")))
    if not arquivos:
        return
    import cloudflare_publicar as CF
    try:
        respostas = CF.ler_respostas()
    except BaseException as e:
        print("Cloudflare não abriu agora; esperas ficam para a próxima rodada:", e)
        return
    for arq in arquivos:
        p = ler(arq, {})
        tk = p.get("token")
        rs = [r for r in respostas if r.get("token") == tk]
        if any(r.get("tipo") in ("sem_interesse", "descadastrar") for r in rs):
            os.remove(arq)
            print("Espera encerrada (recusa pela página):", tk)
            continue
        criado = datetime.fromisoformat(p.get("criado_em", agora().isoformat()))
        de = p.get("classificacao", {}).get("data_evento") or ""
        if agora() - criado > timedelta(days=20) or (de and de < agora().strftime("%Y-%m-%d")):
            os.remove(arq)
            print("Espera vencida (20 dias ou evento passou):", tk)
            continue
        n_redes = sum(1 for r in rs if r.get("tipo") == "redes")
        if not n_redes:
            continue
        # 23/12/2026: pauta já recusada com as fotos que vieram não volta a ser lida (KV grátis e crédito);
        # só tenta de novo se a assessoria mandar mais fotos pela página.
        if p.get("redes_vistas", 0) >= n_redes:
            continue
        try:
            recebidas = fotos_da_pagina(tk)
        except BaseException as e:
            print("Fotos da página não baixaram agora:", tk, e)
            continue
        if not recebidas:
            continue
        os.makedirs(TMP, exist_ok=True)
        fotos, nomes, creditos = [], [], set()
        for meta, dados in recebidas:
            pr = preparar([(meta.get("nome") or meta["key"].rsplit("/", 1)[-1], dados)])
            if pr:
                fotos.append(pr[0])
                nomes.append(meta.get("pessoa", ""))
                creditos.add(meta.get("credito", ""))
        if not p.get("contexto"):        # pautas registradas à mão: o robô busca o e-mail original
            msg = mensagem_da_conversa(imap, p["conversa"], p["de"])
            if msg is not None:
                texto, _, links = T.corpo_e_anexos(msg)
                p["contexto"] = f"Assunto: {T.texto_cab(msg.get('Subject', ''))}\nDe: {p['de']}\n\n{texto}"
                p["links_uteis"] = sorted({l.split('"')[0][:200] for l in links if LINK_UTIL.search(l)})[:6]
        if not p.get("contexto"):
            continue
        aprovadas, cred = conferir_fotos(fotos, p["contexto"], nomes)
        if not aprovadas:
            cartao_painel("fotos-" + tk, "Fotos recebidas não passaram na conferência", p["classificacao"].get("titulo_pauta", ""),
                          f"A {p['assessoria']} mandou {len(fotos)} foto(s) pela página, mas nenhuma passou na conferência foto × nome. A matéria não foi publicada.", "Conferir")
            p["fotos_recusadas"] = agora().isoformat(timespec="seconds")
            p["redes_vistas"] = n_redes
            gravar(arq, p)
            continue
        cred = cred or "; ".join(x for x in creditos if x)
        p["fotos_texto"] = "Obrigado pelas fotos enviadas pela página, com o nome de quem aparece. Se tiverem mais, é só mandar por lá."
        s, motivo = montar_e_publicar(p, aprovadas, cred, f"triagem automática {agora():%d/%m/%Y} (fotos chegaram pela página)", token=tk)
        if s:
            os.remove(arq)
            print("Fotos chegaram; matéria pronta (entra sozinha em 30 minutos):", s)
        else:
            print("Fotos chegaram, mas a matéria não foi montada:", motivo)
            p["nao_montada"] = (motivo or "")[:300]
            p["redes_vistas"] = n_redes
            gravar(arq, p)


# ---------------------------------------------------------------- forçados (pedidos à mão)
def cuidar_forcados(imap, proc):
    lista = ler(ARQ_FORCAR, [])
    for it in lista:
        if it.get("feito"):
            continue
        if it.get("acao") == "pedir_fotos":
            msg = mensagem_da_conversa(imap, it["conversa"], it["de"])
            if msg is None:
                print("Forçado: e-mail original não achado:", it["de"])
                continue
            assunto = T.texto_cab(msg.get("Subject", ""))
            nome_rem = T.texto_cab(parseaddr(msg.get("From", ""))[0])
            texto, anexos, links = T.corpo_e_anexos(msg)
            c, _ = T.classificar(f"{nome_rem} <{it['de']}>", assunto, "", texto, T.material(anexos, links))
            assessoria = c.get("assessoria_nome") or nome_rem or it["de"].split("@")[-1]
            c["pessoa_principal"] = it.get("artista") or c.get("pessoa_principal")
            p = {"conversa": it["conversa"], "de": it["de"], "assunto": assunto, "titulo_email": assunto,
                 "saudacao": c.get("nome_contato") or f"equipe da {assessoria}", "assessoria": assessoria,
                 "assinatura": TX.assinatura(it["de"]), "classificacao": c, "message_id": msg.get("Message-ID", ""),
                 "contexto": f"Assunto: {assunto}\nDe: {nome_rem} <{it['de']}>\n\n{texto}",
                 "links_uteis": sorted({l.split('"')[0][:200] for l in links if LINK_UTIL.search(l)})[:6]}
            try:
                pedir_fotos(p, "pauta boa sem foto real (lista de 09/12)")
            except RuntimeError as e:
                print("Forçado fica para a próxima rodada:", e)
                continue
        quando = agora().isoformat(timespec="seconds")
        for t in [it["conversa"]] + it.get("outras_conversas", []):
            proc[t] = {"em": quando, "acao": "forçado: " + it.get("acao", ""), "de": it.get("de", "")}
        it["feito"] = quando
    if lista:
        gravar(ARQ_FORCAR, lista)


def main():
    if agora().hour < 6:          # 10/12/2026 (Washington): das 6h à meia-noite, todos os dias; madrugada não roda
        print("Madrugada: a triagem volta às 6h.")
        return
    proc = ler(ARQ_PROC, None)
    if proc is None:     # primeira rodada: o que a etapa 1 já leu foi tratado à mão em 09/12
        proc = {e["conversa"]: {"em": "2026-12-09", "acao": "etapa 1 (tratado à mão)"}
                for e in ler(os.path.join(PASTA, "estado", "triagem", "etapa1.json"), {}).get("emails", [])}
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(T.CONTA, senha)
    feitos = 0
    try:
        cuidar_forcados(imap, proc)
        cadastro = ler(os.path.join(PASTA, "assessorias", "cadastro.json"), {}).get("pessoas", [])
        respondidas = T.conversas_respondidas(imap, (agora() - timedelta(days=DIAS + 1)).strftime("%d-%b-%Y"))
        lista = candidatos(imap)
        reproc = set(ler(ARQ_REPROCESSAR, []))
        for num, tid, de, para_arq in lista:
            if tid in proc:
                continue
            if tid in respondidas and tid not in reproc:
                proc[tid] = {"em": agora().isoformat(timespec="seconds"), "acao": "já respondida por nós"}
                continue
            if feitos >= MAX_POR_RODADA:
                break
            feitos += 1
            try:
                r = tratar(imap, num, tid, de, para_arq, cadastro, quem_ja_recebeu(), proc)
            except Exception as e:
                print(f"  Erro em {de}: {type(e).__name__}: {e}; tento de novo na próxima rodada")
                continue
            proc[tid] = {"em": agora().isoformat(timespec="seconds"), "acao": r, "de": de}
            if tid in reproc:
                reproc.discard(tid)
                gravar(ARQ_REPROCESSAR, sorted(reproc))
        cuidar_esperas(imap)
        try:
            AN.responder_publicadas()      # Araraquara News: agradecimento com link quando a matéria entra no site
        except Exception as e:
            print("Agradecimentos do Araraquara News: erro", e)
    finally:
        try:
            imap.logout()
        except Exception:
            pass
        gravar(ARQ_PROC, proc)
    if glob.glob(os.path.join(FILA_EMAIL, "*.json")):
        subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])
    print(f"Triagem automática: {feitos} e-mail(s) novo(s) tratados nesta rodada.")


if __name__ == "__main__":
    main()
