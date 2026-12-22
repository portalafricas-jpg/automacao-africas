"""Compara o Instagram do Araraquara News com o de concorrentes pela consulta oficial (só números públicos)."""
import os, sys
from datetime import datetime
from statistics import median
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
eu = c.meta("GET", c.IG, {"fields": "followers_count,media_count"}); print("@@@ NOS", eu)
for u in ("araraquara_news", "araraquaraagora", "falaararaquara", "fala_araraquara", "fala.araraquara", "falacidadeararaquara", "falacidade", "falacidade.araraquara", "araraquaraordinaria", "portalmorada", "acidadeon.araraquara"):
    try:
        d = c.meta("GET", c.IG, {"fields": f"business_discovery.username({u}){{name,followers_count,media_count,media.limit(50){{media_type,timestamp,like_count,comments_count,view_count,caption}}}}"})["business_discovery"]
    except Exception as e:
        print(f"@@@ @{u} -> {str(e)[:60]}"); continue
    l = d.get("media", {}).get("data", [])
    if not l: continue
    t = [datetime.strptime(x["timestamp"], "%Y-%m-%dT%H:%M:%S%z") for x in l]; dias = max((t[0] - t[-1]).total_seconds() / 86400, .1)
    print(f"@@@ @{u} | {d.get('name')} | {d['followers_count']} seg | {len(l)/dias:.1f} posts/dia | 1o {t[0]:%d/%m} ultimo {t[-1]:%d/%m}")
    for tipo in ("VIDEO", "CAROUSEL_ALBUM", "IMAGE"):
        g = [x for x in l if x["media_type"] == tipo]
        if g: print(f"@@@    {tipo}: {len(g)} | curtidas mediana {median(x.get('like_count') or 0 for x in g):.0f} | comentarios media {sum(x.get('comments_count') or 0 for x in g)/len(g):.1f} | views mediana {median(x.get('view_count') or 0 for x in g):.0f} max {max(x.get('view_count') or 0 for x in g)}")
    for x in sorted(l, key=lambda x: -((x.get("view_count") or 0) + 10 * (x.get("like_count") or 0)))[:3]: print("@@@      top", x["media_type"], x.get("view_count"), x.get("like_count"), (x.get("caption") or "").split("\n")[0][:80])
