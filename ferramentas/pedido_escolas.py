"""Pedido de autorização às escolas de samba (preparado em 09/12/2026, DESLIGADO).

Manda o modelo 14 de emails/modelos.md ("vimos o post X; podemos usar as fotos e o vídeo no Áfricas, com crédito
e collab?") e lê as respostas. Não usa a API do Claude.

ENVIO DESLIGADO: só envia e só lê respostas se assessorias/pedido-escolas-config.json tiver
"envio_ligado": true E "aprovado_por_washington": true. Desligado, só monta a prévia do que sairia
(estado/relatorios/pedido-escolas-previa.md), sem enviar nada.

Regras:
- Sai de redacao@africas.com.br, para todos os e-mails da escola na mesma mensagem.
- No máximo 1 e-mail por semana para cada escola; nunca o mesmo modelo duas vezes seguidas.
- Post: o mais recente "bom para pauta" do radar (estado/radar-escolas.json) ainda não pedido.
- Respostas: "pode usar" -> "autorizada": true; e-mail certo indicado -> ajusta escolas-samba.json e cadastro.json;
  "não temos interesse" ou pedido para parar -> a escola sai da lista; o que não entender vira aviso no relatório.
"""
import email
import imaplib
import json
import os
import random
import re
import smtplib
import ssl
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_CONFIG = os.path.join(RAIZ, "assessorias", "pedido-escolas-config.json")
ARQ_ESCOLAS = os.path.join(RAIZ, "assessorias", "escolas-samba.json")
ARQ_CADASTRO = os.path.join(RAIZ, "assessorias", "cadastro.json")
ARQ_HIST = os.path.join(RAIZ, "assessorias", "pedido-escolas.json")
ARQ_RADAR = os.path.join(RAIZ, "estado", "radar-escolas.json")
ARQ_MODELOS = os.path.join(RAIZ, "emails", "modelos.md")
ARQ_PREVIA = os.path.join(RAIZ, "estado", "relatorios", "pedido-escolas-previa.md")
ARQ_REL = os.path.join(RAIZ, "estado", "relatorios", "pedido-escolas.md")

CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub
REMETENTE = "Áfricas Play <redacao@africas.com.br>"
NOSSOS = {CONTA, "redacao@africas.com.br"}
BRT = timezone(timedelta(hours=-3))
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

PARAR = ("nao quero mais receber", "nao queremos mais receber", "nao queremos receber", "nao quero receber",
         "remov", "tirar da lista", "tire da lista", "descadastr", "parar de receber", "nao enviar mais", "nao mandem mais", "unsubscribe")
SEM_INTERESSE = ("nao temos interesse", "sem interesse", "nao autorizamos", "nao podem usar", "nao pode usar")
AUTORIZA = ("pode usar", "podem usar", "autorizamos", "autorizado", "esta autorizado", "pode publicar",
            "podem publicar", "fiquem a vontade", "fique a vontade")
EMAIL_CERTO = ("email certo", "email correto", "e-mail certo", "e-mail correto", "enviar para", "mandar para",
               "falar com", "contato e", "nosso email", "nosso e-mail", "encaminhe para", "envie para")

ARTIGO_TEMA = {"ensaio": "do ensaio", "fantasia": "da fantasia", "barracão": "do barracão",
               "comunidade": "da comunidade", "samba-enredo": "do samba-enredo", "bateria": "da bateria",
               "rainha": "da rainha", "carnavalesco": "do carnavalesco", "desfile": "do desfile"}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()


