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
u="skinaodaconstrucao_"
d=posts(u); print("@@@",d.get("name"),"|",(d.get("biography") or "").replace("\n"," / "),"|",d.get("website"),"|",d.get("followers_count"))
W=Image.new("RGB",(4*330,3*420),"white")
for k,m in enumerate(d["media"]["data"]):
    url=m.get("thumbnail_url") or (m.get("media_url") if m["media_type"]!="VIDEO" else None)
    print("@@@",k,m["timestamp"][:10],m["media_type"],m["permalink"],(m.get("caption") or "")[:260].replace("\n"," "))
    if url: im=abre(url); im.thumbnail((320,410)); W.paste(im,((k%4)*330,(k//4)*420))
manda(u,W,72)
for u,link in (("galpaoestofados","DhLQf2zBKZO"),("galpaoestofados","DhK4YU5Qk2_"),("unimedararaquara","DgpUco5h1Gl"),("unimedararaquara","DgpUZKCBtwD"),("unimedararaquara","DgpUgeThBlX")):
    x=posts(u,30)
    for m in x["media"]["data"]:
        if link in m["permalink"]:
            im=abre(m.get("thumbnail_url") or m["media_url"]); im.thumbnail((1080,1350)); manda(f"{u}-{link}",im,88); print("@@@ ok",link,im.size)
    im=abre(x["profile_picture_url"]); im.thumbnail((240,240)); 
    if link in("DhLQf2zBKZO","DgpUco5h1Gl"): manda(u+"-logo",im,90)
