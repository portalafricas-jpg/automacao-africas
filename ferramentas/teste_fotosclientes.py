"""Acha posts do Instagram do Araraquara News que não saíram do nosso robô e mostra a legenda inteira. Só lê."""
import os, sys, json
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
nossos=json.load(open(os.path.join(RAIZ,"araraquara","estado","redes-an.json")))["posts_ig"]
n=0
for m in c.meta("GET",f"{c.IG}/media",{"fields":"id,caption,permalink,timestamp,media_type,media_product_type,username,owner,media_url","limit":"90"})["data"]:
    if m["id"] in nossos: continue
    n+=1
    print("@@@",m["timestamp"][5:19],m["id"],m["media_type"],m["permalink"],(m.get("media_url") or "")[-40:],"|",json.dumps((m.get("caption") or "")[:1500 if n<4 else 160],ensure_ascii=False))
print("@@@ fora do robô:",n)
for ed in ("published_posts","feed"):
    try:
        for p in c.meta("GET",f"{c.PAGINA}/{ed}",{"fields":"id,message,created_time,application,from,status_type","limit":"12"})["data"]: print("@@@ FB",ed,p["created_time"][5:16],p.get("application"),p.get("status_type"),(p.get("message") or "")[:70].replace("\n"," "))
        break
    except Exception as e: print("@@@ FB erro",ed,str(e)[:150])
try:
    for a in c.meta("GET",f"{c.PAGINA}/subscribed_apps",{})["data"]: print("@@@ APP",a.get("name"),a.get("id"))
except Exception as e: print("@@@ apps erro",str(e)[:150])
