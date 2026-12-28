# Teste SEM PUBLICAR: monta as telas do carrossel da agenda desta semana com a regra nova
# (tela 1 = arte do site lida do RSS; telas 2+ = originais) e grava em araraquara/previas/.
import os, sys, json, urllib.request
sys.path.insert(0, "araraquara")
os.environ.setdefault("ANTHROPIC_API_KEY", os.environ.get("ANTHROPIC_API_KEY", ""))
import redes_an as R

PASTA = "araraquara/materias/agenda-2026-12-28-semana"
m = json.load(open(os.path.join(PASTA, "materia.json"), encoding="utf-8"))
import re as _re
m.setdefault("texto", _re.sub(r"<[^>]+>", " ", m.get("corpo_html") or ""))
m.setdefault("resumo", m.get("linha_fina") or "")
m.setdefault("credito", m.get("credito_imagem") or "")
arte = R.arte_do_site(m["titulo"])
print("ARTE DO SITE:", arte)
if arte:
    os.makedirs("araraquara/previas", exist_ok=True)
    dados = urllib.request.urlopen(urllib.request.Request(arte, headers=R.UA), timeout=60).read()
    open("araraquara/previas/arte-agenda-site.jpg", "wb").write(dados)
    print("ARTE GRAVADA", len(dados))
import re
originais = [u for u in dict.fromkeys([m.get("imagem") or ""] + re.findall(r'<img[^>]+src="([^"]+)"', m.get("corpo_html") or "")) if u.startswith("http")]
print("ORIGINAIS NO REGISTRO:", len(originais))
telas = R.telas_instagram(m, None, "teste") if False else None
m2 = {**m, "fotos": originais}
telas = R.telas_carrossel(m2, arte or originais[0])
print("TELAS:", json.dumps(telas or [], ensure_ascii=False))
