"""Mostra os comentários do @africasplay no @araraquara_news e o que o robô decidiria. Não publica nada."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import comentarios as c, comentarios_an as a, regras_app_an
c.TOKEN, c.PAGINA, c.IG = a.chave_da_conta()
c.INSTRUCAO = c.INSTRUCAO.replace("do Áfricas Play, portal de jornalismo negro", "do Araraquara News, portal de notícias de Araraquara e região") + regras_app_an.REGRAS_AN
nos = 0
for m in c.meta("GET", f"{c.IG}/media", {"fields": "id,caption,permalink,timestamp,comments_count", "limit": "60"})["data"]:
    if not m.get("comments_count"):
        continue
    for k in c.meta("GET", f"{m['id']}/comments", {"fields": "id,text,username,timestamp,replies{username,text}", "limit": "50"}).get("data", []):
        resp = [r["text"] for r in (k.get("replies") or {}).get("data", []) if r.get("username") == "araraquara_news"]
        nos += not resp
        if k.get("username") == "africasplay":
            t = (m.get("caption") or "").split("\n")[0][:120]
            print(k["timestamp"], m["permalink"], "| POST:", t, "| COMENTÁRIO:", k["text"], "| RESPOSTA:", resp or "nenhuma")
            if not resp:
                print("   decisão:", c.classificar(k, {"titulo": t, "link": a.SITE}))
print("Comentários sem resposta nos 60 últimos posts:", nos)
