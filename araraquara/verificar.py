"""Araraquara News: confere se o robô ainda lê todas as pastas do banco de fotos do Drive."""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo, robo_an
from datetime import datetime, timezone
banco = json.load(open("araraquara/banco-fotos.json"))
saida = {}
for tema, pastas in banco.items():
    if tema.startswith("_"):
        continue
    for p in pastas:
        try:
            pag = robo.baixar(f"https://drive.google.com/embeddedfolderview?id={p}#grid")
            ids = re.findall(r'id="entry-([A-Za-z0-9_-]{20,})"', pag)
            saida[tema] = {"fotos": len(ids), "primeira_abre": robo_an.imagem_abre(f"https://lh3.googleusercontent.com/d/{ids[0]}") if ids else None}
        except Exception as e:
            saida[tema] = {"erro": str(e)[:80]}
print(json.dumps(saida, ensure_ascii=False))
