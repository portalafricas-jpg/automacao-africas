# Teste de busca no Unsplash por profissão (só imprime o resultado, não grava nada)
import json, os, urllib.parse, urllib.request
chave = (os.environ.get("UNSPLASH_ACCESS_KEY") or "").strip()
for termo in ["nurse", "electrician", "engineer", "salesperson"]:
    q = urllib.parse.urlencode({"query": termo, "per_page": 2, "orientation": "landscape"})
    req = urllib.request.Request("https://api.unsplash.com/search/photos?" + q, headers={"Authorization": "Client-ID " + chave, "Accept-Version": "v1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        print("TERMO", termo, "total", d.get("total"))
        for f in d.get("results", []):
            print("  FOTO", f["urls"]["regular"], "| autor:", f["user"].get("name"), "| link:", f["links"]["html"])
    except Exception as e:
        print("TERMO", termo, "ERRO", e)
