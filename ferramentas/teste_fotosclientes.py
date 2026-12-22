"""Confere se cada perfil do rodízio é mesmo da cidade (biografia, site e endereço nas legendas). Só lê."""
import os, sys, json, re
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()
lista=[x["usuario"] for x in json.load(open(os.path.join(RAIZ,"araraquara","clientes.json"),encoding="utf-8"))["clientes"]]
for u in lista+["skinao","skinaodaconstrucao","skinao.construcao","skinaoararaquara","skinaodaconstrucaoararaquara","skinao_construcao","skinaomateriais","skinaomateriaisparaconstrucao"]:
    try: d=c.meta("GET",c.IG,{"fields":f"business_discovery.username({u}){{name,biography,website,followers_count,media.limit(25){{caption}}}}"})["business_discovery"]
    except Exception as e: print("@@@",u,"NAO ACHOU",str(e)[:60]); continue
    t=" ".join((m.get("caption") or "") for m in d.get("media",{}).get("data",[]))
    print("@@@",u,"|",d.get("name"),"|",(d.get("biography") or "").replace("\n"," / "),"|",d.get("website"),"|",d.get("followers_count"),"| cita Araraquara",len(re.findall("araraquara",t,re.I)),"| Gonçalo",len(re.findall("gon[cç]alo",t,re.I)),"| ddd16",len(re.findall(r"\(?\b16\)?\s?9?\d{4}",t)),"ddd21",len(re.findall(r"\(?\b21\)?\s?9?\d{4}",t)),"|",[x.replace("\n"," ")[:110] for x in re.findall(r"(?:Avenida|Av\.|Rua|R\.)[^\n]{5,110}",t)][:2])
