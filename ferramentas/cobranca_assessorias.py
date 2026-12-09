"""Regra da espera pelo material da assessoria (Washington, 09/12/2026).

Cada cobrança aprovada fica em emails/cobrar/*.json com:
  para, assunto, html, texto, assinatura, responder_a (Message-ID do texto 1),
  token (página da assessoria), materia (título), enviar_em e liberar_em (ISO, UTC).
A cada rodada do robô (:02, :17, :32, :47):
  1. Antes de qualquer passo, confere se a assessoria já respondeu: resposta pela página (KV do
     Cloudflare, mesmo token, inclusive "Não temos interesse") ou e-mail dela / resposta ao texto 1.
     Respondeu: a cobrança é cancelada e a matéria continua segurada nas redes até o material
     ser montado (vai para estado/espera-material.json com "respondeu").
  2. Chegou enviar_em sem resposta: a cobrança (texto 3) vai para emails/fila-envio/ e sai pelo
     redacao@, na mesma conversa do texto 1.
  3. Chegou liberar_em sem resposta: tira a matéria de estado/redes-segurar.json (carrossel e story
     saem com o que temos, sem collab) e marca o vídeo como liberado em estado/espera-material.json.
Se o Cloudflare ou a caixa não abrirem, não faz nada e tenta na próxima rodada.
"""
import email, glob, imaplib, json, os, shutil, subprocess, sys, unicodedata
from datetime import datetime, timezone
from email.utils import parseaddr

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
COBRAR = os.path.join(PASTA, "emails", "cobrar")
FILA = os.path.join(PASTA, "emails", "fila-envio")
FEITAS = os.path.join(PASTA, "emails", "cobrancas-encerradas")
SEGURAR = os.path.join(PASTA, "estado", "redes-segurar.json")
ESPERA = os.path.join(PASTA, "estado", "espera-material.json")


def ler(arq, padrao):
    try:
        return json.load(open(arq, encoding="utf-8"))
    except Exception:
        return padrao


def gravar(arq, dados):
    json.dump(dados, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return " ".join(t.split())


def quando(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def tokens_que_responderam():
    import cloudflare_publicar
    return {r.get("token") for r in cloudflare_publicar.ler_respostas() if r.get("token")}


def emails_que_responderam(cobrancas):
    """Endereços que escreveram para o redacao@ (ou responderam ao texto 1) desde o texto 1."""
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        raise RuntimeError("Falta GMAIL_SENHA_APP")
    alvos = {c["para"].lower() for c in cobrancas}
    ids = {c.get("responder_a", "") for c in cobrancas if c.get("responder_a")}
    achados = set()
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login("portalafricas@gmail.com", senha)
    try:
        imap.select("INBOX", readonly=True)
        desde = min(quando(c["texto1_em"]) for c in cobrancas).strftime("%d-%b-%Y")
        _, dados = imap.search(None, f'(SINCE "{desde}")')
        nums = dados[0].split()
        if nums:
            _, resp = imap.fetch(b",".join(nums), "(BODY.PEEK[HEADER.FIELDS (FROM IN-REPLY-TO REFERENCES)])")
            for item in resp:
                if isinstance(item, tuple):
                    m = email.message_from_bytes(item[1])
                    de = parseaddr(m.get("From", ""))[1].lower()
                    refs = (m.get("In-Reply-To") or "") + " " + (m.get("References") or "")
                    if de in alvos:
                        achados.add(de)
                    for c in cobrancas:
                        if c.get("responder_a") and c["responder_a"] in refs:
                            achados.add(c["para"].lower())
    finally:
        imap.logout()
    return achados


def marcar_espera(c, situacao):
    espera = ler(ESPERA, {})
    espera[c["materia"]] = {"situacao": situacao, "assessoria": c.get("assessoria", ""), "para": c["para"],
                            "token": c.get("token", ""), "em": datetime.now(timezone.utc).isoformat(timespec="minutes")}
    gravar(ESPERA, espera)


def liberar_redes(titulo):
    lista = ler(SEGURAR, [])
    nova = [t for t in lista if norm(t) != norm(titulo)]
    if len(nova) != len(lista):
        gravar(SEGURAR, nova)
        print("Liberada para as redes com o material que temos:", titulo[:80])


def encerrar(arq, c, motivo):
    os.makedirs(FEITAS, exist_ok=True)
    c["encerrada"] = motivo
    gravar(os.path.join(FEITAS, os.path.basename(arq)), c)
    os.remove(arq)


def main():
    arquivos = sorted(glob.glob(os.path.join(COBRAR, "*.json")))
    if not arquivos:
        print("Nenhuma cobrança de assessoria pendente.")
        return
    cobrancas = [(a, ler(a, None)) for a in arquivos]
    cobrancas = [(a, c) for a, c in cobrancas if c]
    agora = datetime.now(timezone.utc)
    # só consulta Cloudflare e caixa quando há algo vencendo (não gasta à toa)
    vencendo = [(a, c) for a, c in cobrancas if agora >= quando(c["enviar_em"]) or agora >= quando(c["liberar_em"])]
    if not vencendo:
        print("Cobranças aguardando o horário:", ", ".join(os.path.basename(a) for a, _ in cobrancas))
        return
    try:
        tokens = tokens_que_responderam()
        enderecos = emails_que_responderam([c for _, c in vencendo])
    except Exception as erro:
        print("Não consegui conferir as respostas agora; tento na próxima rodada:", erro)
        return
    enviar = False
    for arq, c in vencendo:
        respondeu = c.get("token") in tokens or c["para"].lower() in enderecos
        if respondeu:
            marcar_espera(c, "respondeu: montar carrossel e vídeo com o material dela (segue segurada nas redes)")
            encerrar(arq, c, "assessoria respondeu")
            print("Assessoria respondeu, cobrança cancelada:", c["para"])
            continue
        if not c.get("cobranca_enviada") and agora >= quando(c["enviar_em"]):
            os.makedirs(FILA, exist_ok=True)
            envio = {k: c[k] for k in ("para", "assunto", "html", "texto", "assinatura", "responder_a")}
            gravar(os.path.join(FILA, "cobranca-" + os.path.basename(arq)), envio)
            c["cobranca_enviada"] = agora.isoformat(timespec="minutes")
            gravar(arq, c)
            enviar = True
            print("Cobrança na fila de envio:", c["para"])
        if c.get("cobranca_enviada") and agora >= quando(c["liberar_em"]):
            liberar_redes(c["materia"])
            marcar_espera(c, "sem resposta: carrossel liberado sem collab; vídeo liberado com o que temos (prévia no painel)")
            encerrar(arq, c, "prazo vencido sem resposta")
    if enviar:
        r = subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])
        if r.returncode:
            print("Envio falhou; a cobrança fica na fila para a próxima tentativa.")


if __name__ == "__main__":
    main()
