"""Publica o story de Feliz Natal do Araraquara News no Instagram (a imagem vem do próprio repositório, pelo endereço público)."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import ao_vivo as A
R = A.R
tk, pag, ig, nome = A._conta_destino("araraquara")
url = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/natal-stories/news-story.png"
R.publicar_story(url, tk, ig)
print(nome, "story no Instagram: ok")
