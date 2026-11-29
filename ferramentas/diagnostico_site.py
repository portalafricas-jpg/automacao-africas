# Diagnóstico: o site africas.com.br está entregando as fotos para os robôs do GitHub? (não publica nada)
import json
import re
import urllib.request

posts = json.load(open("estado/posts-redes.json", encoding="utf-8"))
urls = ["https://www.africas.com.br/", "https://africas.com.br/"]
urls += [p["foto"] for p in posts if p.get("foto")][-3:]
perfis = {
    "robô": {"User-Agent": "robo-africas-redes"},
    "navegador": {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                                "Chrome/131.0 Safari/537.36", "Accept": "*/*"},
}
for url in urls:
    for nome, cab in perfis.items():
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=30) as r:
                d = r.read()
                print(f"[{nome}] {r.status} {r.headers.get('Content-Type')} {len(d)} bytes servidor={r.headers.get('Server')} {url[-60:]}")
        except urllib.error.HTTPError as e:
            corpo = e.read().decode("utf-8", "ignore")
            titulo = re.search(r"<title>(.*?)</title>", corpo, re.S)
            texto = re.sub(r"<[^>]+>", " ", corpo)
            texto = re.sub(r"\s+", " ", texto)[:300]
            print(f"[{nome}] ERRO {e.code} servidor={e.headers.get('Server')} título={titulo.group(1).strip() if titulo else '-'} "
                  f"texto={texto!r} {url[-60:]}")
        except Exception as e:
            print(f"[{nome}] FALHA {e} {url[-60:]}")
