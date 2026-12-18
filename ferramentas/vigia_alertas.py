"""Vigia dos alertas das contas (Washington, 18/12/2026). Sem usar o Claude: custo zero.

De hora em hora lê a caixa do Gmail (GMAIL_CONTA) e procura avisos de LIMITE, COTA, COBRANÇA, SUSPENSÃO ou CHAVE
VENCENDO enviados pelos serviços que os robôs usam (Cloudflare, GitHub, Google, Expo, Anthropic, Meta, TikTok...).
Exemplo que motivou: "As operações do KV estão se aproximando do limite diário" (Cloudflare, 18/12/2026).

Para cada aviso novo:
  - grava em estado/alertas-contas.json (o Claude lê esse arquivo no começo de toda conversa e propõe ou faz o ajuste);
  - põe no painel (estado/painel/fila/alerta-*.json);
  - VERMELHO (estourou, suspenso, pagamento recusado, chave vencida, 80% ou mais): alerta no celular na hora;
  - AMARELO (aproximando, 50%): entra na agenda do Washington no dia útil seguinte (9h, 9h10...).
Não responde, não apaga e não marca nada no Gmail.
"""
import email
import hashlib
import imaplib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header
from email.utils import parseaddr, parsedate_to_datetime

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import alerta_celular as AL  # noqa: E402

SP = timezone(timedelta(hours=-3))
ARQ = os.path.join(PASTA, "estado", "alertas-contas.json")
PASTA_FILA = os.path.join(PASTA, "estado", "painel", "fila")
DIAS = 3

# serviços que os robôs usam (domínio do remetente) e o nome que aparece no painel
SERVICOS = {
    "cloudflare.com": "Cloudflare", "github.com": "GitHub", "google.com": "Google", "googlecloud.com": "Google Cloud",
    "youtube.com": "YouTube", "expo.dev": "Expo", "expo.io": "Expo", "anthropic.com": "Anthropic (Claude)",
    "facebookmail.com": "Meta", "meta.com": "Meta", "tiktok.com": "TikTok", "linkedin.com": "LinkedIn",
    "onesignal.com": "OneSignal", "cron-job.org": "cron-job.org", "firebase.google.com": "Firebase",
}
# assunto precisa falar de limite/cota/conta em risco (filtro apertado em 18/12 para não pegar barulho)
ASSUNTO = re.compile(
    r"limit|limite|quota|cota|usage|uso d|approaching|aproximando|exceed|excedid|ultrapass|suspen|desativad|"
    r"disabled|bloquead|blocked|payment (failed|declined)|pagamento (recusado|falhou|pendente)|past due|"
    r"expir(ing|ed|ou|a em|ará em)|vence em|vencid|token|armazenamento cheio|storage (full|limit)|spending", re.I)
VERMELHO = re.compile(
    r"exceed|excedid|ultrapass|suspen|desativad|disabled|bloquead|blocked|payment (failed|declined)|"
    r"pagamento (recusado|falhou)|past due|expired|expirou|vencid", re.I)
# notificações que não são de conta: reações, posts, nossos próprios avisos de issue, impostos, novidades
IGNORAR = re.compile(r"newsletter|webinar|novidades|what's new|product update|event invite|promo|story|stories|"
                     r"postou|publicou|curtiu|comentou|marcou|mencionou|seguir|IVA|imposto|tax|^re: \[", re.I)
REMETENTE_IGNORAR = re.compile(r"^notifications@github\.com$", re.I)  # comentários de issue do nosso repositório


def nivel_de(assunto):
    pct = [int(x) for x in re.findall(r"(\d{1,3}) ?%", assunto)]
    if pct:
        return "vermelho" if max(pct) >= 80 else "amarelo"
    return "vermelho" if VERMELHO.search(assunto) else "amarelo"


def txt(v):
    try:
        return str(make_header(decode_header(v or "")))
    except Exception:
        return v or ""


def corpo(msg):
    for p in msg.walk():
        if p.get_content_type() == "text/plain":
            try:
                return p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
            except Exception:
                pass
    for p in msg.walk():
        if p.get_content_type() == "text/html":
            try:
                h = p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
                return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))
            except Exception:
                pass
    return ""


