"""Texto 1 das assessorias: sai sozinho quando a matéria aparece no site (regra do Washington, 09/12/2026).

Cada e-mail aprovado que depende da matéria fica em emails/aguardando-site/*.json com o campo
"aguardar_link" (o endereço da matéria em africas.com.br). A cada rodada do robô (:02, :17, :32, :47),
este script lê o RSS geral do site (o mesmo que o robô das redes usa). Se a matéria já está lá,
o e-mail passa para emails/fila-envio/ e é enviado na mesma rodada pelo redacao@.
Ninguém precisa abrir o site nem estar perto do computador.
Se o RSS do site não abrir, não faz nada e tenta na próxima rodada.
"""
import glob, json, os, shutil, subprocess, sys, urllib.request

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RSS_SITE = "https://www.africas.com.br/noticias.xml"
ESPERA = os.path.join(PASTA, "emails", "aguardando-site")
FILA = os.path.join(PASTA, "emails", "fila-envio")


def ler_rss():
    req = urllib.request.Request(RSS_SITE, headers={"User-Agent": "Mozilla/5.0 (robo-africas)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def main():
    esperando = sorted(glob.glob(os.path.join(ESPERA, "*.json")))
    if not esperando:
        print("Nenhum e-mail esperando matéria.")
        return
    try:
        rss = ler_rss()
    except Exception as erro:
        print("RSS do site não abriu agora; tento na próxima rodada:", erro)
        return
    liberados = 0
    for arq in esperando:
        e = json.load(open(arq, encoding="utf-8"))
        link = (e.get("aguardar_link") or "").strip()
        slug = link.rstrip("/").rsplit("/", 1)[-1]
        if slug and slug in rss:
            os.makedirs(FILA, exist_ok=True)
            shutil.move(arq, os.path.join(FILA, os.path.basename(arq)))
            print("Matéria no ar, e-mail liberado:", os.path.basename(arq))
            liberados += 1
        else:
            print("Ainda não está no site:", slug)
    if liberados:
        r = subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])
        if r.returncode:
            print("Envio falhou; os e-mails ficam na fila para a próxima tentativa.")


if __name__ == "__main__":
    main()
