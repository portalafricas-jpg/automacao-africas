"""Araraquara News: mostra onde o São Carlos Agora põe o crédito das fotos."""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import robo
s = {}
for u in ["https://www.saocarlosagora.com.br/regiao/2026/12/09/engavetamento-envolvendo-cinco-veiculos-deixa-feridos-na-washington-luis.html",
          "https://www.saocarlosagora.com.br/cidade/2026/12/09/serra-do-aracy-sera-interditada-para-recape-e-linhas-de-onibus-terao-alteracao.html",
          "https://www.saocarlosagora.com.br/cidade/2026/12/10/inscricoes-para-220-vagas-gratuitas-no-cursinho-da-ufscar-comecam-nesta-quinta-feira.html"]:
    try:
        p = robo.baixar(u)
    except Exception as e:
        s[u] = str(e); continue
    m = robo.extrair_materia(u)
    trechos = []
    for pad in [r"(?i)(foto|cr[eé]dito|imagem|divulga[cç][aã]o|reprodu[cç][aã]o)[^<]{0,80}"]:
        for x in re.finditer(pad, re.sub(r"<script.*?</script>", "", p, flags=re.S)):
            trechos.append(html.unescape(p[max(0, x.start()-150):x.end()+20]))
    s[u] = {"credito_extraido": m["credito_foto"], "imagem": m["imagem"], "trechos": [re.sub(r"\s+", " ", t)[:260] for t in trechos[:12]]}
json.dump(s, open("araraquara/estado/verificacao.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(s, ensure_ascii=False, indent=1))
