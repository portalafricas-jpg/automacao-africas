"""Garante que o robô dos números do painel (painel-numeros.yml) rode a cada 30 minutos (09/12/2026).

Motivo: o agendador do próprio GitHub rodou o painel-numeros.yml só 2 vezes em 24 horas (era para ser a cada
30 minutos), e o painel mostrava números velhos. O robô das redes roda a cada 15 minutos pelo cron-job.org,
então ele confere: se a última rodada do robô dos números começou há mais de 25 minutos e já terminou,
aciona uma nova. Só leitura nas redes; não muda nada do que o robô das redes publica.
Só usa a biblioteca padrão do Python. Qualquer erro aqui é ignorado (não atrapalha o robô das redes).
"""
import datetime as dt
import json
import os
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "portalafricas-jpg/automacao-africas")
TOKEN = os.environ.get("GH_TOKEN", "")
ROBO = "painel-numeros.yml"


def api(caminho, dados=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/{caminho}",
        data=json.dumps(dados).encode() if dados is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"},
        method="POST" if dados is not None else "GET")
    with urllib.request.urlopen(req, timeout=20) as r:
        corpo = r.read()
        return json.loads(corpo) if corpo else {}


def main():
    agora = dt.datetime.now(dt.timezone.utc)
    runs = api(f"actions/workflows/{ROBO}/runs?per_page=3").get("workflow_runs", [])
    for r in runs:
        criado = dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
        if r.get("status") != "completed" or agora - criado < dt.timedelta(minutes=25):
            print(f"Números do painel em dia (última rodada {r['created_at']}, {r.get('status')}).")
            return
    api(f"actions/workflows/{ROBO}/dispatches", {"ref": "main"})
    print("Robô dos números do painel acionado (o agendador do GitHub não tinha rodado).")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Garantir painel: ignorado (" + type(e).__name__ + ")")
