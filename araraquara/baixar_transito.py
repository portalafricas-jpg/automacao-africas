"""Araraquara News: baixa fotos genéricas (sem pessoas reconhecíveis) de trânsito e acidentes para o banco do Drive."""
import json, os, urllib.request, urllib.parse
CHAVE = os.environ["UNSPLASH_ACCESS_KEY"]
PASTA = "araraquara/banco-transito"
os.makedirs(PASTA, exist_ok=True)
buscas = ["highway traffic brazil", "ambulance emergency lights", "tow truck road", "car crash road", "police car lights night",
          "road accident", "highway trucks", "traffic cones road"]
lista = []
for b in buscas:
    q = urllib.parse.urlencode({"query": b, "per_page": 4, "orientation": "landscape", "content_filter": "high"})
    req = urllib.request.Request(f"https://api.unsplash.com/search/photos?{q}", headers={"Authorization": f"Client-ID {CHAVE}"})
    dados = json.load(urllib.request.urlopen(req, timeout=30))
    for f in dados.get("results", [])[:2]:
        nome = f"{b.replace(' ', '-')}-{f['id']}.jpg"
        urllib.request.urlretrieve(f["urls"]["regular"], os.path.join(PASTA, nome))
        try:  # a Unsplash pede para registrar o download
            urllib.request.urlopen(urllib.request.Request(f["links"]["download_location"], headers={"Authorization": f"Client-ID {CHAVE}"}), timeout=20)
        except Exception:
            pass
        lista.append({"arquivo": nome, "busca": b, "descricao": f.get("alt_description"), "autor": f["user"]["name"], "pagina": f["links"]["html"]})
json.dump(lista, open(os.path.join(PASTA, "lista.json"), "w"), ensure_ascii=False, indent=1)
print(len(lista), "fotos")
