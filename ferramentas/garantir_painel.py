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


def garantir(robo, minutos, nome):
    agora = dt.datetime.now(dt.timezone.utc)
    runs = api(f"actions/workflows/{robo}/runs?per_page=3").get("workflow_runs", [])
    for r in runs:
        criado = dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))
        if r.get("status") != "completed" or agora - criado < dt.timedelta(minutes=minutos):
            print(f"{nome}: em dia (última rodada {r['created_at']}, {r.get('status')}).")
            return
    api(f"actions/workflows/{robo}/dispatches", {"ref": "main"})
    print(f"{nome}: acionado (o agendador do GitHub não tinha rodado).")


# (robô, de quantos em quantos minutos no mínimo, nome)
# 09/12/2026: também os botões do painel (Parte B) e a postagem rápida da página Enviar material,
# que o agendador do GitHub rodava só a cada 12 horas. Chamado pelo robô das redes (:07, :22, :37, :52)
# e pelo robô do portal (:02, :17, :32, :47): os botões rodam a cada 7 ou 8 minutos.
ROBOS = [(ROBO, 25, "Números do painel"),
         ("painel-acoes.yml", 5, "Botões do painel"),
         ("ao-vivo.yml", 10, "Postagem rápida"),
         ("campanha-convites.yml", 6, "Campanha de convites"),
         ("triagem.yml", 13, "Triagem automática do redacao@"),
         ("video-assessoria.yml", 13, "Vídeo automático da assessoria")]   # 09/12/2026: a cada 15 minutos   # 09/12/2026: 15 por hora, 2 por rodada

if __name__ == "__main__":
    for robo, minutos, nome in ROBOS:
        try:
            garantir(robo, minutos, nome)
        except Exception as e:
            print(f"Garantir {nome}: ignorado ({type(e).__name__})")
