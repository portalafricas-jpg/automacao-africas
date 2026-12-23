"""Apaga no Facebook da unidade o post replicado no horário pedido (HH:MM de hoje, horário de Brasília).
Uso: python3 seicho/apagar.py HH:MM. O Instagram não permite apagar por API: isso é feito no app.
"""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
API = "https://graph.facebook.com/v26.0/"
SP = timezone(timedelta(hours=-3))
TOKEN = os.environ["META_USER_TOKEN"].strip()
agora = datetime.now(SP)
alvo = datetime.strptime(sys.argv[1], "%H:%M").replace(year=agora.year, month=agora.month, day=agora.day, tzinfo=SP)

def chamar(caminho, dados=None, metodo="GET", token=TOKEN):
    dados = dict(dados or {}, access_token=token)
    url = API + caminho + ("?" + urllib.parse.urlencode(dados) if metodo == "GET" else "")
    req = urllib.request.Request(url, data=(urllib.parse.urlencode(dados).encode() if metodo == "DELETE" else None), method=metodo)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")

contas = chamar("me/accounts", {"fields": "id,access_token,instagram_business_account{username}", "limit": 100})
pagina = next(p for p in contas["data"] if (p.get("instagram_business_account") or {}).get("username", "").lower() == "seichonoieararaquara")
posts = chamar(pagina["id"] + "/posts", {"fields": "id,created_time,message", "limit": 20}, token=pagina["access_token"])
for p in posts.get("data", []):
    t = datetime.strptime(p["created_time"], "%Y-%m-%dT%H:%M:%S%z").astimezone(SP)
    if abs((t - alvo).total_seconds()) < 1800:
        print("apagando", p["id"], t.strftime("%d/%m %H:%M"), (p.get("message") or "")[:60].replace("\n", " "))
        print(chamar(p["id"], {}, metodo="DELETE", token=pagina["access_token"]))
