"""Araraquara News: procura o endereço certo das fotos da Câmara."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo, robo_an
s = {}
for u in ["https://www.camara-arq.sp.gov.br/noticias/subtenente-rodrigo-durante-recebe-titulo-de-cidadao-araraquarense",
          "https://www.camara-arq.sp.gov.br/noticias/camara-elege-composicao-da-mesa-diretora-para-o-bienio-20272028"]:
    p = robo.baixar(u)
    imgs = list(dict.fromkeys(re.findall(r'(?:src|href|content)="([^"]*Arquivos[^"]*)"', p, re.I)))[:6]
    testes = {}
    for i in imgs:
        nome = re.sub(r"^.*?/Arquivos/", "/Arquivos/", i)
        for base in ["https://www.camara-arq.sp.gov.br", "http://www.camara-arq.sp.gov.br", "https://camara-arq.sp.gov.br"]:
            testes[base + nome] = robo_an.imagem_abre(base + nome)
    s[u] = {"imagens_no_html": imgs, "testes": testes}
json.dump(s, open("araraquara/estado/verificacao.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(s, ensure_ascii=False, indent=1))
