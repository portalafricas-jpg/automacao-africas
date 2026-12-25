"""Publica o post de Feliz Natal (feed, 1080x1080) no Instagram do Áfricas Play e do Araraquara News, pelo endereço público da imagem."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import ao_vivo as A
R = A.R
ITENS = [("africas", "africas-feed.png"), ("araraquara", "news-feed.png")]
for conta, arq in ITENS:
    tk, pag, ig, nome = A._conta_destino(conta)
    url = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/natal-stories/" + arq
    c = R.meta("POST", f"{ig}/media", tk, {"image_url": url, "caption": "Feliz Natal!"})["id"]
    R.esperar_container(c, tk)
    midia = R.meta("POST", f"{ig}/media_publish", tk, {"creation_id": c})["id"]
    print(nome, "post no Instagram: ok", midia)
