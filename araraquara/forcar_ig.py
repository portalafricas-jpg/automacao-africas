"""Põe na fila do Araraquara News posts do Instagram aprovados pelo Washington que perderam a janela de 3 horas.
Uso: python araraquara/forcar_ig.py LINK=categoria [LINK=categoria ...]"""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
pedidos = dict(a.rsplit("=", 1) for a in sys.argv[1:])
fila = robo_an.robo.ler_json(robo_an.ARQ_FILA, [])
agora = datetime.now(timezone.utc).isoformat()
for f in json.load(open(robo_an.ARQ_FONTES, encoding="utf-8")):
    if f.get("tipo") != "instagram":
        continue
    for i in robo_an.ler_instagram(f):
        if i["link"] in pedidos and not any(m["link"] == i["link"] for m in fila):
            fila.append({"link": i["link"], "titulo_original": i["titulo"], "descricao": i["descricao"], "imagem_rss": i["imagem"],
                         "fonte_nome": f["nome"], "categoria": pedidos[i["link"]], "prioridade": "alta", "nota": 8,
                         "data_original": agora, "criado_em": agora, "semente": False, "ig": i["ig"]})
            print("Na fila:", pedidos[i["link"]], "|", i["titulo"])
robo_an.robo.salvar_json(robo_an.ARQ_FILA, fila)
