"""Consulta (não publica): lê o alerta de vagas mais recente e vê para onde cada vaga aponta. Não mostra dados da caixa."""
import email, html, imaplib, os, re
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs
import requests
m = imaplib.IMAP4_SSL("imap.gmail.com"); m.login(os.environ["GMAIL_CONTA"], os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip()); m.select("INBOX", readonly=True)
desde = (datetime.now() - timedelta(days=2)).strftime("%d-%b-%Y")
_, d = m.search(None, f'(FROM "notify-noreply@google.com" SINCE {desde})'); ids = d[0].split(); print("@@@ alertas:", len(ids))
msg = email.message_from_bytes(m.fetch(ids[-1], "(BODY.PEEK[])")[1][0][1])
h = next(p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace") for p in msg.walk() if p.get_content_type() == "text/html")
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"
for a, b in re.findall(r'<a[^>]+href="?([^" >]+)"?[^>]*>(.*?)</a>', h, re.S):
    t = [html.unescape(x).strip() for x in re.split(r"<[^>]+>", b) if html.unescape(x).strip()]
    if not any(x.startswith("via ") for x in t): continue
    try:
        r = s.get(html.unescape(a), allow_redirects=False, timeout=25); l = r.headers.get("Location", "")
        u = urlparse(l); q = {k: v[0][:80] for k, v in parse_qs(u.query).items() if k in ("q", "ibp", "htidocid", "htichips", "hl", "gl", "url", "udm", "jbr", "docid", "vssid")}
        frag = [x.split("=")[0] for x in re.split("[&;]", u.fragment)][:8]
        print("@@@", t[:6], r.status_code, u.netloc + u.path, list(parse_qs(u.query)), q, frag, u.fragment[:160] if "htidocid" in u.fragment or "htivrt" in u.fragment else "")
    except Exception as e: print("@@@ ERRO", type(e).__name__)
