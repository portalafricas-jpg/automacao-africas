"""Prévia (não publica): traz a foto da capa das vagas e o último post dos clientes para montar a imagem de exemplo."""
import base64, io, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
from PIL import Image
def mostra(nome, url, larg, q):
    try:
        im = Image.open(io.BytesIO(requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"}).content)).convert("RGB")
        print("@@@ tam", nome, im.size)
        im.thumbnail((larg, larg * 2)); b = io.BytesIO(); im.save(b, "JPEG", quality=q); t = base64.b64encode(b.getvalue()).decode()
        for i in range(0, len(t), 6000): print(f"@@@B64 {nome} {t[i:i+6000]}")
    except Exception as e: print("@@@ ERRO", nome, type(e).__name__, str(e)[:120])
mostra("vagas", "https://drive.google.com/uc?export=download&id=1UloXz7K2sdcfdMg2lSLP_L1S65jeIHM8", 1200, 82)
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
for u in ("unimedararaquara", "galpaoestofados", "vilacopos.araraquara"):
    d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,profile_picture_url,media.limit(1){{caption,timestamp,media_url,thumbnail_url}}}}"})["business_discovery"]
    m = d["media"]["data"][0]; print("@@@ LEG", u, "|", (m.get("caption") or "").replace("\n", " ")[:160])
    mostra(u, m.get("thumbnail_url") or m.get("media_url"), 600, 78); mostra(u + "-logo", d.get("profile_picture_url"), 120, 80)
for u in ("https://portal.api.gupy.io/api/job?name=araraquara&limit=20", "https://portal.api.gupy.io/api/v1/jobs?city=Araraquara&limit=20", "https://employability-portal.gupy.io/api/v1/jobs?jobName=operador&city=Araraquara"):
    x = requests.get(u, timeout=25); print("@@@ GUPY", x.status_code, u[:60], x.text[:300].replace("\n", " "))
