"""Publica a ponte do Araraquara News na Cloudflare (mesma conta do formulário) e testa as fontes novas."""
import json, os, re, sys, time, uuid
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import cloudflare_publicar as cf
import robo

NOME = "ponte-araraquara-news"
saida = {}
cid = cf.conta()
codigo = open(os.path.join(os.path.dirname(__file__), "ponte.js"), "rb").read()
meta = {"main_module": "ponte.js", "compatibility_date": "2024-11-01"}
f = "----an" + uuid.uuid4().hex
corpo = (f"--{f}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
         + json.dumps(meta).encode() + b"\r\n"
         + f"--{f}\r\nContent-Disposition: form-data; name=\"ponte.js\"; filename=\"ponte.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode()
         + codigo + b"\r\n" + f"--{f}--\r\n".encode())
cf.api("PUT", f"/accounts/{cid}/workers/scripts/{NOME}", corpo, {"Content-Type": f"multipart/form-data; boundary={f}"})
cf.api("POST", f"/accounts/{cid}/workers/scripts/{NOME}/subdomain", {"enabled": True})
base = f"https://{NOME}.{cf.subdominio(cid)}.workers.dev/?url="
saida["ponte"] = base
time.sleep(15)
import urllib.parse
for teste in ["https://www.araraquara.sp.gov.br/noticias", "https://www.araraquara.sp.gov.br/"]:
    try:
        p = robo.baixar(base + urllib.parse.quote(teste, safe=""), tempo=40)
        links = re.findall(r'href="([^"]*noticia[^"]*)"', p)[:8]
        saida[teste] = {"ok": True, "tamanho": len(p), "titulo": re.findall(r"<title>(.*?)</title>", p, re.S)[:1], "links": links}
    except Exception as e:
        saida[teste] = {"ok": False, "erro": str(e)[:200]}
for u in ["https://www.matao.sp.gov.br/feed/", "https://www.matao.sp.gov.br/noticias/", "https://www.ibate.sp.gov.br/site/", "https://ibate.sp.gov.br/site/",
          "https://www.ibate.sp.gov.br/site/feed/", "https://www.camaraibate.sp.gov.br/", "https://www.ibate.sp.leg.br/", "https://ibate.sp.leg.br/",
          "https://www.camaraibate.sp.gov.br/RSS", "https://www.ibate.sp.leg.br/RSS"]:
    try:
        p = robo.baixar(u, tempo=20)
        itens = robo.ler_rss(u) if ("feed" in u or "RSS" in u) else []
        saida[u] = {"ok": True, "tamanho": len(p), "rss_itens": [i["titulo"][:80] for i in itens[:3]],
                    "links_noticia": list(dict.fromkeys(re.findall(r'href="([^"]*noticia[^"]*)"', p)))[:5],
                    "rss_declarado": re.findall(r'<link[^>]+(?:rss|atom)\+xml[^>]+href="([^"]+)"', p)[:2]}
    except Exception as e:
        saida[u] = {"ok": False, "erro": str(e)[:150]}
json.dump(saida, open("araraquara/estado/teste-ponte.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(saida, ensure_ascii=False, indent=1))
