"""Araraquara News: quais páginas/Instagram a chave da Meta alcança e formato das legendas do Instagram do AN."""
import os, requests
U = (os.environ.get("META_USER_TOKEN") or "").strip()
API = "https://graph.facebook.com/v21.0/"
r = requests.get(API + "me/accounts", params={"access_token": U, "limit": 100,
    "fields": "id,name,access_token,tasks,instagram_business_account{id,username}"}, timeout=60).json()
if "error" in r: print("ERRO", r["error"].get("message"))
for p in r.get("data", []):
    ig = p.get("instagram_business_account") or {}
    print("PAGINA", p["id"], p["name"], "| IG", ig.get("id"), ig.get("username"), "| TAREFAS", p.get("tasks"))
    if "araraquara" in (p["name"] + (ig.get("username") or "")).lower() and ig.get("id"):
        m = requests.get(API + ig["id"] + "/media", params={"access_token": p["access_token"], "limit": 4,
            "fields": "id,caption,permalink,timestamp,media_type,comments_count"}, timeout=60).json()
        for x in m.get("data", []):
            print("  POST", x.get("timestamp"), x.get("media_type"), x.get("comments_count"), repr((x.get("caption") or "")[:400]))
        if "error" in m: print("  ERRO MIDIA", m["error"].get("message"))
