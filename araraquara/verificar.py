"""Araraquara News: testa as páginas novas do São Carlos Agora e do Araraquara Agora."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo, robo_an
for url in ["https://www.saocarlosagora.com.br/regiao", "https://www.saocarlosagora.com.br/seguranca",
            "https://araraquaraagora.com/policia", "https://araraquaraagora.com/editoria/9/regiao", "https://araraquaraagora.com/"]:
    try:
        p = robo.baixar(url)
        rss = re.findall(r'<link[^>]+(?:rss|atom)\+xml[^>]+href="([^"]+)"', p)
        links = list(dict.fromkeys(re.findall(r'href="(https?://[^"]+)"', p)))
        print("##", url, "| tamanho", len(p), "| rss", rss[:3])
        for l in [x for x in links if re.search(r"/20\d\d/|/noticia|/\d{4,}", x)][:6]:
            print("   ", l[:140])
    except Exception as e:
        print("##", url, "ERRO", e)
for f in ["https://www.saocarlosagora.com.br/regiao/feed", "https://www.saocarlosagora.com.br/seguranca/feed", "https://araraquaraagora.com/feed", "https://araraquaraagora.com/rss"]:
    print("FEED", f, len(robo.ler_rss(f)))
