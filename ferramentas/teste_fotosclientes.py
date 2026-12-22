"""Lista os últimos posts do Instagram do Araraquara News, para achar repetidos. Só lê (1 consulta)."""
import os, sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
for m in c.meta("GET",f"{c.IG}/media",{"fields":"id,caption,permalink,timestamp,media_type,comments_count,like_count","limit":"60"})["data"]:
    print("@@@",m["timestamp"][5:16],m["media_type"][:8],m["permalink"],m.get("like_count"),m.get("comments_count"),"|",(m.get("caption") or "")[:110].replace("\n"," "))
