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
        criar_cobrancas()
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
    criar_cobrancas()


def criar_cobrancas():
    """09/12/2026: texto 1 enviado com o campo "cobranca" -> nasce a cobrança (texto 3) em emails/cobrar/,
    24 horas depois do envio, na mesma conversa (ferramentas/cobranca_assessorias.py cuida do relógio)."""
    import random
    from datetime import datetime, timedelta, timezone
    from email.utils import parsedate_to_datetime
    sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
    import textos_assessoria as TX
    for arq in sorted(glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json"))):
        e = json.load(open(arq, encoding="utf-8"))
        c = e.get("cobranca")
        if not c or e.get("cobranca_criada") or not e.get("message_id"):
            continue
        try:
            enviado = parsedate_to_datetime(e["enviado_em"])
            enviado = (enviado.replace(tzinfo=timezone.utc) if enviado.tzinfo is None else enviado).astimezone(timezone.utc)
        except Exception:
            enviado = datetime.now(timezone.utc)
        versao = random.randint(1, 3)
        assunto, texto, html = TX.texto3(c["saudacao"], c["materia"], c["pagina"], e["assunto"], e.get("assinatura", ""), versao)
        z = lambda d: d.strftime("%Y-%m-%dT%H:%M:00Z")
        cob = {"para": e["para"], "assunto": assunto, "html": html, "texto": texto, "assinatura": e.get("assinatura", ""),
               "responder_a": e["message_id"], "token": e.get("token", ""), "assessoria": c.get("assessoria", ""),
               "materia": c["materia"], "versao_texto3": versao, "texto1_em": z(enviado),
               "enviar_em": z(enviado + timedelta(hours=24)), "liberar_em": z(enviado + timedelta(hours=48))}
        if c.get("evento_em"):
            cob["evento_em"] = c["evento_em"]
        os.makedirs(os.path.join(PASTA, "emails", "cobrar"), exist_ok=True)
        nome = (enviado + timedelta(hours=24)).strftime("%Y-%m-%d-") + os.path.basename(arq)[11:]
        json.dump(cob, open(os.path.join(PASTA, "emails", "cobrar", nome), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        e["cobranca_criada"] = nome
        json.dump(e, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Cobrança (texto 3) marcada para 24 horas depois:", nome)


if __name__ == "__main__":
    main()
