"""Araraquara News: testa endereços das prefeituras e câmaras da região e caminhos para ler o site da Prefeitura de Araraquara."""
import json, os, re, sys, unicodedata
from urllib.parse import urljoin, quote
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo

CIDADES = ["Américo Brasiliense","Boa Esperança do Sul","Borborema","Cândido Rodrigues","Dobrada","Fernando Prestes","Gavião Peixoto","Ibitinga","Itápolis","Matão","Motuca","Nova Europa","Rincão","Santa Ernestina","Santa Lúcia","Tabatinga","Taquaritinga","Trabiju","São Carlos"]

def slug(c, sep=""):
    c = unicodedata.normalize("NFD", c.lower())
    c = "".join(x for x in c if unicodedata.category(x) != "Mn")
    return c.replace(" ", sep)

def abre(url):
    try:
        p = robo.baixar(url, tempo=15)
        return p if len(p) > 2000 else ""
    except Exception:
        return ""

def achar_noticias(base, pagina):
    links = []
    for href in re.findall(r'href=["\']([^"\'#]+)["\']', pagina):
        u = urljoin(base, href)
        if re.search(r"/(noticias?|news|imprensa)(/|$|\?)", u, re.I) and u.startswith(base.split("/")[0] + "//" + base.split("/")[2]):
            links.append(u)
    return list(dict.fromkeys(links))[:3]

def rss_de(base, pagina):
    r = []
    for m in re.findall(r'<link[^>]+type="application/(?:rss|atom)\+xml"[^>]*>', pagina, re.I):
        h = re.search(r'href="([^"]+)"', m)
        if h: r.append(urljoin(base, h.group(1)))
    return r

saida = {"cidades": [], "prefeitura_araraquara": []}
for c in CIDADES:
    s, h = slug(c), slug(c, "-")
    cand = {
        "prefeitura": [f"https://www.{s}.sp.gov.br/", f"https://{s}.sp.gov.br/", f"https://www.{h}.sp.gov.br/", f"https://www.pm{s}.sp.gov.br/"],
        "camara": [f"https://www.camara{s}.sp.gov.br/", f"https://www.{s}.sp.leg.br/", f"https://{s}.sp.leg.br/", f"https://www.camara{s}.sp.leg.br/",
                   f"https://www.camara-{s}.sp.gov.br/", f"https://camara{s}.sp.gov.br/", f"https://www.cm{s}.sp.gov.br/"],
    }
    r = {"cidade": c}
    for tipo, urls in cand.items():
        for u in urls:
            p = abre(u)
            if p:
                r[tipo] = {"url": u, "rss": rss_de(u, p), "noticias": achar_noticias(u, p)}
                break
        else:
            r[tipo] = None
    saida["cidades"].append(r)
    print(json.dumps(r, ensure_ascii=False))

base = "https://www.araraquara.sp.gov.br/noticias"
for nome, url in [("direto", base), ("rss1", "https://www.araraquara.sp.gov.br/rss"), ("feed", "https://www.araraquara.sp.gov.br/feed"),
                  ("sitemap", "https://www.araraquara.sp.gov.br/sitemap.xml"), ("leitor jina", "https://r.jina.ai/" + base),
                  ("google noticias", robo.google_url("site:araraquara.sp.gov.br"))]:
    try:
        p = robo.baixar(url, tempo=25)
        saida["prefeitura_araraquara"].append({"caminho": nome, "ok": True, "tamanho": len(p), "inicio": re.sub(r"\s+", " ", p[:400]),
                                               "titulos": [i["titulo"][:90] for i in robo.ler_rss(url)[:4]] if nome == "google noticias" else []})
    except Exception as e:
        saida["prefeitura_araraquara"].append({"caminho": nome, "ok": False, "erro": str(e)[:150]})
    print(saida["prefeitura_araraquara"][-1])
json.dump(saida, open("araraquara/estado/descoberta-regiao.json", "w"), ensure_ascii=False, indent=1)
