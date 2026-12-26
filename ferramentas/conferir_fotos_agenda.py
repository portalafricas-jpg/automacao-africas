# Confere no RSS geral do site (o mesmo que o app lê) quais itens de cultura saem sem foto,
# e se a foto da própria matéria (og:image) existe. Só imprime o relatório.
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (AppAraraquaraNews)"}
RSS = "https://www.araraquaranews.com.br/noticias.xml"

def campo(it, tag):
    m = re.search(rf"<{tag}[^>]*>([\s\S]*?)</{tag}>", it, re.I)
    return re.sub(r"^<!\[CDATA\[|\]\]>$", "", m.group(1).strip()) if m else ""

def atributo(it, tag):
    m = re.search(rf"<{tag}[^>]*url=[\"']([^\"']+)[\"']", it, re.I)
    return m.group(1) if m else ""

def foto_do_item(it):
    html = campo(it, "content:encoded")
    m = re.search(r"<img[^>]+(?:data-src|data-lazy-src|src)=[\"']([^\"']+)[\"']", html, re.I)
    return atributo(it, "media:content") or atributo(it, "media:thumbnail") or atributo(it, "enclosure") or (m.group(1) if m else "")

def og(link):
    try:
        h = urllib.request.urlopen(urllib.request.Request(link, headers=UA), timeout=30).read(200000).decode("utf-8", "ignore")
        m = re.search(r"<meta[^>]+property=[\"']og:image[\"'][^>]*content=[\"']([^\"']+)[\"']", h, re.I)
        return m.group(1) if m else ""
    except Exception as e:
        return f"erro {type(e).__name__}"

xml = urllib.request.urlopen(urllib.request.Request(RSS, headers=UA), timeout=60).read().decode("utf-8", "ignore")
itens = [i for i in re.split(r"<item>", xml, flags=re.I)[1:]]
itens = [i.split("</item>")[0] for i in itens]
print("itens no RSS:", len(itens))
for it in itens:
    cat = campo(it, "category").lower()
    if "cultura" not in cat and "regiao" not in cat and "região" not in cat:
        continue
    titulo = campo(it, "title")
    foto = foto_do_item(it)
    if foto:
        print(f"COM FOTO | {cat} | {titulo[:80]}")
    else:
        print(f"SEM FOTO no RSS | {cat} | {titulo[:80]} | og:image = {og(campo(it, 'link')) or '(vazio)'}")
