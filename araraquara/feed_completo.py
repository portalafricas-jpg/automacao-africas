"""Matéria tirada inteira do RSS (22/12/2026). A página da Prefeitura de Araraquara bloqueia o robô, mas o XML oficial traz
o texto completo e as fotos. Usado no lugar de abrir a página; sem isso nenhuma notícia da Prefeitura é escrita."""
import html
import os
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo

FEEDS = {"araraquara.sp.gov.br": ("https://ecrie20.com.br/araraquara.sp.gov.br/feed.xml", "Prefeitura de Araraquara"),
         "matao.sp.gov.br": ("https://ecrie20.com.br/matao.sp.gov.br/feed.xml", "Prefeitura de Matão"),
         "borborema.sp.gov.br": ("https://ecrie20.com.br/borborema.sp.gov.br/feed.xml", "Prefeitura de Borborema"),
         "taquaritinga.sp.gov.br": ("https://ecrie20.com.br/taquaritinga.sp.gov.br/feed.xml", "Prefeitura de Taquaritinga")}
_CACHE = {}


def _casa(link):
    return urlparse(link).netloc.lower().replace("www.", "")


def serve(link):
    return _casa(link) in FEEDS


def _itens(url):
    if url not in _CACHE:
        raiz = ET.fromstring(robo.consertar_xml(robo.baixar(url)).encode("utf-8"))
        _CACHE[url] = list(raiz.iter("item"))
    return _CACHE[url]


def _texto(h):
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>", "\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    for _ in range(2):
        h = html.unescape(h)
    linhas = [re.sub(r"[ \t\xa0]+", " ", x).strip() for x in h.split("\n")]
    return "\n\n".join(x for x in linhas if x)


def _maior(u):
    """O XML manda a foto média (m_); a mesma foto existe em tamanho grande (g_)."""
    g = u.replace("/imagem/m_", "/imagem/g_")
    if g != u:
        try:
            req = robo.urllib.request.Request(g, headers={"User-Agent": robo.navegadores(g)[0]})
            with robo.urllib.request.urlopen(req, timeout=20) as r:
                if r.status == 200 and r.headers.get("content-type", "").startswith("image"):
                    return g
        except Exception:
            pass
    return u


def materia(link):
    """Mesmo formato de robo.extrair_materia. Devolve None se a notícia não estiver mais no XML."""
    url, nome = FEEDS[_casa(link)]
    try:
        achados = [i for i in _itens(url) if (i.findtext("link") or "").strip().rstrip("/") == link.rstrip("/")]
    except Exception as e:
        robo.log(f"  XML da {nome} não abriu: {e}")
        return None
    if not achados:
        return None
    corpo = max((max((e.text or "" for e in i if e.tag.endswith("description") or e.tag.endswith("encoded")), key=len, default="") for i in achados), key=len)
    if "&lt;" in corpo and "<p" not in corpo:
        corpo = html.unescape(corpo)
    bruto = " ".join(ET.tostring(i, encoding="unicode") for i in achados)
    fotos = []
    for u in re.findall(r"https?://[^\s\"'<>&]+?\.(?:jpe?g|png|webp)", html.unescape(html.unescape(bruto)), re.I):
        if "brasao" not in u.lower() and "/logo" not in u.lower() and u not in fotos:
            fotos.append(u)
    fotos = [_maior(u) for u in fotos]
    texto = _texto(corpo)
    m = re.search(r"(?im)^(?:fotos?|cr[ée]ditos?)\s*(?:da foto)?\s*:\s*(.{3,60})$", texto)
    credito = f"{m.group(1).strip()} / {nome}" if m and nome.lower() not in m.group(1).lower() else f"Divulgação / {nome}"
    return {"texto": texto, "imagem": fotos[0] if fotos else "", "veiculo": nome, "autor": "", "credito_foto": credito, "embeds": [],
            "links_uteis": robo.achar_links_uteis(corpo), "fotos_corpo": [{"url": u, "credito": credito, "legenda": ""} for u in fotos[1:]]}
