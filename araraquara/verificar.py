"""Araraquara News: lista as fotos (id e nome) de cada pasta do banco do Drive e faz uma folha de contato da pasta pedida."""
import json, os, re, sys, io, html, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo
from PIL import Image, ImageDraw
banco = json.load(open("araraquara/banco-fotos.json"))
saida = {}
for tema, pastas in banco.items():
    if tema.startswith("_"):
        continue
    for p in pastas:
        pag = robo.baixar(f"https://drive.google.com/embeddedfolderview?id={p}#grid")
        saida[f"{tema}:{p}"] = [{"id": i, "nome": html.unescape(n)} for i, n in re.findall(r'id="entry-([A-Za-z0-9_-]{20,})".*?flip-entry-title">(.*?)<', pag, re.S)]
json.dump(saida, open("araraquara/estado/banco-lista.json", "w"), ensure_ascii=False, indent=1)
fotos = saida["policia:1UWhcVo0g-QuIHNzwqLCJTbQODyffZKY0"]
W, H = 260, 180
m = Image.new("RGB", (W * 5, (H + 20) * ((len(fotos) + 4) // 5)), "white"); d = ImageDraw.Draw(m)
for k, f in enumerate(fotos):
    try:
        req = urllib.request.Request(f"https://lh3.googleusercontent.com/d/{f['id']}", headers={"User-Agent": "Mozilla/5.0"})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert("RGB"); im.thumbnail((W, H))
        m.paste(im, ((k % 5) * W, (k // 5) * (H + 20)))
    except Exception:
        pass
    d.text(((k % 5) * W + 3, (k // 5) * (H + 20) + H + 3), f"{k} {f['nome'][:34]}", fill="black")
m.save("araraquara/estado/folha-drive.jpg", quality=80)
print({k: len(v) for k, v in saida.items()})
