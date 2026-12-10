"""Araraquara News: importa pelo Gmail um guia do Sesc que chegou antes da triagem automática (uso pelo botão)."""
import email, imaplib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import triagem_an as TA
import triagem as T
arquivo = sys.argv[1] if len(sys.argv) > 1 else "Guia__DEZEMBRO"
m = imaplib.IMAP4_SSL("imap.gmail.com")
m.login(os.environ["GMAIL_CONTA"], os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
m.select(T.pasta_por_marcador(m, "\\All", '"[Gmail]/All Mail"'), readonly=True)
_, ids = m.search(None, "X-GM-RAW", f'"has:attachment filename:{arquivo}"')
ids = ids[0].split()
print("e-mails achados:", len(ids))
if ids:
    _, d = m.fetch(ids[-1], "(BODY.PEEK[])")
    msg = email.message_from_bytes(d[0][1])
    de = email.utils.parseaddr(msg.get("From", ""))[1].lower()
    print(TA.guia_do_sesc(msg, de + " sesc", msg.get("Subject", "")) or "o PDF do guia não foi achado no e-mail")
