"""Firebase do app (Android): monta o link de autorização e manda para o e-mail da conta, sem mostrar nada
no registro público do GitHub. Mesmo caminho já validado no AdMob e no Drive. Escopos: Firebase e Google Cloud
(para ligar o Firebase no projeto robo-africas, criar o app Android e a chave dos avisos)."""
import os, smtplib, ssl, urllib.parse
from email.message import EmailMessage
q = urllib.parse.urlencode({
    "client_id": os.environ["YT_CLIENT_ID"].strip(), "redirect_uri": "https://developers.google.com/oauthplayground",
    "response_type": "code", "access_type": "offline", "prompt": "consent",
    "scope": "https://www.googleapis.com/auth/firebase https://www.googleapis.com/auth/cloud-platform"})
link = "https://accounts.google.com/o/oauth2/v2/auth?" + q
conta = os.environ["GMAIL_CONTA"]
msg = EmailMessage()
msg["From"], msg["To"], msg["Subject"] = conta, conta, "Firebase do app: link para autorizar o robô"
msg.set_content("Abra o link e escolha a conta do Google que é dona do projeto robo-africas. Se aparecer o aviso de "
                "app não verificado, clique em Avançado e depois em Acessar. Marque as caixas e clique em Permitir. "
                "No fim, copie o endereço da página (começa com developers.google.com/oauthplayground) e cole na "
                "conversa com o Claude.\n\n" + link)
s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
s.login(conta, os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
s.send_message(msg); s.quit()
print("Link enviado por e-mail.")
