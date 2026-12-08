# Calendário Afro: fila de montagem do fim de semana (sem gastar crédito do Claude).
# Lista os episódios com roteiro aprovado por Washington ("aprovado": true no roteiro.json) e decupagem conferida
# ("conferida": true no decupagem.json) que ainda não têm o vídeo do formato pedido no galho midia.
# Uso: python ferramentas/calendario_fila.py vertical|deitado [pasta]  -> imprime a matriz JSON para o GitHub
import glob
import json
import os
import subprocess
import sys

formato = sys.argv[1]
so_esta = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
arquivo = {"vertical": "-vertical-reels.mp4", "deitado": "-deitado-youtube.mp4"}[formato]

try:
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "midia"], check=True)
    no_midia = set(subprocess.run(["git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", "aprovados/calendario-afro"],
                                  capture_output=True, text=True).stdout.split())
except Exception:
    no_midia = set()

fila = []
for rot in sorted(glob.glob("calendario/*/*/roteiro.json")):
    pasta = os.path.dirname(rot)
    if so_esta and pasta.rstrip("/") != so_esta.rstrip("/"):
        continue
    r = json.load(open(rot, encoding="utf-8"))
    dec = os.path.join(pasta, "decupagem.json")
    if r.get("aprovado") is not True or not os.path.exists(dec):
        continue
    if json.load(open(dec, encoding="utf-8")).get("conferida") is not True:
        continue
    nome = os.path.basename(pasta)
    mes = os.path.basename(os.path.dirname(pasta))
    ep_id = f"{mes}-{nome.split('-', 1)[0]}-{nome.split('-', 1)[1]}"
    alvo = f"aprovados/calendario-afro/{ep_id}/{nome.split('-', 1)[1]}{arquivo}"
    if alvo in no_midia and not so_esta:
        continue
    fila.append({"pasta": pasta, "id": ep_id})

print(json.dumps({"include": fila}, ensure_ascii=False))
