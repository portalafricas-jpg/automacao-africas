"""Consulta (sem publicar): perfis comerciais dos clientes na API oficial e vagas abertas em Araraquara no portal da Gupy."""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
for u in ("unimedararaquara", "unimed.araraquara", "casadospneusara", "casadospneusararaquara", "skinaoconstrucao", "skinaodaconstrucao", "galpaoestofados", "galpaoestofadosararaquara",
          "vilacopos", "vilacopos.araraquara", "vilacoposararaquara", "araraquara.adn"):
    try:
        d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,biography,followers_count,media.limit(1){{timestamp,media_type,permalink,media_url,thumbnail_url}}}}"})["business_discovery"]
        m = (d.get("media") or {}).get("data", [{}])[0]
        print(f"@@@ @{u} | {d.get('name')} | {d.get('followers_count')} seg | ultimo {m.get('timestamp','')[:10]} {m.get('media_type')} img={'sim' if m.get('media_url') or m.get('thumbnail_url') else 'nao'} | {(d.get('biography') or '')[:90]!r}")
    except Exception as e: print(f"@@@ @{u} -> {str(e)[:90]}")
tot = 0
for off in (0, 100):
    r = requests.get("https://employability-portal.gupy.io/api/v1/jobs", params={"city": "Araraquara", "limit": 100, "offset": off}, timeout=30)
    if off == 0: print("@@@ gupy", r.status_code, r.text[:150] if r.status_code != 200 else "")
    if r.status_code != 200: break
    l = r.json().get("data", [])
    if off == 0 and l: print("@@@ campos", list(l[0]))
    for v in l: print(f"@@@ VAGA {v.get('publishedDate','')[:10]} | {v.get('careerPageName')} | {v.get('name')} | {v.get('city')} | ate {str(v.get('applicationDeadline'))[:10]} | {v.get('type')} | pcd={v.get('disabilities')} | {v.get('jobUrl')}")
    if len(l) < 100: break
