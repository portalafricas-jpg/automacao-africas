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
LEGENDA = ("Um homem é preso por tráfico de drogas no Parque São Paulo, em Araraquara.\n\n"
           "Quer saber mais? Digite APP e receba a matéria completa no direct.\n\n@araraquara_news")
LINK_MATERIA = "https://regiaoemdestake.com.br/gcm-trafico-drogas-parque-sao-paulo-araraquara/"

tk, pag, ig, nome = ao_vivo._conta_destino("araraquara")
resultado = ao_vivo.publicar({"formato": "reels", "legenda": LEGENDA}, open(ARQ, "rb").read(), "video/mp4", tk, pag, ig)
print(nome + ": " + resultado)
link = resultado.split()[-1] if resultado.split() else ""
if link.startswith("http"):
    arq = os.path.join(R.PASTA_ESTADO, "posts-redes.json")
    posts = R.ler_json(arq, [])
    posts.append({"titulo": "GCM prende dois suspeitos de tráfico no Parque São Paulo", "link": LINK_MATERIA,
                  "ig_media": "", "ig_link": link, "prioridade": "manual",
                  "publicado_em": R.datetime.now(R.timezone.utc).isoformat()})
    R.salvar_json(arq, posts)
