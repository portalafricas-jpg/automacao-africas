"""Diagnóstico do Comente APP: mostra só os comentários das contas do Washington e se já foram respondidos."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import comentarios as c, comentarios_an as an
CONTAS = {"washington_andrade1", "africasplay", "araraquara_news"}
def ver(nome, nosso):
    posts = c.meta("GET", f"{c.IG}/media", {"fields": "id,caption,timestamp,comments_count", "limit": "60"}).get("data", [])
    print("RESULTADO", nome, len(posts), "posts; com comentário:", sum(bool(p.get("comments_count")) for p in posts))
    for p in posts:
        if not p.get("comments_count"): continue
        r = c.meta("GET", f"{p['id']}/comments", {"fields": "id,text,username,from,timestamp,replies{username}", "limit": "50"}).get("data", [])
        meus = [x for x in r if (x.get("username") or "").lower() in CONTAS - {nosso}]
        if meus or len(r) != p["comments_count"]:
            print("RESULTADO", nome, p["timestamp"][5:16], (p.get("caption") or "")[:45].replace("\n", " "), "| contador", p["comments_count"], "| lidos", len(r), "|",
                  [(x["username"], x["text"][:20], x["timestamp"][11:19], "respondido" if x.get("replies") else "sem resposta") for x in meus])
ver("Áfricas", "africasplay")
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
ver("Araraquara News", "araraquara_news")
