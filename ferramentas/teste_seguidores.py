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
