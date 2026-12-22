"""Diagnóstico do direct (22/12/2026): a Meta deixa ler conversas e saber quem segue? Mostra só contagens, nunca nomes nem mensagens."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import comentarios as c, comentarios_an as an


def ver(nome):
    try:
        r = c.meta("GET", f"{c.PAGINA}/conversations", {"platform": "instagram", "limit": "15",
                   "fields": "updated_time,participants,messages.limit(4){from,created_time,message}"}).get("data", [])
    except Exception as e:
        print("RESULTADO", nome, "conversas: NÃO |", str(e)[:200]); return
    print("RESULTADO", nome, "conversas lidas:", len(r), "| com mensagens:", sum(1 for x in r if x.get("messages")))
    sim = nao = erro = 0; motivo = ""
    for x in r:
        pessoas = [p["id"] for p in (x.get("participants") or {}).get("data", []) if p["id"] != c.IG]
        for i in pessoas[:1]:
            try:
                p = c.meta("GET", i, {"fields": "is_user_follow_business"})
                if "is_user_follow_business" not in p: erro += 1; motivo = "campo não veio"
                elif p["is_user_follow_business"]: sim += 1
                else: nao += 1
            except Exception as e:
                erro += 1; motivo = str(e)[:160]
    print("RESULTADO", nome, "seguem:", sim, "| não seguem:", nao, "| sem resposta:", erro, "|", motivo)


ver("Áfricas")
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
ver("Araraquara News")
