"""Araraquara News: teste do RSS novo da Prefeitura de Araraquara (ecrie20)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo
URL = "https://ecrie20.com.br/araraquara.sp.gov.br/feed.xml"
p = robo.baixar(URL)
print("TAMANHO", len(p)); print("INICIO", p[:400])
itens = re.findall(r"<item>(.*?)</item>", p, re.S)
print("ITENS", len(itens))
saida = []
for it in itens[:8]:
    def tag(t):
        m = re.search(rf"<{t}[^>]*>(.*?)</{t}>", it, re.S); return (m.group(1).strip() if m else "")[:300]
    imgs = re.findall(r'(https?://[^"\'<> ]+\.(?:jpg|jpeg|png|webp))', it, re.I)
    d = {"titulo": tag("title"), "link": tag("link"), "data": tag("pubDate"), "desc": re.sub(r"<[^>]+>|<!\[CDATA\[|\]\]>", "", tag("description"))[:200], "imagens": imgs[:3]}
    saida.append(d); print(json.dumps(d, ensure_ascii=False))
if itens:
    lk = re.sub(r"<!\[CDATA\[|\]\]>", "", saida[0]["link"])
    try:
        m = robo.extrair_materia(lk) if hasattr(robo, "extrair_materia") else None
        print("MATERIA", str(m)[:800])
    except Exception as e:
        print("MATERIA ERRO", e)
json.dump(saida, open("araraquara/estado/prefeitura-feed-teste.json", "w"), ensure_ascii=False, indent=1)
