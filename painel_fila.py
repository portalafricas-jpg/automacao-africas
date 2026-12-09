"""Fila de aprovação do painel, com foto real (Parte C, 09/12/2026). Sem usar o Claude e sem gastar o crédito do plano.

Roda logo depois dos botões (painel-acoes.yml, a cada 15 minutos). Junta o que espera Washington e manda para a
etiqueta "painel-fila" do Gmail (sem enviar e-mail): uma mensagem por peça, com as fotos em miniatura dentro do
próprio texto (o painel lê pelo conector do Gmail e mostra a imagem). Peça decidida ou que mudou sai da etiqueta.

De onde vêm as peças:
  1. estado/painel/fila/*.json  peças que os robôs ou o Claude preparam (ex.: o robô da triagem). Campos:
       id, tipo, titulo, texto, quando, aba, arq (arquivo que o botão Aprovar marca), fotos (caminhos no repositório),
       categorias (true para pedir a categoria do site), pacote (linha do painel, para a chave do Automático),
       decidido (true = sai da fila).
Chave do Automático ligada (estado/painel/config.json): a peça daquela linha é aprovada sozinha e não entra na fila.
Matéria pronta de assessoria: o painel_acoes.py agenda sozinha (30 min, com botão Pausar), decisão do Washington em 09/12/2026.
  2. materias/prontas/*.json   matérias prontas que ainda não foram aprovadas: Aprovar pede a categoria do site.
  3. materias/*.json            matérias agendadas que ainda não saíram (e as pausadas): botões Pausar e Liberar.
  4. calendario/*/*/roteiro.json  episódios do Calendário Afro sem "aprovado".
Nada é publicado aqui: só mostra. Quem aplica é o painel_acoes.py, quando Washington aperta o botão.
"""
import base64
import glob
import hashlib
import imaplib
import io
import json
import os
import re
import time
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub
ETIQUETA = "painel-fila"
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
CATEGORIAS = [["protagonista", "Protagonistas"], ["cultura", "Cultura"], ["ancestralidade", "Ancestralidade"],
              ["cotidiano", "Cotidiano"], ["mundo", "Mundo"], ["politica", "Política"]]
MAX_FOTOS = 3


def ler(caminho, padrao):
    try:
        return json.load(open(caminho, encoding="utf-8"))
    except Exception:
        return padrao


def rel(caminho):
    return os.path.relpath(caminho, PASTA).replace(os.sep, "/")


def local(foto):
    """Caminho no repositório de uma foto (aceita o endereço raw do GitHub). Vazio se não existe aqui."""
    foto = str(foto or "")
    if foto.startswith(RAW):
        foto = foto[len(RAW):]
    if foto.startswith("http"):
        return ""
    cam = os.path.join(PASTA, foto)
    return cam if os.path.isfile(cam) else ""


def miniatura(cam, largura=360):
    """Foto em miniatura (JPG ~25 KB) como data URI, para ir dentro da mensagem do Gmail."""
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(cam)).convert("RGB")
        im.thumbnail((largura, largura * 2))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=68, optimize=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        print("Miniatura falhou:", rel(cam), type(e).__name__)
        return ""


def fotos_da_materia(m):
    lista = [m.get("imagem")] + re.findall(r'src="([^"]+)"', m.get("corpo_html", ""))
    vistos, saida = set(), []
    for f in lista:
        c = local(f)
        if c and c not in vistos:
            vistos.add(c)
            saida.append(c)
    return saida[:MAX_FOTOS]


def quando_txt(iso):
    try:
        d = datetime.fromisoformat(iso).astimezone(SP)
        return d.strftime("%d/%m às %Hh%M").replace("h00", "h")
    except Exception:
        return ""


def automatico(pacote):
    """Chave do Automático do painel (Parte B): ligada na linha (ou em "todos") = a peça é aprovada sozinha."""
    a = (ler(os.path.join(PASTA, "estado", "painel", "config.json"), {}).get("automatico") or {})
    return bool(a.get("todos") or (pacote and a.get(pacote)))


