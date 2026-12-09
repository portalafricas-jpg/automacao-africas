"""Apaga os rascunhos antigos do Gmail da conta (Secret GMAIL_CONTA) (pedido do Washington em 09/12/2026).
Apaga só rascunhos com data ANTES do dia indicado (padrão 02/12/2026). Não mexe nos AFRICAS-PUBLICAR.
Uso: python ferramentas/limpar_rascunhos.py [verificar|apagar] [DD-Mon-AAAA]"""
import email, imaplib, os, sys
from email.header import decode_header, make_header

modo = sys.argv[1] if len(sys.argv) > 1 else "verificar"
antes = sys.argv[2] if len(sys.argv) > 2 else "02-Dec-2026"
senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
if not senha:
    sys.exit("Falta GMAIL_SENHA_APP no cofre.")
imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
imap.login(os.environ["GMAIL_CONTA"], senha)
pasta = '"[Gmail]/Drafts"'
for linha in imap.list()[1]:
    t = linha.decode(errors="ignore")
    if "\\Drafts" in t:
        pasta = t.split(' "/" ')[-1]
imap.select(pasta)
_, ids = imap.search(None, f"BEFORE {antes}")
ids = ids[0].split()
apagar = []
for i in ids:
    _, dados = imap.fetch(i, "(BODY.PEEK[HEADER.FIELDS (SUBJECT DATE)])")
    cab = email.message_from_bytes(dados[0][1])
    assunto = str(make_header(decode_header(cab.get("Subject", "") or "")))
    if assunto.startswith("AFRICAS-PUBLICAR"):
        continue
    apagar.append(i)
    print(cab.get("Date", "")[:16], "|", assunto[:90])
print(f"Total de rascunhos antes de {antes}: {len(apagar)}")
if modo == "apagar" and apagar:
    for i in apagar:
        imap.store(i, "+FLAGS", "\\Deleted")
    imap.expunge()
    print("Apagados:", len(apagar))
imap.logout()
