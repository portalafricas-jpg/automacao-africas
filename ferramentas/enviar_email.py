"""Envia os e-mails aprovados que estão em emails/fila-envio/*.json, pelo redacao@africas.com.br (09/12/2026).
Cada arquivo: {"para": "...", "assunto": "...", "html": "...", "texto": "...", "assinatura": "Nome"}.
Só entra na fila e-mail com o "sim" do Washington. Depois de enviado, o arquivo vai para emails/enviados/."""
import glob, json, os, shutil, smtplib, ssl, sys
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
if not senha:
    sys.exit("Falta GMAIL_SENHA_APP no cofre.")
os.makedirs(os.path.join(PASTA, "emails", "enviados"), exist_ok=True)
arquivos = sorted(glob.glob(os.path.join(PASTA, "emails", "fila-envio", "*.json")))
if not arquivos:
    print("Nada na fila.")
    sys.exit(0)
def frase_de_fim_de_ano():
    """11/12/2026 (Washington): até 25/12 "Feliz Natal"; de 26/12 a 01/01 "Boas festas"; depois volta ao normal."""
    from datetime import datetime, timedelta, timezone
    hoje = datetime.now(timezone(timedelta(hours=-3))).date()
    if hoje.month == 12 and hoje.day <= 25:
        return "🎄 Feliz Natal! Obrigado pela parceria."
    if (hoje.month == 12 and hoje.day >= 26) or (hoje.month == 1 and hoje.day == 1):
        return "✨ Boas festas e obrigado pela parceria neste ano!"
    return ""


# 11/12/2026: endereço que já voltou como inexistente (ferramentas/devolvidos.py) não recebe mais nada
try:
    INVALIDOS = {(p.get("email") or "").lower() for p in json.load(open(os.path.join(PASTA, "assessorias", "cadastro.json"), encoding="utf-8")).get("pessoas", [])
                 if p.get("situacao") == "email_invalido"}
except Exception:
    INVALIDOS = set()
smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60)
smtp.login(os.environ["GMAIL_CONTA"], senha)  # Secret GMAIL_CONTA no GitHub
for arq in arquivos:
    e = json.load(open(arq, encoding="utf-8"))
    if (e.get("para") or "").lower() in INVALIDOS:
        os.makedirs(os.path.join(PASTA, "emails", "bloqueados"), exist_ok=True)
        shutil.move(arq, os.path.join(PASTA, "emails", "bloqueados", os.path.basename(arq)))
        print("Não enviado (endereço inválido):", e.get("para"))
        continue
    msg = EmailMessage()
    if e.get("de_endereco"):   # 11/12/2026: e-mails do Araraquara News saem pelo contato@araraquaranews.com.br
        msg["From"] = f"{e.get('de_nome', 'Araraquara News')} <{e['de_endereco']}>"
    else:
        msg["From"] = f"{e.get('assinatura', 'Equipe Áfricas Play')} | Áfricas Play <redacao@africas.com.br>"
    msg["To"] = e["para"]
    msg["Subject"] = e["assunto"]
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="africas.com.br")
    if e.get("responder_a"):  # mesma conversa do e-mail anterior (cobrança, 09/12/2026)
        msg["In-Reply-To"] = e["responder_a"]
        msg["References"] = e["responder_a"]
    texto, html = e["texto"], e["html"]
    festa = frase_de_fim_de_ano()
    if festa and festa not in texto:
        texto = texto.replace("\n\nUm abraço,", f"\n\n{festa}\n\nUm abraço,", 1) if "\n\nUm abraço," in texto else texto + f"\n\n{festa}"
        html = html.replace("<p>Um abraço,", f"<p><strong>{festa}</strong></p><p>Um abraço,", 1) if "<p>Um abraço," in html else html + f"<p><strong>{festa}</strong></p>"
    msg.set_content(texto)
    msg.add_alternative(html, subtype="html")
    # tira da fila ANTES de enviar: se algo quebrar depois, o e-mail não sai duas vezes
    destino = os.path.join(PASTA, "emails", "enviados", os.path.basename(arq))
    shutil.move(arq, destino)
    arq = destino
    smtp.send_message(msg)
    e["message_id"], e["enviado_em"] = msg["Message-ID"], msg["Date"]
    json.dump(e, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Enviado para", e["para"], "|", e["assunto"])
smtp.quit()
