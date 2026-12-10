import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo
for i in robo.ler_rss("https://araraquaraagora.com/feed.xml")[:6]:
    print("FEEDITEM", i["link"], "|", i["titulo"][:70], "|", i["data"])
for url in ["https://araraquaraagora.com/policia", "https://araraquaraagora.com/editoria/9/regiao"]:
    p = robo.baixar(url)
    hs = list(dict.fromkeys(re.findall(r'href="(/[^"#?]{25,})"', p)))
    print("##", url)
    for h in hs[:12]: print("   ", h[:120])
