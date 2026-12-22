"""Confere a cidade de um perfil e mostra os posts recentes em folha. Só lê."""
import os, sys, io, re, base64, requests
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
from PIL import Image
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
def manda(nome,im,q):
    b=io.BytesIO(); im.save(b,"JPEG",quality=q); t=base64.b64encode(b.getvalue()).decode()
    for i in range(0,len(t),3000): print(f"@@@IMG {nome} {t[i:i+3000]}")
def posts(u,n=12):
    return c.meta("GET",c.IG,{"fields":f"business_discovery.username({u}){{name,biography,website,followers_count,profile_picture_url,media.limit({n}){{caption,media_type,media_url,thumbnail_url,permalink,timestamp}}}}"})["business_discovery"]
def abre(url): return Image.open(io.BytesIO(requests.get(url,timeout=40).content)).convert("RGB")
x=posts("skinaodaconstrucao_",20)
for m in x["media"]["data"]:
    if "DgxOkU9BOtv" in m["permalink"] or "DhFjKsZhRUo" in m["permalink"]:
        im=abre(m["media_url"]); im.thumbnail((1080,1350)); manda("skinao-"+m["permalink"].rstrip("/").split("/")[-1],im,88)
im=abre(x["profile_picture_url"]); im.thumbnail((240,240)); manda("skinao-logo",im,90)
