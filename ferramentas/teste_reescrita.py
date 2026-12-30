"""Mostra se o robô reescreve (sem copiar) matérias que a trava de cópia tinha derrubado. Não publica nada."""
import os, sys, re, json
from datetime import datetime, timezone
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import robo_an as a, robo, feed_completo as f
a.registrar = lambda i, d, x="": print("@@@ registro:", d, x)
linha = open(a.ARQ_LINHA, encoding="utf-8").read(); agora = datetime.now(timezone.utc)
for t, l in (("Negocia Araraquara é prorrogado até 10 de fevereiro", "https://araraquara.sp.gov.br/negocia-araraquara-e-prorrogado-ate-10-de-fevereiro"),
             ("Araraquara deve receber unidade do programa Cozinhalimento", "https://araraquara.sp.gov.br/araraquara-deve-receber-unidade-do-programa-cozinhalimento"),
             ("Confira o abre e fecha da Prefeitura de Araraquara no Ano-Novo", "https://araraquara.sp.gov.br/confira-o-abre-e-fecha-da-prefeitura-de-araraquara-no-ano-novo"),
             ("CAPS II é invadido e tem televisão e torneira furtadas em Araraquara", "https://portalmorada.com.br/caps-ii-e-invadido-e-tem-televisao-e-torneira-furtadas-em-araraquara/")):
    mf = {"link": l, "titulo_original": t, "fonte_nome": "teste", "categoria": "cotidiano", "data_original": agora.isoformat(), "descricao": ""}
    try: r = a.publicar(mf, linha, agora, set())
    except Exception as e: print("@@@ ERRO", type(e).__name__, str(e)[:200]); continue
    o = (f.materia(l) if f.serve(l) else None) or robo.extrair_materia(l)
    print("@@@ ==", t); 
    if isinstance(r, dict): print("@@@ TÍTULO", r["titulo"], "| cópia %.0f%%" % (100 * a.sobreposicao_copia(a.sem_aspas(r["corpo_html"]), o["texto"])), "| foto", r["imagem"][-70:], r["credito_imagem"], "\n@@@ LINHA", r["linha_fina"], "\n@@@ CORPO", re.sub(r"\s+", " ", r["corpo_html"])[:1800])
    else: print("@@@ resultado", r)
    print("@@@ ORIGINAL", re.sub(r"\s+", " ", o["texto"])[:1500])
