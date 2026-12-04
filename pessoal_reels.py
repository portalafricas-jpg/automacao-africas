"""Publica um Reels nas páginas pessoais do Washington (Instagram @washington_andrade1 e Facebook pessoal).
Uso: python pessoal_reels.py campanhas/<nome>/<dia>/pessoal.json  ({"arquivo": "...mp4", "legenda": "..."})
O vídeo vem do galho midia. Feito para a Expo (03/12/2026), com o "sim" dele na prévia."""
import json, sys
import redes as R
import midia as deposito
import pessoal
import video

cfg = json.load(open(sys.argv[1], encoding="utf-8"))
ctx = pessoal.contexto()
if not ctx:
    raise SystemExit("a chave das páginas pessoais não respondeu")
tk, ig_p = ctx
pag_p = R.meta("GET", "me", tk, {"fields": "id"})["id"]
arq = deposito.arquivo(cfg["arquivo"])
midia, link = video.publicar_instagram(arq, cfg["legenda"], tk, ig_p)
R.log(f"PESSOAL: Reels no Instagram {link}")
try:
    video.publicar_facebook(arq, cfg["legenda"], tk, pag_p)
    R.log("PESSOAL: Reels no Facebook publicado")
except Exception as e:
    R.log(f"PESSOAL: Reels no Facebook falhou: {e}")
