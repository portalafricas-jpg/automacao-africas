"""E-mails aprovados com hora marcada (09/12/2026): emails/agendados/*.json com "enviar_em" (ISO, UTC).
Na hora, vão para emails/fila-envio/ e saem pelo redacao@ na mesma rodada do robô.
"cancelar_se_video": true (ex.: modelo 10, véspera do evento) cancela se a assessoria já mandou vídeo
pela página (mesmo "token") ou material por e-mail. Cancelados vão para emails/cancelados/."""
import glob, json, os, shutil, subprocess, sys
from datetime import datetime, timezone

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
AG = os.path.join(PASTA, "emails", "agendados")
FILA = os.path.join(PASTA, "emails", "fila-envio")
CANC = os.path.join(PASTA, "emails", "cancelados")


def quando(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def main():
    agora = datetime.now(timezone.utc)
    vencidos = []
    for arq in sorted(glob.glob(os.path.join(AG, "*.json"))):
        e = json.load(open(arq, encoding="utf-8"))
        if agora >= quando(e["enviar_em"]):
            vencidos.append((arq, e))
    if not vencidos:
        print("Nenhum e-mail agendado na hora.")
        return
    videos, por_email = set(), {}
    if any(e.get("cancelar_se_video") for _, e in vencidos):
        try:
            import cloudflare_publicar, cobranca_assessorias as cb
            videos = {r.get("token") for r in cloudflare_publicar.ler_respostas() if (r.get("videos") or 0)}
            por_email = cb.respostas_por_email([e for _, e in vencidos if e.get("cancelar_se_video")])
        except Exception as erro:
            print("Não consegui conferir as respostas; tento na próxima rodada:", erro)
            return
    enviar = False
    for arq, e in vencidos:
        if e.get("cancelar_se_video") and (e.get("token") in videos or por_email.get(e["para"])):
            os.makedirs(CANC, exist_ok=True)
            shutil.move(arq, os.path.join(CANC, os.path.basename(arq)))
            print("Cancelado (o material já chegou):", os.path.basename(arq))
            continue
        os.makedirs(FILA, exist_ok=True)
        envio = {k: e[k] for k in ("para", "assunto", "html", "texto", "assinatura", "responder_a") if k in e}
        json.dump(envio, open(os.path.join(FILA, os.path.basename(arq)), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.remove(arq)
        enviar = True
        print("Na fila de envio:", os.path.basename(arq))
    if enviar:
        r = subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])
        if r.returncode:
            print("Envio falhou; fica na fila para a próxima tentativa.")


if __name__ == "__main__":
    main()
