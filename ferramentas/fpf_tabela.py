# Lê a página oficial da FPF e procura links de tabela do Paulistão.
import re, urllib.request, urllib.error
URLS = ["https://www.fpf.com.br/", "https://www.fpf.com.br/competicoes/paulistao/"]
UA = {"User-Agent": "Mozilla/5.0"}
for u in URLS:
    print("==", u)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r:
            html = r.read().decode("utf-8", "ignore")
            print("status", r.status, "bytes", len(html))
            links = set(re.findall(r'href="([^"]*(?:paulist|tabela|jogos|campeonato)[^"]*)"', html, re.I))
            for l in sorted(links)[:40]:
                print(" link", l)
            txt = re.sub(r"<[^>]+>", " ", html)
            for m in re.finditer(r"(Paulist[^.]{0,120})", txt):
                print(" txt", m.group(1)[:140].strip())
                break
    except urllib.error.HTTPError as e:
        print("HTTP", e.code)
    except Exception as e:
        print("erro", e)
