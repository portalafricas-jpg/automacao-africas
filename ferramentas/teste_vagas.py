"""Prévia: traz fotos da biblioteca do Araraquara News para conferir a capa das vagas. Não publica."""
import base64, io, requests
from PIL import Image
for n, i in (("assai1", "1IkbsnlR5pqQSUSXTadaysExxaThGP7H5"), ("assai2", "1284Nu4wAJ7S7Huu-D2Oyr8RlrNWRM2kR"), ("raizen", "1LVDql-VZpFwWmIMETzelhneq0M8l7seh")):
    r = requests.get(f"https://lh3.googleusercontent.com/d/{i}", timeout=40, headers={"User-Agent": "Mozilla/5.0"})
    try: im = Image.open(io.BytesIO(r.content)).convert("RGB")
    except Exception as e: print("@@@", n, r.status_code, type(e).__name__); continue
    print("@@@", n, im.size); b = io.BytesIO(); im.thumbnail((1300, 1300)); im.save(b, "JPEG", quality=85); t = base64.b64encode(b.getvalue()).decode()
    for k in range(0, len(t), 6000): print(f"@@@B64 {n} {t[k:k+6000]}")