def ler(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def salvar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def ligado(cfg):
    return cfg.get("envio_ligado") is True and cfg.get("aprovado_por_washington") is True


# ---------- modelos ----------

def carregar_modelos():
    texto = open(ARQ_MODELOS, encoding="utf-8").read()
    secao = texto.split("## 14. Escolas de samba", 1)[1]
    secao = secao.split("\n## ", 1)[0]
    modelos = {}
    for bloco in re.split(r"\n### Versão ", secao)[1:]:
        letra, resto = bloco.split("\n", 1)
        m = re.search(r"\*\*Assunto:\*\*\s*(.+)", resto)
        corpo = resto[m.end():].strip().split("\n---", 1)[0].strip()
        modelos[letra.strip()] = {"assunto": m.group(1).strip(), "corpo": corpo}
    if len(modelos) < 3:
        raise SystemExit("Não achei as versões do modelo 14 em emails/modelos.md.")
    return modelos


def descrever(post):
    tema = (post.get("temas") or [""])[0]
    base = {"vídeo": "o vídeo", "foto": "a foto", "carrossel": "as fotos"}.get(post.get("tipo"), "o post")
    return f"{base} {ARTIGO_TEMA[tema]}" if tema in ARTIGO_TEMA else base


def preencher(modelo, escola, post):
    try:
        data = datetime.fromisoformat(post["data"].replace("+0000", "+00:00")).astimezone(BRT).strftime("%d/%m")
    except Exception:
        data = "estes dias"
    trocas = {"[escola]": escola["nome"], "[o post]": descrever(post), "[data do post]": data,
              "[link do post]": post.get("permalink", "")}
    assunto, corpo = modelo["assunto"], modelo["corpo"]
    for k, v in trocas.items():
        assunto, corpo = assunto.replace(k, v), corpo.replace(k, v)
    return assunto, corpo


# ---------- quem recebe ----------

def escolher_envios(cfg, escolas, hist, radar, modelos, agora):
    dias = int(cfg.get("dias_entre_envios_por_escola", 7))
    limite = int(cfg.get("envios_por_rodada", 5))
    posts = sorted(radar.get("posts", {}).values(), key=lambda p: p.get("data", ""), reverse=True)
    fila = []
    for esc in escolas:
        if len(fila) >= limite:
            break
        if esc.get("autorizada") is True or not esc.get("emails"):
            continue
        h = hist.setdefault(esc["nome"], {"situacao": "aguardando", "envios": []})
        if h["situacao"] in ("autorizada", "sem_interesse", "parar"):
            continue
        if h["envios"]:
            ultimo = datetime.fromisoformat(h["envios"][-1]["data"])
            if agora - ultimo < timedelta(days=dias):
                continue
        pedidos = {e["post_id"] for e in h["envios"]}
        post = next((p for p in posts if p.get("escola") == esc["nome"] and p.get("bom_para_pauta")
                     and p["id"] not in pedidos), None)
        if not post:
            continue
        anterior = h["envios"][-1]["modelo"] if h["envios"] else None
        letra = random.choice([k for k in modelos if k != anterior])
        assunto, corpo = preencher(modelos[letra], esc, post)
        fila.append({"escola": esc, "post": post, "modelo": letra, "assunto": assunto, "corpo": corpo})
    return fila


def gravar_previa(fila, agora, cfg):
    linhas = [f"# Pedido às escolas de samba — prévia ({agora.strftime('%d/%m/%Y %H:%M')})", "",
              "**ENVIO DESLIGADO** — nada foi enviado. Aguardando aprovação do Washington." if not ligado(cfg)
              else "Envio ligado.", "", f"E-mails que sairiam nesta rodada: {len(fila)}", ""]
    for f in fila:
        linhas += [f"## {f['escola']['nome']} (versão {f['modelo']})", "",
                   f"Para: {', '.join(f['escola']['emails'])}", f"Assunto: {f['assunto']}", "", f["corpo"], ""]
    os.makedirs(os.path.dirname(ARQ_PREVIA), exist_ok=True)
    with open(ARQ_PREVIA, "w", encoding="utf-8") as fp:
        fp.write("\n".join(linhas))


# ---------- envio ----------

def senha():
    s = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not s:
        raise SystemExit("Falta GMAIL_SENHA_APP no cofre.")
    return s


def enviar(fila, hist, agora):
    smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
    smtp.login(CONTA, senha())
    try:
        for f in fila:
            msg = EmailMessage()
            msg["From"] = REMETENTE
            msg["To"] = ", ".join(f["escola"]["emails"])
            msg["Reply-To"] = "redacao@africas.com.br"
            msg["Subject"] = f["assunto"]
            msg["Date"] = formatdate(localtime=False)
            msg["Message-ID"] = make_msgid(domain="africas.com.br")
            msg.set_content(f["corpo"])
            smtp.send_message(msg)
            hist[f["escola"]["nome"]]["envios"].append({
                "data": agora.isoformat(timespec="seconds"), "modelo": f["modelo"], "post_id": f["post"]["id"],
                "permalink": f["post"].get("permalink"), "para": f["escola"]["emails"], "message_id": msg["Message-ID"]})
            print(f"Enviado: {f['escola']['nome']} (versão {f['modelo']})")
    finally:
        smtp.quit()


# ---------- respostas ----------

def texto_da_mensagem(msg):
    partes = msg.walk() if msg.is_multipart() else [msg]
    for p in partes:
        if p.get_content_type() == "text/plain" and not p.get_filename():
            try:
                t = p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
            except Exception:
                continue
            # tira a parte citada (o nosso e-mail original)
            t = re.split(r"\n(?:Em .{5,120} escreveu:|On .{5,120} wrote:|-----Original Message-----)", t)[0]
            return "\n".join(l for l in t.splitlines() if not l.lstrip().startswith(">"))
    return ""


def classificar(texto):
    base = sem_acento(texto).replace("e-mail", "email")
    if any(k in base for k in PARAR):
        return "parar"
    if any(k in base for k in SEM_INTERESSE):
        return "sem_interesse"
    if any(k in base for k in AUTORIZA):
        return "autorizada"
    if any(sem_acento(k).replace("e-mail", "email") in base for k in EMAIL_CERTO) and EMAIL_RE.search(texto):
        return "email_certo"
    return "nao_entendi"


def ajustar_emails(esc, novos, cadastro, agora):
    antigos = list(esc["emails"])
    esc["emails"] = novos
    pessoas = cadastro.setdefault("pessoas", [])
    por_email = {(p.get("email") or "").lower(): p for p in pessoas}
    modelo = next((por_email[a.lower()] for a in antigos if a.lower() in por_email), {})
    for a in antigos:
        p = por_email.get(a.lower())
        if p and a.lower() not in [n.lower() for n in novos]:
            p["situacao"] = "substituido"
            p["obs"] = (p.get("obs", "") + f" A escola indicou outro e-mail em {agora:%d/%m/%Y}: {', '.join(novos)}.").strip()
    for n in novos:
        if n.lower() not in por_email:
            pessoas.append({"email": n, "nome": esc["nome"], "apelidos": [], "tipo": modelo.get("tipo", "convidado"),
                            "grupo": modelo.get("grupo", f"escola_samba_{esc.get('estado', '')}"),
                            "instagram": (esc.get("instagram") or [""])[0], "empresa": n.split("@")[1],
                            "situacao": modelo.get("situacao", "convidado"), "convite": "pendente",
                            "prioridade": modelo.get("prioridade", 1), "verificado": True,
                            "origem": f"resposta da escola ({agora:%d/%m/%Y})", "obs": ""})
    cadastro["atualizado_em"] = agora.strftime("%Y-%m-%d")


def ler_respostas(escolas, hist, cadastro, agora):
    """Só leitura na caixa (não marca como lida). Olha respostas vindas dos e-mails das escolas que já receberam pedido."""
    avisos = []
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha())
    try:
        imap.select("INBOX", readonly=True)
        for esc in escolas:
            h = hist.get(esc["nome"])
            if not h or not h["envios"] or h["situacao"] in ("autorizada", "sem_interesse", "parar"):
                continue
            desde = datetime.fromisoformat(h["envios"][0]["data"]).strftime("%d-%b-%Y")
            vistas = set(h.setdefault("respostas_vistas", []))
            for endereco in esc["emails"]:
                _, dados = imap.search(None, f'(FROM "{endereco}" SINCE {desde})')
                for num in (dados[0] or b"").split():
                    _, partes = imap.fetch(num, "(BODY.PEEK[])")
                    msg = email.message_from_bytes(partes[0][1])
                    mid = msg.get("Message-ID") or num.decode()
                    if mid in vistas:
                        continue
                    vistas.add(mid)
                    texto = texto_da_mensagem(msg)
                    tipo = classificar(texto)
                    assunto = str(make_header(decode_header(msg.get("Subject", ""))))
                    de = parseaddr(msg.get("From", ""))[1]
                    if tipo == "autorizada":
                        esc["autorizada"] = True
                        h["situacao"] = "autorizada"
                        h["autorizada_em"] = agora.strftime("%Y-%m-%d")
                        h["autorizada_por"] = de
                    elif tipo in ("sem_interesse", "parar"):
                        h["situacao"] = tipo
                    elif tipo == "email_certo":
                        novos = [e for e in dict.fromkeys(EMAIL_RE.findall(texto)) if e.lower() not in NOSSOS]
                        if novos:
                            ajustar_emails(esc, novos, cadastro, agora)
                        else:
                            tipo = "nao_entendi"
                    if tipo == "nao_entendi":
                        avisos.append({"escola": esc["nome"], "de": de, "assunto": assunto, "trecho": texto.strip()[:300]})
                    print(f"Resposta de {esc['nome']} ({de}): {tipo}")
            h["respostas_vistas"] = sorted(vistas)
    finally:
        imap.logout()
    return avisos


