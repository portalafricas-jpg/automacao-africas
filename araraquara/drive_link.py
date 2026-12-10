"""Araraquara News: monta o link de autorização do Google Drive para o robô (só as pastas que ele mesmo criar)
e manda para o e-mail da conta, sem mostrar nada no registro público do GitHub."""
import os, smtplib, ssl, urllib.parse
from email.message import EmailMessage
q = urllib.parse.urlencode({
    "client_id": os.environ["YT_CLIENT_ID"].strip(), "redirect_uri": "http://localhost", "response_type": "code",
    "scope": "https://www.googleapis.com/auth/drive.file", "access_type": "offline", "prompt": "consent"})
link = "https://accounts.google.com/o/oauth2/v2/auth?" + q
conta = os.environ["GMAIL_CONTA"]
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = conta, conta, "Araraquara News: link para autorizar o robô no Google Drive"
msg.set_content("Abra o link logado no portalafricas@gmail.com e clique em Permitir. No fim, a página vai dar erro "
                "(é normal): copie o endereço inteiro da barra do navegador e cole na conversa com o Claude.\n\n" + link)
s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
s.login(conta, os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
s.send_message(msg); s.quit()
print("Link enviado por e-mail.")