def servico_de(remetente):
    dom = parseaddr(remetente)[1].lower().split("@")[-1]
    for d, nome in SERVICOS.items():
        if dom == d or dom.endswith("." + d):
            return nome
    return None


def main():
    conta = os.environ.get("GMAIL_CONTA", "")
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not (conta and senha):
        print("Falta GMAIL_CONTA ou GMAIL_SENHA_APP.")
        return
    try:
        vistos = json.load(open(ARQ, encoding="utf-8"))
    except Exception:
        vistos = {}

    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(conta, senha)
    pasta = '"[Gmail]/All Mail"'
    for l in imap.list()[1] or []:  # a conta é em português: acha a pasta "Todos os e-mails" pela marca \All
        t = l.decode(errors="ignore")
        if "\\All" in t:
            nome = t.rsplit(' "/" ', 1)[-1].strip()
            pasta = nome if nome.startswith('"') else f'"{nome}"'
    imap.select(pasta, readonly=True)
    doms = " OR ".join(SERVICOS)
    _, ids = imap.search(None, "X-GM-RAW", f'"newer_than:{DIAS}d from:({doms}) -in:sent -in:drafts -in:trash"')
    nums = (ids[0] or b"").split()[-200:]
    novos = []
    for num in nums:
        _, r = imap.fetch(num, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE MESSAGE-ID)])")
        cab = email.message_from_bytes(r[0][1])
        rem, assunto = txt(cab["From"]), txt(cab["Subject"])
        serv = servico_de(rem)
        if not serv or REMETENTE_IGNORAR.search(parseaddr(rem)[1]) or not ASSUNTO.search(assunto) or IGNORAR.search(assunto):
            continue
        chave = hashlib.sha1((cab.get("Message-ID") or assunto + (cab["Date"] or "")).encode()).hexdigest()[:12]
        if chave in vistos:
            continue
        _, r2 = imap.fetch(num, "(BODY.PEEK[])")
        msg = email.message_from_bytes(r2[0][1])
        texto = re.sub(r"\n{3,}", "\n\n", corpo(msg)).strip()[:1500]
        try:
            quando = parsedate_to_datetime(cab["Date"]).astimezone(SP)
        except Exception:
            quando = datetime.now(SP)
        nivel = nivel_de(assunto)
        novos.append({"chave": chave, "servico": serv, "assunto": assunto, "remetente": parseaddr(rem)[1],
                      "quando": quando.isoformat(timespec="minutes"), "nivel": nivel, "trecho": texto[:700],
                      "situacao": "novo"})
    imap.logout()

    for a in novos:
        vistos[a["chave"]] = a
        titulo = f"{a['servico']}: {a['assunto']}"[:120]
        explica = (f"Aviso de {a['servico']} ({a['quando'][:16].replace('T', ' ')}).\n\n{a['trecho']}\n\n"
                   "O que fazer: abrir uma conversa com o Claude e dizer \"tem alerta de conta no vigia\". "
                   "Ele lê o estado/alertas-contas.json, descobre a causa e faz ou propõe o ajuste.")
        os.makedirs(PASTA_FILA, exist_ok=True)
        json.dump({"id": "alerta-" + a["chave"], "tipo": "Alerta de conta" + (" (URGENTE)" if a["nivel"] == "vermelho" else ""),
                   "fase": "info", "aba": "hoje", "quando": a["quando"], "titulo": titulo, "texto": explica},
                  open(os.path.join(PASTA_FILA, f"alerta-{a['chave']}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        try:
            if a["nivel"] == "vermelho":
                AL.alerta("conta-" + a["chave"], "Alerta de conta: " + titulo, explica)
            else:
                AL.agendar("conta-" + a["chave"], "Levar ao Claude: " + titulo, explica)
        except Exception as e:
            print("  aviso não enviado:", e)
        print(f"[{a['nivel']}] {titulo}")

    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    json.dump(dict(sorted(vistos.items(), key=lambda kv: kv[1].get("quando", ""))[-300:]),
              open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Avisos novos: {len(novos)}")


if __name__ == "__main__":
    main()
