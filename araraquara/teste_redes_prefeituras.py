"""Teste só de leitura: o que o robô do Araraquara News pega do Instagram das fontes. Não publica nada."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
for f in json.load(open(os.path.join(robo_an.AQUI, "fontes.json"), encoding="utf-8")):
    if f.get("tipo") == "instagram":
        itens = robo_an.ler_instagram(f)
        print(f"\n[{f['nome']}] {len(itens)} posts de foto (vídeos pulados)")
        for i in itens[:3]:
            print("  ", i["data"], i["link"], "|", i["titulo"][:90], "|", len(i["ig"]["fotos"]), "foto(s)")
