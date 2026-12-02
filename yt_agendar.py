# Agenda no YouTube os vídeos aprovados (fábrica: criar → aprovar → agendar → registrar).
# Lê agendamentos/ARQUIVO.json, pega cada vídeo na pasta de aprovados do galho midia (baixado em ./m),
# envia com publicação agendada (sobe privado e vira público sozinho no horário, sem ninguém entrar no Studio)
# e grava youtube.txt na pasta do aprovado, pelo guardar_midia.sh. Com youtube.txt, a gaveta apaga a pasta
# 15 dias depois; sem ele, guarda para sempre.
# Uso: python yt_agendar.py agendamentos/2026-12-06-joao-candido.json
import json
import os
import subprocess
import sys

import youtube

pedido = json.load(open(sys.argv[1], encoding="utf-8"))
pasta = pedido["pasta"]                     # ex.: aprovados/calendario-afro/2026-12-06-joao-candido
linhas = []
for v in pedido["videos"]:
    caminho = os.path.join("m", pasta, v["arquivo"])
    if not os.path.exists(caminho):
        raise SystemExit(f"Vídeo não encontrado no galho midia: {pasta}/{v['arquivo']}")
    vid, estado = youtube.enviar_video(caminho, v["titulo"], v["descricao"], v.get("tags", ()),
                                       publicar_em=v["publicar_em"])
    st = youtube.requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "status", "id": vid},
                              headers={"Authorization": f"Bearer {youtube.token()}"}, timeout=30).json()
    status = (st.get("items") or [{}])[0].get("status", {})
    print(f"{v['arquivo']}: {vid} ({estado}) | privacidade={status.get('privacyStatus')} | "
          f"vira público em={status.get('publishAt')}")
    if not status.get("publishAt"):
        print("ATENÇÃO: o YouTube não confirmou o agendamento deste vídeo.")
    linhas.append(f"{v['arquivo']}\t{vid}\t{v['publicar_em']}\thttps://youtu.be/{vid}")

os.makedirs(pasta, exist_ok=True)
with open(os.path.join(pasta, "youtube.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(linhas) + "\n")
subprocess.run(["bash", "guardar_midia.sh", f"YouTube agendado: {pasta}", os.path.join(pasta, "youtube.txt")],
               check=True)
