"""Araraquara News: baixa pelo Gmail (IMAP) o PDF do guia mensal do Sesc e salva o texto para montar as matérias."""
import email, imaplib, os, subprocess, sys
assunto = sys.argv[1] if len(sys.argv) > 1 else "Guia__DEZEMBRO"
conta, senha = os.environ["GMAIL_CONTA"], os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip()
m = imaplib.IMAP4_SSL("imap.gmail.com"); m.login(conta, senha); m.select('"[Gmail]/All Mail"')
typ, ids = m.search(None, "X-GM-RAW", f'"has:attachment filename:{assunto}"')
ids = ids[0].split()
print("e-mails achados:", len(ids))
os.makedirs("araraquara/guias", exist_ok=True)
for i in ids[-1:]:
    typ, dados = m.fetch(i, "(RFC822)")
    msg = email.message_from_bytes(dados[0][1])
    for parte in msg.walk():
        nome = parte.get_filename()
        if nome and nome.lower().endswith(".pdf"):
            caminho = f"/tmp/{nome}"
            open(caminho, "wb").write(parte.get_payload(decode=True))
            base = os.path.splitext(nome)[0]
            subprocess.run(["pdftotext", "-layout", caminho, f"araraquara/guias/{base}.txt"], check=True)
            info = subprocess.run(["pdfinfo", caminho], capture_output=True, text=True).stdout
            print(nome, info.split("Pages:")[1].split()[0] if "Pages:" in info else "?", "páginas")
