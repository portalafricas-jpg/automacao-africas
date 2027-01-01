# Lê o feed público do site Araraquara News e mostra o que ele está listando.
import re, urllib.request, urllib.error
URLS = ["https://www.araraquaranews.com.br/noticias.xml"]
for u in URLS:
    print("==", u)
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            xml = r.read().decode("utf-8", "ignore")
            print("status", r.status, "bytes", len(xml))
            items = re.findall(r"<item>(.*?)</item>", xml, re.S)
            print("itens", len(items))
            for it in items[:5]:
                t = re.search(r"<title>(.*?)</title>", it, re.S)
                d = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
                print(" -", (d.group(1) if d else "?"), "|", (t.group(1)[:90] if t else "?"))
            for n,it in enumerate(items,1):
                if "Rogério" in it or "teste-video-ferroviaria" in it or "Dudinha" in it:
                    print("ACHEI na posição", n, re.search(r"<title>(.*?)</title>", it, re.S).group(1)[:80], re.search(r"<pubDate>(.*?)</pubDate>", it, re.S).group(1))
            print("ultimo pubDate", re.findall(r"<pubDate>(.*?)</pubDate>", xml)[-1:])
            last = re.findall(r"<lastBuildDate>(.*?)</lastBuildDate>", xml)
            print("lastBuildDate", last[:1])
    except urllib.error.HTTPError as e:
        print("HTTP", e.code)
    except Exception as e:
        print("erro", e)
