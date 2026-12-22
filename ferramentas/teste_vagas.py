"""Conta os comentários APP por assunto nos posts do Araraquara News (só números) e vê se páginas de vaga abrem para o robô."""
import os, re, sys
from collections import defaultdict
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import requests, comentarios as c, comentarios_an as an
c.TOKEN, c.PAGINA, c.IG = an.chave_da_conta()
posts = c.meta("GET", f"{c.IG}/media", {"fields": "id,caption,timestamp,comments_count,like_count", "limit": "100"}).get("data", [])
TEMAS = [("vagas", r"\bvagas?\b|emprego|\bpat\b"), ("falecimento", r"falec|pesar|vel[oó]rio"), ("policia/acidente", r"pol[ií]cia|pres[oa]\b|acidente|crime|gcm|morre|morto"),
         ("esporte", r"ferrovi[aá]ria|palmeiras|corinthians|santos|guerreiras"), ("tempo", r"previs[aã]o"), ("cultura/agenda", r"agenda|show|cinema|sesc|teatro|natal")]
s = defaultdict(lambda: [0, 0, 0, 0])
for p in posts:
    leg = (p.get("caption") or "").lower()
    tema = next((n for n, e in TEMAS if re.search(e, leg[:220])), "outros")
    pedidos = 0
    if p.get("comments_count"):
        try: pedidos = sum(c.pediu_app(x.get("text")) for x in c.meta("GET", f"{p['id']}/comments", {"fields": "text", "limit": "100"}).get("data", []))
        except Exception: pass
    a = s[tema]; a[0] += 1; a[1] += pedidos; a[2] += p.get("comments_count") or 0; a[3] += p.get("like_count") or 0
    if tema == "vagas": print(f"@@@ vaga {p['timestamp'][:10]} APP={pedidos} com={p.get('comments_count')} curt={p.get('like_count')} | {(p.get('caption') or ' ').splitlines()[0][:70]}")
print(f"@@@ {len(posts)} posts, de {posts[-1]['timestamp'][:10]} a {posts[0]['timestamp'][:10]}")
for t, (n, a, k, l) in sorted(s.items(), key=lambda x: -x[1][1] / x[1][0]): print(f"@@@ {t}: {n} posts | APP {a} ({a/n:.1f} por post) | comentários {k/n:.1f} | curtidas {l/n:.0f}")
for u in ("https://br.jooble.org/vagas-de-emprego/Araraquara%2C-SP", "https://www.linkedin.com/jobs/search?location=Araraquara", "https://br.indeed.com/jobs?q=&l=Araraquara",
          "https://www.adzuna.com.br/araraquara", "https://portal.gupy.io/job-search/city=Araraquara", "https://www.infojobs.com.br/empregos-em-araraquara,-sp.aspx"):
    try:
        x = requests.get(u, timeout=25)
        print(f"@@@ {x.status_code} {len(x.text)} araraquara={x.text.lower().count('araraquara')} {u[:70]}")
    except Exception as e: print("@@@ ERRO", type(e).__name__, u[:70])