def main():
    cfg = ler(ARQ_CONFIG, {})
    agora = datetime.now(BRT)
    dados_escolas = ler(ARQ_ESCOLAS, {"escolas": []})
    escolas = dados_escolas["escolas"]
    hist = ler(ARQ_HIST, {})
    radar = ler(ARQ_RADAR, {"posts": {}})
    modelos = carregar_modelos()

    if not ligado(cfg):
        fila = escolher_envios(cfg, escolas, json.loads(json.dumps(hist)), radar, modelos, agora)
        gravar_previa(fila, agora, cfg)
        print(f"ENVIO DESLIGADO (aguardando o 'sim' do Washington). Prévia com {len(fila)} e-mails em {ARQ_PREVIA}.")
        return

    cadastro = ler(ARQ_CADASTRO, {"pessoas": []})
    avisos = ler_respostas(escolas, hist, cadastro, agora)
    fila = escolher_envios(cfg, escolas, hist, radar, modelos, agora)
    gravar_previa(fila, agora, cfg)
    if "--so-respostas" not in sys.argv:
        enviar(fila, hist, agora)
    salvar(ARQ_HIST, hist)
    salvar(ARQ_ESCOLAS, dados_escolas)
    salvar(ARQ_CADASTRO, cadastro)
    linhas = [f"# Pedido às escolas de samba — {agora:%d/%m/%Y %H:%M}", "",
              f"- Enviados nesta rodada: {len(fila) if '--so-respostas' not in sys.argv else 0}",
              f"- Autorizadas: {', '.join(e['nome'] for e in escolas if e.get('autorizada')) or 'nenhuma'}", ""]
    if avisos:
        linhas += ["## Respostas que o robô não entendeu (Washington confere)", ""]
        linhas += [f"- {a['escola']} ({a['de']}) — {a['assunto']}: {a['trecho']}" for a in avisos]
    with open(ARQ_REL, "w", encoding="utf-8") as fp:
        fp.write("\n".join(linhas) + "\n")


if __name__ == "__main__":
    main()
