"""Diagnóstico (17/12/2026): abre, do GitHub, endereços de fontes e matérias e mostra o que o robô enxerga
(status, título, data, foto e crédito; nos feeds, os últimos itens). Não publica nada."""
import re, sys, requests, html
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
for url in [a for a in sys.argv[1:] if not a.startswith("--")]:
    print("\n=====", url)
    try:
        r = requests.get(url, headers=UA, timeout=40)
        t = r.text
        print("status", r.status_code, "| tamanho", len(t))
        if "<rss" in t[:500] or "<feed" in t[:500]:
            for it in re.findall(r"<item>(.*?)</item>", t, re.S)[:6]:
                ti = re.search(r"<title>(.*?)</title>", it, re.S); da = re.search(r"<pubDate>(.*?)</pubDate>", it)
                print("  -", da.group(1) if da else "", "|", html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", ti.group(1)))[:90] if ti else "")
            continue
        for nome, padrao in [("titulo", r'property="og:title" content="([^"]*)'), ("data", r'article:published_time" content="([^"]*)'),
                             ("data2", r'"datePublished"\s*:\s*"([^"]*)'), ("foto", r'property="og:image" content="([^"]*)')]:
            m = re.search(padrao, t)
            print(" ", nome, ":", html.unescape(m.group(1))[:160] if m else "-")
        for m in re.findall(r"(?:Foto|Fotos|Cr[eé]dito)[^<]{0,80}", t)[:5]:
            print("  crédito? :", html.unescape(m)[:100])
        if "--texto" in sys.argv:
            import trafilatura
            print("  TEXTO:\n" + (trafilatura.extract(t, include_comments=False) or "-"))
            for m in re.findall(r'<img[^>]+src="([^"]+wp-content/uploads[^"]+)"', t)[:8]:
                print("  IMG:", m)
        links = sorted(set(re.findall(r'href="(https?://[^"]+)"', t)))
        host = re.search(r"https?://([^/]+)", url).group(1)
        print("  links do mesmo site:", len([l for l in links if host in l]))
        for l in [l for l in links if host in l and re.search(r"/\d{4}/|noticia|/[a-z0-9-]{25,}/?$", l)][:8]:
            print("   ", l[:140])
    except Exception as e:
        print("ERRO", type(e).__name__, e)
