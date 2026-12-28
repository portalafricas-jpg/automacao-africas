"""Fala Araraquara, polícia: mostra o que o robô lê (texto, foto e crédito). Não publica nada."""
import os, sys, re, html, requests
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import robo, robo_an as a
print("@@@ ROBOTS", re.sub(r"\s+", " ", robo.baixar("https://www.falaararaquara.com.br/robots.txt")))
F = {"nome": "Fala Araraquara - Polícia", "url": "https://www.falaararaquara.com.br/noticias/noticias/policia", "padrao_link": "/noticia/"}
its = a.ler_pagina(F); print("@@@ itens", len(its))
for i in its: print("@@@ -", i["titulo"][:95], "|", i["link"][32:75])
for i in its[:6]:
    h = robo.baixar(i["link"]); m = robo.extrair_materia(i["link"])
    print("@@@ ==", i["link"]); print("@@@ lido:", {k: (v[:200] if isinstance(v, str) else v) for k, v in m.items() if k != "links_uteis"})
    for x in re.finditer(r"(?i)foto[s]?\s*:|flavio|fl[aá]vio|divulga[cç][aã]o", h):
        print("@@@   crédito:", re.sub(r"\s+", " ", h[max(0, x.start() - 70):x.end() + 90]))
    print("@@@   datas:", re.findall(r"\d{2}/\d{2}/\d{4}[^<]{0,12}", h)[:5], "| imgs:", list(dict.fromkeys(re.findall(r'https?://[^"\' ]+?\.(?:jpe?g|png|webp)', h)))[:8])
