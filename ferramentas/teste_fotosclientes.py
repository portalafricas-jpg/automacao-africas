"""Folha com os posts recentes de alguns clientes, para escolher imagens da campanha. Só lê."""
import os, sys, io, base64, requests
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
from PIL import Image
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
def manda(nome,im,q):
    b=io.BytesIO(); im.save(b,"JPEG",quality=q); t=base64.b64encode(b.getvalue()).decode()
    for i in range(0,len(t),3000): print(f"@@@IMG {nome} {t[i:i+3000]}")
for u in ("galpaoestofados","unimedararaquara","skinaoconstrucao"):
    d=c.meta("GET",c.IG,{"fields":f"business_discovery.username({u}){{profile_picture_url,media.limit(12){{caption,media_type,media_url,thumbnail_url,permalink,timestamp}}}}"})["business_discovery"]
    W=Image.new("RGB",(4*330,3*420),"white")
    for k,m in enumerate(d["media"]["data"]):
        url=m.get("thumbnail_url") or (m.get("media_url") if m["media_type"]!="VIDEO" else None)
        print("@@@",u,k,m["timestamp"][:10],m["media_type"],m["permalink"],(m.get("caption") or "")[:90].replace("\n"," "))
        if not url: continue
        im=Image.open(io.BytesIO(requests.get(url,timeout=40).content)).convert("RGB"); im.thumbnail((320,410)); W.paste(im,((k%4)*330,(k//4)*420))
    manda(u,W,72)
