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
Casos aprovados em 09/12/2026 (assessorias/PROTOCOLO.md):
  - só conta como resposta quem MANDOU material (anexo ou link de arquivo no e-mail, fotos ou vídeos pela
    página) ou recusou ("Não temos interesse"); um "obrigada" sem material não para o relógio;
  - recusa: libera as redes na hora, sem collab;
  - outra pessoa da mesma assessoria vale (mesmo domínio de e-mail, menos Gmail, Hotmail e afins);
  - evento ("evento_em", AAAA-MM-DD): a espera vai no máximo até a véspera, às 12h de Brasília.
Se o Cloudflare ou a caixa não abrirem, não faz nada e tenta na próxima rodada.
"""
import email, email.utils, glob, imaplib, json, os, shutil, subprocess, sys, unicodedata
from datetime import datetime, timedelta, timezone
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


GENERICOS = {"gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "yahoo.com.br", "icloud.com",
             "uol.com.br", "bol.com.br", "live.com", "terra.com.br", "msn.com", "ig.com.br"}
LINKS_DE_ARQUIVO = ("drive.google.com", "docs.google.com", "wetransfer.com", "we.tl", "dropbox.com",
                    "youtube.com", "youtu.be", "instagram.com", "onedrive", "1drv.ms", "icloud.com/", "mega.nz",
                    "photos.app.goo.gl", "flickr.com", "vimeo.com")


def dominio(endereco):
    return endereco.lower().rsplit("@", 1)[-1]


def mesma_assessoria(de, para):
    if de == para.lower():
        return True
    d = dominio(para)
    return d not in GENERICOS and dominio(de) == d


def respostas_pela_pagina():
    """token -> "material" (mandou fotos ou vídeos) ou "recusou"."""
    import cloudflare_publicar
    achado = {}
    for r in cloudflare_publicar.ler_respostas():
        t = r.get("token")
        if not t:
            continue
        if r.get("tipo") in ("sem_interesse", "descadastrar"):
            achado[t] = "recusou"
        elif (r.get("fotos") or 0) or (r.get("videos") or 0):
            achado.setdefault(t, "material")
            alertar_material(t, r.get("fotos") or 0, r.get("videos") or 0, r)
    return achado


CORTE_ALERTA = "2026-12-28T17:00"


def alertar_material(token, fotos, videos, resposta):
    """Alerta no celular quando a assessoria manda material pela página (uma vez por envio)."""
    if str(resposta.get("quando", "")) < CORTE_ALERTA:  # envios anteriores a 28/12/2026 não geram alerta
        return
    try:
        sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
        import alerta_celular as AL
        materia = next((t for t, v in ler(ESPERA, {}).items() if v.get("token") == token), "") or "pauta sem título"
        partes = [f"{fotos} foto(s)"] + ([f"{videos} vídeo(s)"] if videos else ["sem vídeo ainda"])
        collab = ("collab: " + ", ".join(resposta.get("collabs") or [])) if resposta.get("collab") == "sim" else "sem collab"
        redes = ", ".join(resposta.get("redes") or []) or "nenhuma rede"
        AL.alerta(f"form-{token}-{resposta.get('quando', '')}",
                  f"Material da assessoria chegou: {materia[:60]}",
                  f"{resposta.get('email', '')} mandou pelo formulário: {', '.join(partes)}. {collab}. Redes: {redes}. Matéria: {materia}.")
    except Exception as erro:
        print("Alerta do material não enviado:", erro)


def tem_material(msg):
    for parte in msg.walk():
        if parte.get_filename() and not parte.get_content_type().startswith("text/"):
            if parte.get("Content-ID") and "attachment" not in (parte.get("Content-Disposition") or ""):
                continue  # logo da assinatura
            return True
    corpo = ""
    for parte in msg.walk():
        if parte.get_content_type() in ("text/plain", "text/html"):
            try:
                corpo += parte.get_payload(decode=True).decode(parte.get_content_charset() or "utf-8", "ignore")
            except Exception:
                pass
    corpo = corpo.split("escreveu:")[0].lower()  # ignora o nosso e-mail citado embaixo
    return any(l in corpo for l in LINKS_DE_ARQUIVO)


def respostas_por_email(cobrancas):
    """para -> True se alguém da assessoria mandou material por e-mail desde o texto 1."""
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        raise RuntimeError("Falta GMAIL_SENHA_APP")
    achados = {}
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(os.environ["GMAIL_CONTA"], senha)  # Secret GMAIL_CONTA no GitHub
    try:
        imap.select("INBOX", readonly=True)
        desde = min(quando(c["texto1_em"]) for c in cobrancas).strftime("%d-%b-%Y")
        _, dados = imap.search(None, f'(SINCE "{desde}")')
        nums = dados[0].split()
        if not nums:
            return achados
        _, resp = imap.fetch(b",".join(nums), "(BODY.PEEK[HEADER.FIELDS (FROM IN-REPLY-TO REFERENCES DATE)])")
        for item in resp:
            if not isinstance(item, tuple):
                continue
            num = item[0].split()[0]
            m = email.message_from_bytes(item[1])
            de = parseaddr(m.get("From", ""))[1].lower()
            refs = (m.get("In-Reply-To") or "") + " " + (m.get("References") or "")
            try:
                data = email.utils.parsedate_to_datetime(m.get("Date"))
                if data and data.tzinfo is None:   # 22/12/2026: e-mail com data sem fuso travava todas as cobranças
                    data = data.replace(tzinfo=timezone.utc)
            except Exception:
                data = None
            for c in cobrancas:
                if achados.get(c["para"]):
                    continue
                if data and data < quando(c["texto1_em"]):
                    continue
                if mesma_assessoria(de, c["para"]) or (c.get("responder_a") and c["responder_a"] in refs):
                    _, partes = imap.fetch(num, "(BODY.PEEK[])")
                    if tem_material(email.message_from_bytes(partes[0][1])):
                        achados[c["para"]] = True
    finally:
        imap.logout()
    return achados


def limite_evento(c):
    """Evento: no máximo até a véspera, às 12h de Brasília (15h UTC)."""
    if not c.get("evento_em"):
        return None
    dia = datetime.fromisoformat(c["evento_em"]).replace(hour=15, tzinfo=timezone.utc)
    return dia - timedelta(days=1)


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
    for _, c in cobrancas:
        lim = limite_evento(c)
        c["_liberar"] = min(quando(c["liberar_em"]), lim) if lim else quando(c["liberar_em"])
        c["_enviar"] = min(quando(c["enviar_em"]), lim - timedelta(hours=12)) if lim else quando(c["enviar_em"])
    # só consulta Cloudflare e caixa a cada rodada se há cobrança ativa (as respostas param o relógio)
    # 22/12/2026: economia do KV grátis (1.000 listagens/dia). Consulta só na 1ª rodada de cada hora
    # ou quando alguma cobrança vence agora (enviar ou liberar); nas outras rodadas não há o que decidir.
    vence = any((not c.get("cobranca_enviada") and agora >= c["_enviar"]) or agora >= c["_liberar"] for _, c in cobrancas)
    if not vence and agora.minute >= 15:
        print("Nada vence nesta rodada; respostas conferidas na próxima hora cheia.")
        return
    try:
        pagina = respostas_pela_pagina()
        por_email = respostas_por_email([c for _, c in cobrancas])
    except Exception as erro:
        print("Não consegui conferir as respostas agora; tento na próxima rodada:", erro)
        return
    enviar = False
    for arq, c in cobrancas:
        tirar = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
        situacao = pagina.get(c.get("token")) or ("material" if por_email.get(c["para"]) else None)
        if situacao == "recusou":
            liberar_redes(c["materia"])
            marcar_espera(c, "recusou: redes liberadas sem collab; vídeo com o que temos (prévia no painel)")
            encerrar(arq, tirar(c), "assessoria recusou")
            print("Assessoria recusou; redes liberadas:", c["para"])
            continue
        if situacao == "material":
            marcar_espera(c, "mandou material: montar carrossel e vídeo com ele (segue segurada nas redes)")
            encerrar(arq, tirar(c), "assessoria mandou material")
            print("Assessoria mandou material, cobrança encerrada:", c["para"])
            continue
        if not c.get("cobranca_enviada") and agora >= c["_enviar"] and agora < c["_liberar"]:
            os.makedirs(FILA, exist_ok=True)
            envio = {k: c[k] for k in ("para", "assunto", "html", "texto", "assinatura", "responder_a")}
            gravar(os.path.join(FILA, "cobranca-" + os.path.basename(arq)), envio)
            c["cobranca_enviada"] = agora.isoformat(timespec="minutes")
            gravar(arq, tirar(c))
            enviar = True
            print("Cobrança na fila de envio:", c["para"])
        elif agora >= c["_liberar"] + timedelta(days=2):
            # 22/12/2026: venceu há dias (as cobranças ficaram travadas por erro de data): não solta matéria velha nas redes
            encerrar(arq, tirar(c), "prazo vencido há mais de 2 dias: segue segurada nas redes (matéria velha)")
            print("Vencida há dias, encerrada sem soltar nas redes:", c["para"])
        elif agora >= c["_liberar"]:
            liberar_redes(c["materia"])
            marcar_espera(c, "sem material no prazo: carrossel liberado sem collab; vídeo com o que temos (prévia no painel)")
            encerrar(arq, tirar(c), "prazo vencido sem material")
        else:
            print("Aguardando:", os.path.basename(arq))
    if enviar:
        r = subprocess.run([sys.executable, os.path.join(PASTA, "ferramentas", "enviar_email.py")])
        if r.returncode:
            print("Envio falhou; a cobrança fica na fila para a próxima tentativa.")


if __name__ == "__main__":
    main()
