"""Aviso por e-mail a cada clique no botão "Fale no WhatsApp" do rodízio de clientes do Araraquara News (23/12/2026).

O clique passa pelo worker clique-an (cloudflare/clique.js), que grava no KV. Este robô roda a cada 5 minutos,
manda um e-mail para contato@araraquaranews.com.br por clique e só então apaga o registro. Se o envio falhar, o registro fica para a próxima rodada.
Uso:
  python araraquara/cliques_an.py publicar   -> cria o KV e publica o worker (precisa do CLOUDFLARE_API_TOKEN)
  python araraquara/cliques_an.py avisar     -> envia os avisos pendentes (precisa de GMAIL_CONTA e GMAIL_SENHA_APP)
"""
import json
import os
import smtplib
import ssl
import sys
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path[:0] = [RAIZ]
import cloudflare_publicar as cf  # noqa: E402

NOME_WORKER = "clique-an"
NOME_KV = "cliques-araraquara-news"
ARQ_CONFIG = os.path.join(AQUI, "cliques-an.json")
ARQ_CODIGO = os.path.join(RAIZ, "cloudflare", "clique.js")
# Destino do aviso: a caixa definida no Secret AVISO_DESTINO; sem ele, a própria conta do Gmail do robô.
DESTINO = os.environ.get("AVISO_DESTINO") or os.environ.get("GMAIL_CONTA", "")
BRASIL = timezone(timedelta(hours=-3))


def namespace(cid):
    for ns in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"]:
        if ns["title"] == NOME_KV:
            return ns["id"]
    return cf.api("POST", f"/accounts/{cid}/storage/kv/namespaces", {"title": NOME_KV})["result"]["id"]


def publicar():
    cid = cf.conta()
    ns = namespace(cid)
    codigo = open(ARQ_CODIGO, "rb").read()
    meta = {"main_module": "clique.js", "compatibility_date": "2024-11-01",
            "bindings": [{"type": "kv_namespace", "name": "KV", "namespace_id": ns}]}
    fronteira = "----africas" + uuid.uuid4().hex
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(meta).encode() + b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"clique.js\"; filename=\"clique.js\"\r\n"
        f"Content-Type: application/javascript+module\r\n\r\n".encode() + codigo + b"\r\n",
        f"--{fronteira}--\r\n".encode(),
    ]
    cf.api("PUT", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}", b"".join(partes),
           {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = cf.subdominio(cid)
    cf.api("POST", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}/subdomain", {"enabled": True})
    endereco = f"https://{NOME_WORKER}.{sub}.workers.dev"
    with open(ARQ_CONFIG, "w", encoding="utf-8") as f:
        json.dump({"endereco": endereco, "conta": cid, "kv": ns}, f, ensure_ascii=False, indent=1)
    print("Clique publicado:", endereco)


def quando_em_brasilia(iso):
    try:
        return datetime.fromisoformat(iso).astimezone(BRASIL).strftime("%d/%m/%Y às %H:%M")
    except Exception:
        return iso


def mensagem(r):
    cliente = r.get("cliente") or "cliente"
    e = EmailMessage()
    e["From"] = f"Avisos Araraquara News <{os.environ['GMAIL_CONTA']}>"   # o contato@ não aceita mensagem de si mesmo (bounce 23/12)
    e["To"] = DESTINO
    e["Subject"] = f"Clique no WhatsApp: {cliente}"
    e["Date"] = formatdate(localtime=False)
    e["Message-ID"] = make_msgid(domain="araraquaranews.com.br")
    usuario = f" (@{r['usuario']})" if r.get("usuario") else ""
    texto = (
        f"Alguém clicou em \"Fale no WhatsApp\" no rodízio de clientes do Araraquara News.\n\n"
        f"Cliente: {cliente}{usuario}\n"
        f"Quando: {quando_em_brasilia(r.get('quando', ''))}\n"
        f"Publicação que estava na página: {r.get('post') or 'não informada'}\n"
        f"WhatsApp do cliente: {r.get('whatsapp', '')}\n"
    )
    e.set_content(texto)
    return e


def avisar():
    cfg = json.load(open(ARQ_CONFIG, encoding="utf-8"))
    base = f"/accounts/{cfg['conta']}/storage/kv/namespaces/{cfg['kv']}"
    chaves = cf.api("GET", f"{base}/keys?prefix={urllib.parse.quote('clique:', safe='')}&limit=1000")["result"]
    if not chaves:
        print("Nenhum clique novo.")
        return
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        raise SystemExit("Falta GMAIL_SENHA_APP no cofre.")
    smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
    smtp.login(os.environ["GMAIL_CONTA"], senha)
    enviados = 0
    for k in sorted(chaves, key=lambda x: x["name"]):
        nome = k["name"]
        r = json.loads(cf.api("GET", f"{base}/values/{urllib.parse.quote(nome, safe='')}", cru=True))
        smtp.send_message(mensagem(r))   # só apaga depois do envio: se falhar, fica para a próxima rodada
        cf.api("DELETE", f"{base}/values/{urllib.parse.quote(nome, safe='')}")
        enviados += 1
        print("Aviso enviado:", r.get("cliente"), "|", quando_em_brasilia(r.get("quando", "")))
    smtp.quit()
    print(f"Avisos enviados: {enviados}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "publicar":
        publicar()
    elif modo == "avisar":
        avisar()
    else:
        raise SystemExit("Uso: publicar ou avisar")
