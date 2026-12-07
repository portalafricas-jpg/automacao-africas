"""Confere se cada @ do Instagram das escolas de samba existe (pedido de Washington em 07/12/2026).

Usa a consulta gratuita da Meta (business_discovery), pela conta do @africasplay. Só lê, não publica nada.
Conta pessoal ou fechada não responde a essa consulta: fica como "não deu para conferir".
Grava o resultado em assessorias/escolas-samba.json (campo instagram_conferido).
"""
import json, os, urllib.parse, urllib.request

ARQ = "assessorias/escolas-samba.json"
TOKEN = os.environ.get("META_PAGE_TOKEN") or os.environ["META_USER_TOKEN"]
IG = os.environ["IG_USER_ID"]


def consultar(usuario):
    campos = f"business_discovery.username({usuario}){{username,name,followers_count,media_count,biography,website}}"
    url = f"https://graph.facebook.com/v21.0/{IG}?fields={urllib.parse.quote(campos)}&access_token={TOKEN}"
    try:
        return json.loads(urllib.request.urlopen(url, timeout=40).read()).get("business_discovery")
    except urllib.error.HTTPError as e:
        return {"erro": json.loads(e.read() or b"{}").get("error", {}).get("message", str(e))}


dados = json.load(open(ARQ))
for esc in dados["escolas"]:
    for arroba in esc["instagram"]:
        r = consultar(arroba.lstrip("@"))
        if r and "erro" not in r:
            esc["instagram_conferido"][arroba] = {"ok": True, "nome": r.get("name"), "seguidores": r.get("followers_count"),
                                                  "posts": r.get("media_count"), "bio": (r.get("biography") or "")[:150]}
            print(f"OK   {arroba:34} {r.get('name')} | {r.get('followers_count')} seguidores")
        else:
            esc["instagram_conferido"][arroba] = {"ok": False, "motivo": (r or {}).get("erro", "sem resposta")[:200]}
            print(f"FALHOU {arroba:32} {esc['nome']} -> {(r or {}).get('erro','sem resposta')[:120]}")
json.dump(dados, open(ARQ, "w"), ensure_ascii=False, indent=1)
