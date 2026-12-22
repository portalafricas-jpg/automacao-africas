"""Consulta (não publica): últimos posts do cliente Galpão e links diretos das vagas nas páginas de carreira das empresas."""
import json, os, re, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
for u in ("galpaoestofados", "galpaoplanejados", "galpaoplanejados.araraquara", "galpaoplanejadosararaquara", "galpao.planejados", "galpaomobilidade", "galpaomoveis", "galpaomoveisararaquara", "grupogalpao"):
    try:
        d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,biography,website,followers_count,media.limit(12){{caption,timestamp,media_type,permalink}}}}"})["business_discovery"]
        print(f"@@@ @{u} | {d.get('name')} | {d.get('followers_count')} | {(d.get('biography') or '')!r} | {d.get('website')}")
        for m in d.get("media", {}).get("data", []): print("@@@   ", m["timestamp"][:16], m["media_type"], m["permalink"], "|", (m.get("caption") or "").replace("\n", " ")[:90])
    except Exception as e: print(f"@@@ @{u} -> {str(e)[:50]}")
for e in ("assai", "vemserassai", "cpfl", "cpflenergia", "piracanjuba", "grupopiracanjuba", "inpev", "servtec", "bigdutchman", "luiztonin", "tonin", "ohana", "okiar", "grupojs"):
    u = f"https://{e}.gupy.io/"
    try:
        x = requests.get(u, timeout=20)
        n = re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', x.text, re.S)
        vs = []
        def anda(o):
            if isinstance(o, dict):
                if o.get("title") and o.get("id") and "workplace" in o: vs.append(o)
                for v in o.values(): anda(v)
            elif isinstance(o, list):
                for v in o: anda(v)
        if n: anda(json.loads(n.group(1)))
        a = [v for v in vs if "araraquara" in json.dumps(v, ensure_ascii=False).lower()]
        print(f"@@@ {x.status_code} {u} vagas={len(vs)} araraquara={len(a)}")
        for v in a[:12]: print(f"@@@    {v['title']} -> {u}jobs/{v['id']}")
    except Exception as ex: print("@@@", type(ex).__name__, u)
