"""Mostra os seguidores novos por dia e o alcance do Instagram do AN (números para a venda). Só lê."""
import os, sys, time
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
print("@@@ total", c.meta("GET",c.IG,{"fields":"followers_count,media_count"}))
f=int(time.time()); i=f-29*86400
try:
    d=c.meta("GET",f"{c.IG}/insights",{"metric":"follower_count","period":"day","since":i,"until":f})
    v=[(x["end_time"][:10],x["value"]) for x in d["data"][0]["values"]]; print("@@@ novos por dia",v); print("@@@ media",sum(x[1] for x in v)/max(1,len(v)))
except Exception as e: print("@@@ erro novos",str(e)[:200])
for m in ("reach","views"):
    try: print("@@@",m,c.meta("GET",f"{c.IG}/insights",{"metric":m,"period":"day","metric_type":"total_value","since":i,"until":f})["data"][0].get("total_value"))
    except Exception as e: print("@@@ erro",m,str(e)[:200])
import re, requests
B={"User-Agent":"AraraquaraNewsBot/1.0 (+https://www.araraquaranews.com.br)"}
x=requests.get("https://ecrie20.com.br/araraquara.sp.gov.br/feed.xml",headers=B,timeout=25).content.decode("utf-8","replace")
it=re.findall(r"<item>.*?</item>",x,re.S); print("@@@ itens",len(it))
for t in it[:3]: print("@@@ ITEM",len(t),re.sub(r"\s+"," ",t)[:900])
print("@@@ datas",re.findall(r"<pubDate>(.*?)</pubDate>",x)[:4])
im=list(dict.fromkeys(re.findall(r"https?://[^\s\"'<>]+?\.(?:jpe?g|png|webp)",x,re.I))); print("@@@ imagens",len(im))
for u in im[:2]:
    r=requests.get(u,headers=B,timeout=25); print("@@@ foto",u[:140],r.status_code,len(r.content))
