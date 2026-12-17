"""AdMob: monta o link de autorização (só leitura de dados e relatórios) e manda para o e-mail da conta,
sem mostrar nada no registro público do GitHub. Mesmo caminho já validado na autorização do Google Drive."""
import os, smtplib, ssl, urllib.parse
from email.message import EmailMessage
q = urllib.parse.urlencode({
    "client_id": os.environ["YT_CLIENT_ID"].strip(), "redirect_uri": "https://developers.google.com/oauthplayground",
    "response_type": "code", "access_type": "offline", "prompt": "consent",
    "scope": "https://www.googleapis.com/auth/admob.readonly https://www.googleapis.com/auth/admob.report"})
link = "https://accounts.google.com/o/oauth2/v2/auth?" + q
conta = os.environ["GMAIL_CONTA"]
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = conta, conta, "AdMob: link para autorizar o robô (só leitura)"
msg.set_content("Abra o link e escolha a conta do Google que é dona do AdMob. Se aparecer o aviso de app não verificado, "
                "clique em Avançado e depois em Acessar. Clique em Permitir. No fim, copie o endereço da página "
                "(começa com developers.google.com/oauthplayground) e cole na conversa com o Claude.\n\n" + link)
s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
s.login(conta, os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
s.send_message(msg); s.quit()
print("Link enviado por e-mail.")
