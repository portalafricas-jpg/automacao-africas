"""Apaga do galho "midia" o que tem mais de 10 dias (regra do Washington: 15 dias em 29/11/2026, reduzida para 10 em 02/12/2026) e refaz o galho do zero,
para que o que foi apagado deixe de ocupar espaço no GitHub.
Idade: pela data AAAA-MM-DD no caminho (ex.: dia da campanha); se não houver, pela data em que entrou.
Nunca apaga o banco de fotos de pessoas (banco-fotos/): fotos já conferidas (foto × nome) ficam guardadas para usar de novo.
Nunca apaga ensaio/piloto/voz/ (vozes do Calendário Afro).
Nunca apaga auditorias/ (vídeos de demonstração e provas das plataformas): só com o sim do Washington.
Testes (ensaio/ e video-ferramentas/) saem com 2 dias (regra do Washington, 02/12/2026), menos os pilotos (ensaio/piloto*), que ficam 10 dias.
aprovados/: a pasta do vídeo aprovado sai 10 dias depois de entrar, MAS só se já foi para o YouTube
(arquivo youtube.txt na pasta, com o id do vídeo, gravado por quem enviou). Sem youtube.txt, fica guardada."""
import os, re, subprocess, sys
from datetime import date, datetime, timedelta

DIAS = 10
PERMANENTE = ("banco-fotos/", "ensaio/piloto/voz/", "auditorias/")  # banco de fotos e vozes gravadas ficam
# auditorias/ (16/12/2026, regra do Washington): vídeos de demonstração e provas enviadas às plataformas
# (TikTok, Meta, LinkedIn...) NUNCA saem sozinhos; só depois de tudo resolvido e com o sim dele.
# Calendário Afro SUSPENSO (Washington, 15/12/2026): os 7 episódios já montados (15 a 21/12) não saem nunca,
# nem depois de subir para o YouTube, até Washington liberar. Só estes; o resto segue a regra normal.
GUARDAR = tuple(f"aprovados/calendario-afro/2026-12-{e}/" for e in (
    "15-andre-reboucas", "16-dia-da-reconciliacao", "17-maria-firmina-dos-reis", "18-decima-terceira-emenda",
    "19-antonieta-de-barros", "20-carlos-alberto-cao", "21-thomas-sankara"))
DIAS_TESTE = 2
TESTES = ("ensaio/", "video-ferramentas/")
PILOTOS = ("ensaio/piloto",)
# Eventos: tudo do evento sai no dia seguinte ao último dia, sem esperar os 10 dias (regra do Washington, 02/12/2026:
# "a feira acabou, não precisamos salvar nada"). Evento novo: acrescente aqui a pasta e o último dia.
EVENTOS_FIM = {
    # Expo África Brasil (3 e 4/12): "campanhas/expo" pega também expo-dia1, expo-dia2, expo-abertura,
    # expo-cajamar e expo-correcao. Apaga a partir de 6/12 (aprovado pelo Washington em 04/12/2026).
    "campanhas/expo": "2026-12-05",
    "campanhas/afro-cubo-day/": "2026-12-05",   # Afro Cubo Day (4/12): apaga a partir de 6/12
    "ensaio/expo-dia1-midia/": "2026-12-05",    # vídeos brutos do celular (originais no Drive)
    "campanhas/case/": "2026-11-27",   # CASE 2026 (26 e 27/11)
}
hoje = date.today()
limite = hoje - timedelta(days=DIAS)


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout


arquivos = [f for f in git("ls-files").splitlines() if f]
no_youtube = {os.path.dirname(f) for f in arquivos if f.startswith("aprovados/") and os.path.basename(f) == "youtube.txt"}
apagar = []
for f in arquivos:
    if f.startswith(PERMANENTE) or f.startswith(GUARDAR):
        continue
    fim_evento = next((datetime.strptime(d, "%Y-%m-%d").date() for pasta, d in EVENTOS_FIM.items() if f.startswith(pasta)), None)
    if fim_evento and hoje > fim_evento:
        apagar.append(f)
        continue
    if f.startswith("aprovados/"):
        pasta = next((d for d in no_youtube if f.startswith(d + "/")), None)
        if not pasta:
            continue  # aprovado que ainda não foi para o YouTube: não apaga
        ts = git("log", "-1", "--format=%ct", "--", pasta + "/youtube.txt").strip()
        enviado = datetime.fromtimestamp(int(ts)).date() if ts else hoje
        if enviado < hoje:          # foi para o YouTube antes de hoje: apaga
            apagar.append(f)
        continue
    datas = re.findall(r"(20\d\d-\d\d-\d\d)", f)
    if datas:
        dia = max(datetime.strptime(d, "%Y-%m-%d").date() for d in datas)
    else:
        ts = git("log", "-1", "--format=%ct", "--", f).strip()
        dia = datetime.fromtimestamp(int(ts)).date() if ts else hoje
    teste = f.startswith(TESTES) and not f.startswith(PILOTOS)
    if dia < (hoje - timedelta(days=DIAS_TESTE) if teste else limite):
        apagar.append(f)

print(f"{len(arquivos)} arquivos no galho midia; {len(apagar)} vencidos (testes: {DIAS_TESTE} dias; demais: {DIAS} dias).")
for f in apagar:
    print("  apagar:", f)
    os.remove(f)
if not apagar:
    sys.exit(0)
# Refaz o galho com um único registro (sem histórico): o que saiu deixa de ocupar espaço.
git("checkout", "-q", "--orphan", "midia-nova")
git("add", "-A")
git("commit", "-qm", f"Depósito de mídia: só os últimos {DIAS} dias ({hoje.isoformat()})", "--allow-empty")
open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("refazer=1\n")
