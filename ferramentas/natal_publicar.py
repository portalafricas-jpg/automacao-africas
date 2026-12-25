"""Publica os banners de Feliz Natal (stories) do Áfricas Play e do Araraquara News: story no Instagram e foto no Facebook."""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
from PIL import Image
import ao_vivo as A
R = A.R
ITENS = [("araraquara", "natal-stories/news-story.png")]  # o Áfricas já foi publicado nesta rodada
for conta, arquivo in ITENS:
    tk, pag, ig, nome = A._conta_destino(conta)
    img = Image.open(os.path.join(RAIZ, arquivo)).convert("RGB")
    fbid, url = A.subir_foto_facebook(img, tk, pag)
    R.publicar_story(url, tk, ig)
    print(nome, "story no Instagram: ok")
    try:
        R.meta("POST", f"{pag}/feed", tk, {"message": "Feliz Natal!", "attached_media": json.dumps([{"media_fbid": fbid}])})
        print(nome, "foto no Facebook: ok")
    except Exception as e:
        print(nome, "Facebook não publicou (limite da Meta):", str(e)[:200])
