"""Teste pedido pelo suporte dos sites das Prefeituras: abre cada página uma vez, com o nome do nosso robô. Só mostra o resultado."""
import re, requests
from datetime import datetime, timedelta, timezone
BOT = "AraraquaraNewsBot/1.0 (+https://www.araraquaranews.com.br)"
try: print("@@@ IP", requests.get("https://api.ipify.org", timeout=15).text)
except Exception: pass
for u in ("https://www.araraquara.sp.gov.br/", "https://www.araraquara.sp.gov.br/noticias", "https://www.araraquara.sp.gov.br/rss", "https://ecrie20.com.br/araraquara.sp.gov.br/feed.xml",
          "https://www.matao.sp.gov.br/", "https://www.matao.sp.gov.br/feed/"):
    q = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m %H:%M:%S")
    try:
        r = requests.get(u, headers={"User-Agent": BOT}, timeout=25)
        t = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.S | re.I)
        print(f"@@@ {q} {u} -> {r.status_code} | {(t.group(1).strip() if t else '')[:80]} | {len(r.text)} | ray {r.headers.get('cf-ray', '-')} | final {r.url}")
    except Exception as e:
        print(f"@@@ {q} {u} -> ERRO {type(e).__name__} {str(e)[:120]}")
