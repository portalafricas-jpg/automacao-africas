"""Só leitura (17/12/2026): lista o que o RSS geral do site traz dos últimos 10 dias (autor, categoria, arte)
e tenta achar os endereços de RSS das colunas, para saber por que post de colunista não chega às redes."""
import re
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}


def baixar(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        return str(e)[:80], ""


st, x = baixar("https://www.africas.com.br/noticias.xml")
itens = re.findall(r"<item>(.*?)</item>", x, re.S)
print("noticias.xml:", st, len(itens), "itens")


def campo(it, n):
    m = re.search(rf"<{n}[^>]*>(.*?)</{n}>", it, re.S)
    return re.sub(r"^<!\[CDATA\[|\]\]>$", "", m.group(1).strip()) if m else ""


for it in itens:
    print(" |", campo(it, "pubDate")[5:22], "|", campo(it, "dc:creator")[:25], "|", campo(it, "category")[:20], "|",
          "arte" if campo(it, "social:image") else "SEM ARTE", "|", campo(it, "title")[:70], "|", campo(it, "link")[-60:])
for url in ["https://www.africas.com.br/colunas.xml", "https://www.africas.com.br/colunas/rss",
            "https://www.africas.com.br/artigos.xml", "https://www.africas.com.br/colunas", "https://www.africas.com.br/sitemap.xml"]:
    st, y = baixar(url)
    print("\n==", url, st, len(y))
    print("\n".join(sorted(set(re.findall(r"https://www\.africas\.com\.br/(?:coluna|colunas|artigo)[^\s\"<]*", y)))[:40]))

st, y = baixar("https://www.africas.com.br/colunas.xml")
itens = re.findall(r"<item>(.*?)</item>", y, re.S)
print("\n\nCOLUNAS.XML", len(itens))
print(itens[0][:2500] if itens else y[:1500])
for it in itens:
    print(" |", campo(it, "pubDate")[5:22], "|", campo(it, "dc:creator")[:25], "|", campo(it, "category")[:20], "|",
          "arte" if campo(it, "social:image") else "SEM ARTE", "|", campo(it, "title")[:70])
