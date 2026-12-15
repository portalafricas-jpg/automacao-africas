"""Teste só de leitura (15/12/2026): confere a leitura do Instagram das fontes novas do Araraquara News.
Não publica nada."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
for f in json.load(open(os.path.join(robo_an.AQUI, "fontes.json"), encoding="utf-8")):
    if f.get("tipo") != "instagram":
        continue
    itens = robo_an.ler_instagram(f)
    print(f"\n[{f['nome']}] {len(itens)} posts lidos")
    for i in itens[:3]:
        print("  ", i["data"], "|", i["titulo"][:110], "|", len(i["ig"]["fotos"]), "foto(s)", "| vídeo" if i["ig"]["video"] else "")
