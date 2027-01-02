"""Feed do app Araraquara News: acumula as últimas matérias de cada categoria (até 30).

O feed do site (araraquara/feeds/<categoria>.xml) continua com só a última matéria, como o site espera.
Este feed (araraquara/feeds-app/<categoria>.xml) é lido só pelo app, pelo worker.
"""
import html
import os
import re
from email.utils import format_datetime
from datetime import datetime, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA_APP = os.path.join(AQUI, "feeds-app")
SITE = "https://www.araraquaranews.com.br"
LIMITE = 100


def _cdata(s):
    return (s or "").replace("]]>", "]]]]><![CDATA[>")


def item_rss(m, data=None):
    dt = data or datetime.now(timezone.utc)
    link = html.escape(m["link"], quote=False)
    return f"""<item>
<title><![CDATA[{_cdata(m['titulo'])}]]></title>
<link>{link}</link>
<guid isPermaLink="true">{link}</guid>
<description><![CDATA[{_cdata(m.get('linha_fina', ''))}]]></description>
<content:encoded><![CDATA[{_cdata(m.get('corpo_html', ''))}]]></content:encoded>
<category>{m['categoria']}</category>
<media:content url="{html.escape(m.get('imagem') or '', quote=True)}" medium="image" />
<media:description type="plain">{html.escape(m.get('credito_imagem') or 'Divulgação', quote=False)}</media:description>
<pubDate>{format_datetime(dt, usegmt=True)}</pubDate>
</item>"""


def feed_com(blocos):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
<title>Araraquara News</title>
<link>{SITE}</link>
<description>Araraquara News</description>
<language>pt-br</language>
{chr(10).join(blocos)}
</channel>
</rss>"""


def gravar(m):
    """Põe a matéria nova no topo do feed da categoria, sem repetir, até LIMITE itens."""
    os.makedirs(PASTA_APP, exist_ok=True)
    arq = os.path.join(PASTA_APP, f"{m['categoria']}.xml")
    antigos = []
    if os.path.exists(arq):
        antigos = re.findall(r"<item>.*?</item>", open(arq, encoding="utf-8").read(), re.S)
    link = html.escape(m["link"], quote=False)
    antigos = [x for x in antigos if f"<link>{link}</link>" not in x]
    open(arq, "w", encoding="utf-8").write(feed_com([item_rss(m)] + antigos[:LIMITE - 1]))