def aprovar_sozinho(cam, pacote, decidir=False):
    d = ler(cam, None)
    if not isinstance(d, dict):
        return False
    d.update(aprovado=True, aprovado_em=datetime.now(SP).strftime("%d/%m/%Y %H:%M"), aprovado_por=f"automatico:{pacote}")
    d.pop("pausado", None)
    if decidir:
        d["decidido"] = True
    json.dump(d, open(cam, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Automático ({pacote}): aprovado sozinho {rel(cam)}")
    return True


def coletar():
    itens = []
    # 1. peças preparadas pelos robôs ou pelo Claude
    for f in sorted(glob.glob(os.path.join(PASTA, "estado", "painel", "fila", "*.json"))):
        d = ler(f, {})
        if not d or d.get("decidido") or d.get("aprovado"):
            continue
        if d.get("fase") != "info" and not d.get("categorias") and not d.get("pausado") and automatico(d.get("pacote")):
            alvo = os.path.join(PASTA, d["arq"]) if d.get("arq") and str(d["arq"]).endswith(".json") and os.path.isfile(os.path.join(PASTA, d["arq"])) else f
            if aprovar_sozinho(alvo, d.get("pacote")):
                if alvo != f:
                    aprovar_sozinho(f, d.get("pacote"), decidir=True)
                continue
        itens.append({
            "id": "f-" + os.path.basename(f)[:-5], "tipo": d.get("tipo", "Peça"), "titulo": d.get("titulo", ""),
            "texto": d.get("texto", ""), "quando": d.get("quando", ""), "aba": d.get("aba", ""),
            "arq": d.get("arq") or rel(f), "fase": d.get("fase") or ("pausada" if d.get("pausado") else "aprovar"),
            "selo": d.get("selo", ""),
            "categorias": CATEGORIAS if d.get("categorias") else None, "sugestao": d.get("categoria", ""),
            "_fotos": [c for c in (local(x) for x in d.get("fotos", [])) if c][:MAX_FOTOS]})
    # 2. matérias prontas sem aprovação
    for f in sorted(glob.glob(os.path.join(PASTA, "materias", "prontas", "*.json"))):
        m = ler(f, {})
        if not m or m.get("aprovado"):
            continue
        pend = "; ".join(m.get("pendente") or [])
        if m.get("correcao"):
            pend = "correção pedida: " + m["correcao"].get("texto", "")
        itens.append({
            "id": "p-" + os.path.basename(f)[:-5], "tipo": "Matéria pronta · site e redes", "titulo": m.get("titulo", ""),
            "texto": (m.get("linha_fina", "") + (" Pendente: " + pend if pend else "")).strip(),
            "quando": "Sai ao aprovar", "aba": "pacotes", "arq": rel(f),
            "fase": "pausada" if m.get("pausado") else "aprovar", "categorias": CATEGORIAS,
            "sugestao": m.get("categoria", ""), "credito": m.get("credito_imagem", ""), "_fotos": fotos_da_materia(m)})
    # 3. matérias agendadas que ainda não saíram, e as pausadas
    feitas = set(ler(os.path.join(PASTA, "estado", "materias-manuais.json"), []))
    agora = datetime.now(SP)
    for f in sorted(glob.glob(os.path.join(PASTA, "materias", "*.json")) + glob.glob(os.path.join(PASTA, "materias", "*.json.pausada"))):
        nome = os.path.basename(f)
        pausada = nome.endswith(".pausada")
        if nome.replace(".pausada", "") in feitas:
            continue
        m = ler(f, {})
        try:
            quando = datetime.fromisoformat(m.get("publicar_em", ""))
            futuro, recente = quando > agora, quando > agora - timedelta(days=3)
        except Exception:
            futuro = recente = False
        if not (futuro or (pausada and recente)):   # pausada antiga (ex.: Expo) não volta para a fila
            continue
        itens.append({
            "id": "a-" + nome.replace(".json", "").replace(".pausada", ""), "tipo": "Matéria agendada · site",
            "titulo": m.get("titulo", ""), "texto": m.get("linha_fina", ""),
            "quando": ("Pausada" if pausada else quando_txt(m.get("publicar_em", ""))), "aba": "pacotes", "arq": rel(f),
            "fase": "pausada" if pausada else "agendada", "credito": m.get("credito_imagem", ""),
            "categoria": m.get("categoria", ""), "_fotos": fotos_da_materia(m)})
    # 4. Calendário Afro sem aprovação
    for f in sorted(glob.glob(os.path.join(PASTA, "calendario", "*", "*", "roteiro.json"))):
        r = ler(f, {})
        if not r or r.get("aprovado") not in (None, False):
            continue
        if not r.get("pausado") and automatico("cal") and aprovar_sozinho(f, "cal"):
            continue
        pasta = os.path.dirname(f)
        fotos = sorted(glob.glob(os.path.join(pasta, "imagens", "*.jpg")) + glob.glob(os.path.join(pasta, "imagens", "*.png")))
        itens.append({
            "id": "c-" + rel(pasta).replace("/", "-"), "tipo": "Calendário Afro · roteiro",
            "titulo": r.get("titulo") or os.path.basename(pasta), "texto": str(r.get("resumo") or r.get("curto") or "")[:300],
            "quando": os.path.basename(pasta)[:2] + "/" + rel(pasta).split("/")[1][-2:], "aba": "calendario",
            "arq": rel(f), "fase": "pausada" if r.get("pausado") else "aprovar", "_fotos": fotos[:MAX_FOTOS]})
    for it in itens:
        it["id"] = re.sub(r"[^A-Za-z0-9_.-]", "", it["id"])[:70]
        base = {k: v for k, v in it.items() if k != "_fotos"}
        base["fotos_arq"] = [rel(c) + ":" + str(int(os.path.getmtime(c))) for c in it["_fotos"]]
        it["hash"] = hashlib.sha1(json.dumps(base, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
    return itens


def sincronizar(itens):
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha)
    imap.create(ETIQUETA)
    imap.select(ETIQUETA)
    _, ids = imap.search(None, "ALL")
    existentes = {}
    for num in (ids[0].split() if ids and ids[0] else []):
        _, cab = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
        bruto = cab[0][1].decode(errors="ignore") if cab and isinstance(cab[0], tuple) else ""
        m = re.search(r"painel-fila (\S+) (\S+)", bruto)
        if m:
            existentes[(m.group(1), m.group(2))] = num
        else:
            existentes[("?", num.decode())] = num
    querem = {(it["id"], it["hash"]): it for it in itens}
    sair = [num for chave, num in existentes.items() if chave not in querem]
    if sair:
        imap.store(b",".join(sair), "+X-GM-LABELS", "\\Trash")
    novos = 0
    for chave, it in querem.items():
        if chave in existentes:
            continue
        corpo = {k: v for k, v in it.items() if k != "_fotos"}
        corpo["fotos"] = [x for x in (miniatura(c) for c in it["_fotos"]) if x]
        corpo["formato"] = 1
        corpo["gerado_em"] = datetime.now(SP).strftime("%d/%m/%Y %H:%M")
        msg = EmailMessage()
        msg["From"] = msg["To"] = CONTA
        msg["Subject"] = f"painel-fila {it['id']} {it['hash']}"
        msg.set_content(json.dumps(corpo, ensure_ascii=False, separators=(",", ":")))
        imap.append(ETIQUETA, "(\\Seen)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
        novos += 1
    imap.logout()
    print(f"Fila do painel: {len(itens)} peça(s); {novos} nova(s) ou mudada(s); {len(sair)} saíram.")
    for it in itens:
        print(f"  - {it['id']} ({it['fase']}): {it['titulo'][:70]} · {len(it['_fotos'])} foto(s)")


if __name__ == "__main__":
    import sys
    itens = coletar()
    if "--ver" in sys.argv:
        for it in itens:
            print(it["id"], it["fase"], it["quando"], it["titulo"][:60], [rel(c) for c in it["_fotos"]])
        raise SystemExit
    sincronizar(itens)
