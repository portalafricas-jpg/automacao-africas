# Publica um Reels do Araraquara News (vídeo narrado no padrão "Reels do AN", 23/12/2026).
# Usa o mesmo caminho do ao_vivo.py: Instagram e Facebook da conta "araraquara".
# Entrada: saida/reels.mp4 (branch reels-an-saida), legenda fixa abaixo.
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "araraquara"))
import ao_vivo
import redes as R

ARQ = os.path.join(RAIZ, "saida", "saida", "reels.mp4")
LEGENDA = ("Um homem é detido por furto de placas de bronze no Cemitério São Bento, em Araraquara.\n\n"
           "Quer saber mais? Digite APP e receba a matéria completa no direct.\n\n@araraquara_news")
LINK_MATERIA = "https://jornalimparcial.com.br/2026/12/23/homem-e-detido-furtando-placas-de-bronze-no-cemiterio-sao-bento-2/"

import video
CAPA_URL = os.environ.get("CAPA_URL", "")  # capa publicada na branch de saída (imagem da grade)
tk, pag, ig, nome = ao_vivo._conta_destino("araraquara")
try:
    midia, link = video.publicar_instagram(ARQ, LEGENDA, tk, ig, capa_url=CAPA_URL or None)
except Exception as e:
    print("Com capa falhou (" + str(e)[:160] + "). Tentando sem capa.")
    midia, link = video.publicar_instagram(ARQ, LEGENDA, tk, ig)
try:
    video.publicar_facebook(ARQ, LEGENDA, tk, pag)
except Exception as e:
    print("Facebook falhou:", e)
print(nome + ": Reels publicado " + link)
if link.startswith("http"):
    arq = os.path.join(R.PASTA_ESTADO, "posts-redes.json")
    posts = R.ler_json(arq, [])
    posts.append({"titulo": "Homem é detido furtando placas de bronze em Araraquara", "link": LINK_MATERIA,
                  "ig_media": "", "ig_link": link, "prioridade": "manual",
                  "publicado_em": R.datetime.now(R.timezone.utc).isoformat()})
    R.salvar_json(arq, posts)
