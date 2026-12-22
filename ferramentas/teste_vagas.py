"""Consulta: título no RSS do site e telas do post de vagas no Instagram (só leitura)."""
import base64, io, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
from PIL import Image
b = requests.get("https://www.araraquaranews.com.br/noticias.xml", timeout=40, headers={"User-Agent": "Mozilla/5.0"}); print("@@@ enc", b.encoding, b.apparent_encoding)
for t in re.findall(rb"<title>.*?</title>", b.content, re.S):
    if b"vagas de emprego em Arar" in t: print("@@@ cru", t)
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
d = c.meta("GET", "17882486112572928", {"fields": "caption,permalink,comments_count,children{media_url}"}); print("@@@", d["permalink"], d.get("comments_count")); print("@@@LEG", ascii(d["caption"]))
for n, k in enumerate(d["children"]["data"]):
    i = Image.open(io.BytesIO(requests.get(k["media_url"], timeout=30).content)).convert("RGB"); i.thumbnail((500, 700)); f = io.BytesIO(); i.save(f, "JPEG", quality=75); t = base64.b64encode(f.getvalue()).decode()
    for z in range(0, len(t), 6000): print(f"@@@B64 ig{n} {t[z:z+6000]}")
