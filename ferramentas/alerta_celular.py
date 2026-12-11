"""Alerta no celular do Washington sem gastar crédito (10/12/2026).

O robô manda um CONVITE DE AGENDA (arquivo .ics) do redacao@ para o portalafricas@gmail.com. O Google Agenda põe o
evento na agenda sozinho e o celular avisa pelo lembrete padrão da agenda (normalmente 10 minutos antes). Por isso o
evento começa 11 minutos depois do envio: o aviso chega cerca de 1 minuto depois.
Usar só para o urgente (regra do Washington): pedido de WhatsApp ou contato pessoal, reunião, proposta, vídeo pronto.
Registro em estado/alertas.json (não repete o mesmo alerta).
"""
import json, os, smtplib, ssl, uuid
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = os.path.join(PASTA, "estado", "alertas.json")
DESTINO = "portalafricas@gmail.com"


def _ics(titulo, texto, inicio, minutos=15):
    fim = inicio + timedelta(minutes=minutos)
    f = lambda d: d.strftime("%Y%m%dT%H%M%SZ")
    esc = lambda t: t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    return "\r\n".join([
        "BEGIN:VCALENDAR", "PRODID:-//Africas Play//Alerta//PT", "VERSION:2.0", "METHOD:REQUEST", "BEGIN:VEVENT",
        f"UID:{uuid.uuid4()}@africas.com.br", f"DTSTAMP:{f(datetime.now(timezone.utc))}", f"DTSTART:{f(inicio)}", f"DTEND:{f(fim)}",
        f"SUMMARY:{esc('🔔 ' + titulo)}", f"DESCRIPTION:{esc(texto)}", "ORGANIZER;CN=Robo Africas:mailto:redacao@africas.com.br",
        f"ATTENDEE;CN=Washington;RSVP=FALSE;PARTSTAT=ACCEPTED:mailto:{DESTINO}",
        "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(titulo)}", "TRIGGER:-PT10M", "END:VALARM",
        "END:VEVENT", "END:VCALENDAR", ""])


ARQ_AGENDA = os.path.join(PASTA, "estado", "agenda-washington.json")
SP = timezone(timedelta(hours=-3))


def proximo_horario():
    """Dia útil seguinte (sábado e domingo vão para segunda), a partir das 9h, de 10 em 10 minutos (Washington, 10/12)."""
    ag = {}
    try:
        ag = json.load(open(ARQ_AGENDA, encoding="utf-8"))
    except Exception:
        pass
    dia = datetime.now(SP).date() + timedelta(days=1)
    while dia.weekday() >= 5:
        dia += timedelta(days=1)
    usados = sum(1 for v in ag.values() if v.get("dia") == dia.isoformat())
    inicio = datetime(dia.year, dia.month, dia.day, 9, 0, tzinfo=SP) + timedelta(minutes=10 * usados)
    return inicio, ag


def _convite(titulo, texto, inicio, minutos=10):
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        print("  Agenda/alerta não enviado: falta GMAIL_SENHA_APP.")
        return False
    msg = EmailMessage()
    msg["From"] = "Agenda Áfricas <redacao@africas.com.br>"
    msg["To"] = DESTINO
    msg["Subject"] = f"🗓 {titulo}"
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="africas.com.br")
    msg.set_content(texto)
    msg.add_attachment(_ics(titulo, texto, inicio.astimezone(timezone.utc), minutos).encode("utf-8"), maintype="text",
                       subtype="calendar", params={"method": "REQUEST"}, filename="agenda.ics")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60) as s:
        s.login(os.environ["GMAIL_CONTA"], senha)
        s.send_message(msg)
    return True


def agendar(chave, titulo, texto):
    """Põe na agenda do Washington o retorno que depende dele (dia útil seguinte, 9h, 9h10, 9h20...). Uma vez por chave."""
    inicio, ag = proximo_horario()
    if chave in ag:
        return False
    if _convite(titulo, texto, inicio):
        ag[chave] = {"dia": inicio.date().isoformat(), "hora": inicio.strftime("%H:%M"), "titulo": titulo}
        os.makedirs(os.path.dirname(ARQ_AGENDA), exist_ok=True)
        json.dump(dict(list(ag.items())[-500:]), open(ARQ_AGENDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  Na agenda do Washington: {inicio:%d/%m %H:%M} · {titulo}")
        return True
    return False


def alerta(chave, titulo, texto):
    """Manda o alerta uma vez por chave. Devolve True se mandou."""
    feitos = {}
    try:
        feitos = json.load(open(ARQ, encoding="utf-8"))
    except Exception:
        pass
    if chave in feitos:
        return False
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        print("  Alerta não enviado: falta GMAIL_SENHA_APP.")
        return False
    inicio = (datetime.now(timezone.utc) + timedelta(minutes=11)).replace(second=0, microsecond=0)
    msg = EmailMessage()
    msg["From"] = "Alerta Áfricas <redacao@africas.com.br>"
    msg["To"] = DESTINO
    msg["Subject"] = f"🔔 {titulo}"
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="africas.com.br")
    msg.set_content(texto)
    msg.add_attachment(_ics(titulo, texto, inicio).encode("utf-8"), maintype="text", subtype="calendar",
                       params={"method": "REQUEST"}, filename="alerta.ics")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60) as s:
        s.login(os.environ["GMAIL_CONTA"], senha)
        s.send_message(msg)
    feitos[chave] = {"em": datetime.now(timezone.utc).isoformat(timespec="seconds"), "titulo": titulo}
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    json.dump(dict(list(feitos.items())[-500:]), open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"  Alerta no celular: {titulo}")
    return True


if __name__ == "__main__":
    import sys
    alerta(f"teste-{datetime.now():%H%M}", sys.argv[1] if len(sys.argv) > 1 else "Teste de alerta do robô", "Se apareceu no celular, o alerta funciona.")
