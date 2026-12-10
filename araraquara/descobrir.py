"""Araraquara News: descobre se cada site da lista tem RSS e quantas matérias o robô consegue ler."""
import json, os, re, sys
from urllib.parse import urljoin
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo

SITES = [
    "https://esporte.ig.com.br/",
    "https://www.camara.leg.br/noticias/rss/ultimas-noticias",
    "https://www.futebolinterior.com.br/",
    "https://www.futebolinterior.com.br/clube/ferroviaria-futebol-s-a/",
    "https://www.sesisp.org.br/eventos?data=0&codigoUnidade=8551cafc-9590-44c5-80f8-839e7986ff50&search=",
    "https://www.saocarlosagora.com.br/",
    "https://g1.globo.com/sp/sao-carlos-regiao/",
    "https://site.mataourgente.com.br/",
    "https://portalmorada.com.br/",
    "https://www.araraquara.sp.gov.br/noticias",
    "https://www.camara-arq.sp.gov.br/Noticia",
]
EXTRAS = ["feed/", "rss/", "feed", "rss.xml", "?feed=rss2"]
saida = []
for url in SITES:
    r = {"site": url, "rss": [], "erro": "", "pagina_itens": 0, "exemplos": []}
    try:
        pagina = robo.baixar(url)
        if pagina.lstrip().startswith("<?xml") or "<rss" in pagina[:500]:
            r["rss"].append(url)
        for m in re.findall(r'<link[^>]+type="application/(?:rss|atom)\+xml"[^>]*>', pagina, re.I):
            h = re.search(r'href="([^"]+)"', m)
            if h:
                r["rss"].append(urljoin(url, h.group(1)))
    except Exception as e:
        r["erro"] = str(e)[:120]
    if not r["rss"]:
        for x in EXTRAS:
            t = urljoin(url, x)
            try:
                if robo.ler_rss(t):
                    r["rss"].append(t); break
            except Exception:
                pass
    r["rss"] = list(dict.fromkeys(r["rss"]))
    for f in r["rss"][:3]:
        itens = robo.ler_rss(f)
        r.setdefault("rss_itens", {})[f] = [i["titulo"][:90] + (" | " + i["data"].isoformat() if i["data"] else " | sem data") for i in itens[:4]]
    itens = robo.ler_pagina_de_noticias(url)
    r["pagina_itens"] = len(itens)
    r["exemplos"] = [i["titulo"][:90] + " -> " + i["link"] for i in itens[:4]]
    saida.append(r)
    print(json.dumps(r, ensure_ascii=False, indent=1))
os.makedirs("araraquara/estado", exist_ok=True)
json.dump(saida, open("araraquara/estado/descoberta-fontes.json", "w"), ensure_ascii=False, indent=1)
