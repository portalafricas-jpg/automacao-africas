"""Araraquara News: confere acesso ao site da Câmara, as fotos das matérias dela e o banco de fotos do Drive."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo, robo_an
from datetime import datetime, timezone
s = {}
pag = robo.baixar("https://www.camara-arq.sp.gov.br/Noticia")
links = [l for l in dict.fromkeys(re.findall(r'href="([^"]*/noticias/[^"]+)"', pag))][:4]
s["camara_pagina"] = {"tamanho": len(pag), "materias": links}
for l in links[:3]:
    u = l if l.startswith("http") else "https://www.camara-arq.sp.gov.br" + l
    m = robo.extrair_materia(u)
    img = m["imagem"]
    img_corr = re.sub(r"(\.br)(\d{2,5})/", r"\1:\2/", img or "")
    s[u] = {"texto_caracteres": len(m["texto"]), "foto_original": img, "foto_corrigida": img_corr,
            "abre_original": robo_an.imagem_abre(img), "abre_corrigida": robo_an.imagem_abre(img_corr), "credito": m["credito_foto"],
            "fotos_corpo": [f["url"] for f in m.get("fotos_corpo", [])][:3]}
agora = datetime.now(timezone.utc)
for t in ["cidade", "educacao", "policia", "saude", "prefeitura", "regiao", "emprego"]:
    fotos = robo_an.fotos_do_banco(t, agora)
    s["banco_" + t] = {"fotos": len(fotos), "primeira_abre": robo_an.imagem_abre(fotos[0]) if fotos else None}
json.dump(s, open("araraquara/estado/verificacao.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(s, ensure_ascii=False, indent=1))
