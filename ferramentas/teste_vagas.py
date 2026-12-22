"""Prévia: fotos recentes dos perfis oficiais das empresas (consulta oficial da Meta), em miniatura. Não publica."""
import base64, io, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
from PIL import Image, ImageDraw
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
for u in ("assaiatacadista", "assaiatacadistaoficial", "assai.atacadista", "cpflenergia", "cpfl.energia", "piracanjuba", "piracanjubaoficial", "luiztonin", "luiztoninatacadista", "luiz.tonin", "toninsuperatacado", "savegnagosupermercados", "savegnago", "bigdutchmanbrasil"):
    try: d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,followers_count,media.limit(50){{media_type,media_url,permalink,timestamp,children{{media_type,media_url}}}}}}"})["business_discovery"]
    except Exception as e: print(f"@@@ @{u} -> {str(e)[:45]}"); continue
    fs = [m["media_url"] for m in d.get("media", {}).get("data", []) if m["media_type"] != "VIDEO" and m.get("media_url")][:24]
    print(f"@@@ @{u} | {d.get('name')} | {d.get('followers_count')} | fotos {len(fs)}")
    if not fs: continue
    S = Image.new("RGB", (8 * 180, 3 * 180), "white")
    for k, f in enumerate(fs):
        try: i = Image.open(io.BytesIO(requests.get(f, timeout=30).content)).convert("RGB"); i.thumbnail((176, 176)); S.paste(i, (k % 8 * 180, k // 8 * 180)); ImageDraw.Draw(S).text((k % 8 * 180 + 4, k // 8 * 180 + 4), str(k), fill="red")
        except Exception: pass
    b = io.BytesIO(); S.save(b, "JPEG", quality=70); t = base64.b64encode(b.getvalue()).decode()
    for i in range(0, len(t), 6000): print(f"@@@B64 {u} {t[i:i+6000]}")
