# Teste sem publicar: pega no RSS do site a imagem da agenda cultural desta semana (a arte que o site cria)
# e grava em araraquara/previas/ para conferir a tela 1 do carrossel.
import os, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (AppAraraquaraNews)"}
RSS = "https://www.araraquaranews.com.br/noticias.xml"
xml = urllib.request.urlopen(urllib.request.Request(RSS, headers=UA), timeout=60).read().decode("utf-8", "ignore")
itens = [i.split("</item>")[0] for i in re.split(r"<item>", xml, flags=re.I)[1:]]
for it in itens:
    t = re.search(r"<title[^>]*>(.*?)</title>", it, re.S)
    titulo = re.sub(r"^<!\[CDATA\[|\]\]>$", "", t.group(1).strip()) if t else ""
    if "agenda" not in titulo.lower():
        continue
    m = re.search(r"<media:content[^>]*url=[\"']([^\"']+)", it) or re.search(r"<enclosure[^>]*url=[\"']([^\"']+)", it) \
        or re.search(r"<img[^>]+src=[\"']([^\"']+)", it)
    if not m:
        print("SEM IMAGEM NO RSS:", titulo[:90]); continue
    print("ARTE:", titulo[:90], "->", m.group(1)[:160])
    dados = urllib.request.urlopen(urllib.request.Request(m.group(1), headers=UA), timeout=60).read()
    os.makedirs("araraquara/previas", exist_ok=True)
    open("araraquara/previas/arte-agenda-site.jpg", "wb").write(dados)
    print("GRAVADA", len(dados), "bytes")
    break
else:
    print("NENHUMA AGENDA NO RSS")
