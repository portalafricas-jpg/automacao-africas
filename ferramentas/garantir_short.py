"""Garante que o Short de matéria única (short-materia.yml) seja acionado na hora certa.

Motivo (correção de 30/11/2026): o agendador do próprio GitHub atrasou horas a rodada das 19h45 de 29/11
(rodou às 0h43), e o Short das 21h não saiu. O robô das redes roda a cada 15 minutos pelo cron-job.org,
então ele confere: se falta entre 35 e 75 minutos para 9h, 15h ou 21h (São Paulo), a chave short_materia
está ligada, o Short desse horário ainda não saiu e nenhum robô do Short rodou nos últimos 80 minutos,
ele aciona o short-materia.yml. Não muda o que nem quando publica: o próprio short_materia.py continua
decidindo e esperando o horário, e não repete horário já feito.
Só usa a biblioteca padrão do Python. Qualquer erro aqui é ignorado (não atrapalha o robô das redes).
"""
import datetime as dt
import json
import os
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "portalafricas-jpg/automacao-africas")
TOKEN = os.environ.get("GH_TOKEN", "")
HORARIOS = [9 * 60, 15 * 60, 21 * 60]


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
    try:
        if not json.load(open("video-config.json")).get("short_materia"):
            return
    except Exception:
        return
    agora_utc = dt.datetime.now(dt.timezone.utc)
    agora = agora_utc - dt.timedelta(hours=3)          # São Paulo (sem horário de verão)
    minuto = agora.hour * 60 + agora.minute
    alvo = next((h for h in HORARIOS if 35 <= h - minuto <= 75), None)
    if alvo is None:
        return
    try:
        feitos = json.load(open("estado/shorts-materia.json")).get("horarios_feitos", [])
    except Exception:
        feitos = []
    if any(f.startswith(agora.strftime("%Y-%m-%d")) and f.endswith(f" {alvo}") for f in feitos):
        print(f"Short das {alvo // 60}h já saiu.")
        return
    runs = api("actions/workflows/short-materia.yml/runs?per_page=5").get("workflow_runs", [])
    for r in runs:
        criado = dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
        if r.get("status") != "completed" or agora_utc - criado < dt.timedelta(minutes=80):
            print(f"Robô do Short já acionado ({r['created_at']}, {r.get('status')}).")
            return
    api("actions/workflows/short-materia.yml/dispatches", {"ref": "main"})
    print(f"Robô do Short acionado para as {alvo // 60}h (o agendador do GitHub não tinha rodado).")


if __name__ == "__main__":
    try:
        main()
    except Exception as erro:
        print(f"Aviso: não consegui conferir o Short ({erro}).")
