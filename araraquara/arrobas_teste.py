"""Testa nomes prováveis de Instagram (consulta gratuita business_discovery); só existe resposta se a conta for profissional."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ferramentas"))
import concorrentes as c
c.POSTS = 1
t, ig = os.environ["META_PAGE_TOKEN"].strip(), os.environ["IG_USER_ID"].strip()
for n in sys.argv[1].split(","):
    d, e = c.consultar(t, ig, n.strip())
    print(n, "->", (d.get("name"), d.get("followers_count")) if d else "não achou")
