"""Busca fotos gratuitas de árvore de Natal (Unsplash) e deixa em natal-fotos/ para baixar como artefato."""
import json, os, urllib.parse, urllib.request
CHAVE = os.environ["UNSPLASH_ACCESS_KEY"]
PASTA = "natal-fotos"
os.makedirs(PASTA, exist_ok=True)
lista = []
q = urllib.parse.urlencode({"query": "christmas tree decorated", "per_page": 6, "orientation": "landscape"})
req = urllib.request.Request(f"https://api.unsplash.com/search/photos?{q}", headers={"Authorization": f"Client-ID {CHAVE}"})
for i, f in enumerate(json.load(urllib.request.urlopen(req, timeout=30)).get("results", [])[:6]):
    nome = f"arvore-{i+1}.jpg"
    urllib.request.urlretrieve(f["urls"]["regular"], os.path.join(PASTA, nome))
    lista.append({"arquivo": nome, "autor": f["user"]["name"], "pagina": f["links"]["html"]})
json.dump(lista, open(os.path.join(PASTA, "lista.json"), "w"), ensure_ascii=False, indent=1)
print(len(lista), "fotos")
