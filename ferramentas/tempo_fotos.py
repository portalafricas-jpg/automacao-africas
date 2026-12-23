# Baixa fotos gratuitas do Unsplash só para as peças de tempo (sol, chuva, nublado).
import os, json, urllib.request, urllib.parse
KEY = (os.environ.get("UNSPLASH_ACCESS_KEY") or "").strip()
BUSCAS = {"sol": "sunny blue sky", "chuva": "rain storm", "nublado": "cloudy overcast sky"}
OUT = "tempo/fotos"
os.makedirs(OUT, exist_ok=True)
if not KEY:
    raise SystemExit("UNSPLASH_ACCESS_KEY ausente")
for nome, termo in BUSCAS.items():
    q = urllib.parse.urlencode({"query": termo, "per_page": 3, "orientation": "landscape"})
    req = urllib.request.Request("https://api.unsplash.com/search/photos?" + q,
                                 headers={"Authorization": "Client-ID " + KEY, "Accept-Version": "v1"})
    dados = json.load(urllib.request.urlopen(req, timeout=30))
    for i, foto in enumerate(dados.get("results", []), 1):
        url = foto["urls"]["regular"]
        autor = foto["user"]["name"]
        with urllib.request.urlopen(url, timeout=60) as r, open(f"{OUT}/{nome}-{i}.jpg", "wb") as f:
            f.write(r.read())
        with open(f"{OUT}/{nome}-{i}.txt", "w") as f:
            f.write(f"Foto: {autor} / Unsplash\n{foto['links']['html']}\n")
        print("ok", nome, i, autor)
