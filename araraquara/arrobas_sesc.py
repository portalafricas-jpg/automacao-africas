"""Araraquara News: lê os posts públicos do @sescararaquara (consulta gratuita business_discovery, pela conta do
@africasplay) e tira os @ dos artistas e grupos citados, para collab e marcação. Só leitura."""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ferramentas"))
import concorrentes as c
token = (os.environ.get("META_PAGE_TOKEN") or "").strip()
ig = (os.environ.get("IG_USER_ID") or "").strip()
c.POSTS = 60
dados, erro = c.consultar(token, ig, "sescararaquara")
if erro:
    sys.exit("Erro: " + erro)
posts = dados.get("media", {}).get("data", [])
print("conta:", dados.get("username"), "| posts lidos:", len(posts))
for p in posts[:3]:
    print("EXEMPLO:", (p.get("caption") or "")[:300].replace("\n", " "))
arq = "araraquara/arrobas.json"
try:
    base = json.load(open(arq))
except Exception:
    base = {"sempre_sesc": "@sescararaquara", "artistas": {}}
for p in dados.get("media", {}).get("data", []):
    cap = p.get("caption") or ""
    for h in set(re.findall(r"@([A-Za-z0-9._]{3,30})", cap)):
        h = h.rstrip(".")
        if h.lower() in ("sescararaquara", "sescsp", "sesc"):
            continue
        item = base["artistas"].setdefault(h.lower(), {"arroba": "@" + h, "posts": []})
        trecho = re.sub(r"\s+", " ", cap)[:160]
        if p.get("permalink") not in [x["link"] for x in item["posts"]]:
            item["posts"].append({"link": p.get("permalink"), "data": (p.get("timestamp") or "")[:10], "trecho": trecho})
json.dump(base, open(arq, "w"), ensure_ascii=False, indent=1)
print(len(base["artistas"]), "arrobas")
for h, v in sorted(base["artistas"].items()):
    print(v["arroba"], "|", v["posts"][0]["data"], "|", v["posts"][0]["trecho"][:110])
