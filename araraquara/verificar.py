"""Araraquara News: folha de contato das pastas Região e Trânsito do Drive."""
import os, sys, io, urllib.request
from PIL import Image, ImageDraw
ids = {"pedagio-bueno": "10vaQzqVDKZ5Elcnyhse1Fh8G847uxnpW", "saude.png": "1xX1Xd4tEJ_J9lvDHt-9IhMxkMR33tKMP",
       "regiao.png": "1xUzq5E0TfY3RTZ3p7Karz7oRGoWBW15E", "2015_9_2": "1xPsDXe0asLOPRed0f_7k7vcKj_4WubJf",
       "5913871": "1QH2_KJVCUB0W7ny5_ksyGi1uDQ3KVY7a", "imigrantes": "1I4-O0niD37_jqirpwhDPGJH_0jzQKYrR",
       "ambulancia-1": "1LFHG_dad0BaWh1D_g_Ealp7PpWaFyq6k", "sirene-1": "1at1UeQSWIb3Nk_0QX396CTdlOU-G2jFG"}
W, H = 320, 220
m = Image.new("RGB", (W * 4, (H + 22) * 2), "white"); d = ImageDraw.Draw(m)
for k, (n, i) in enumerate(ids.items()):
    try:
        req = urllib.request.Request(f"https://lh3.googleusercontent.com/d/{i}", headers={"User-Agent": "Mozilla/5.0"})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert("RGB"); im.thumbnail((W, H))
        m.paste(im, ((k % 4) * W, (k // 4) * (H + 22)))
    except Exception as e:
        n += " ERRO"
    d.text(((k % 4) * W + 3, (k // 4) * (H + 22) + H + 4), n, fill="black")
os.makedirs("araraquara/estado", exist_ok=True)
m.save("araraquara/estado/folha-drive.jpg", quality=80)
