"""Mostra o que o robô tira do XML da Prefeitura: texto, fotos e crédito. Só lê."""
import os, sys, re, requests
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import feed_completo as f, robo, json
import xml.etree.ElementTree as ET
its=f._itens(f.FEEDS["araraquara.sp.gov.br"][0]); links=list(dict.fromkeys((i.findtext("link") or "").strip() for i in its))
print("@@@ BRUTO", re.sub(r"\s+"," ",ET.tostring(its[0],encoding="unicode"))[-700:])
vis=set(str(json.load(open(os.path.join(RAIZ,"araraquara","estado","vistos.json")))).split("'"))
for l in links:
    m=f.materia(l); print("@@@", "visto" if l in vis else "NOVO ", l[29:90], "| letras", len(m["texto"]), "| fotos", 1*bool(m["imagem"])+len(m["fotos_corpo"]), "|", m["credito_foto"], "| links", len(m["links_uteis"]))
m=f.materia(links[0]); print("@@@ TEXTO", m["texto"][:500].replace("\n"," // ")); print("@@@ FIM", m["texto"][-300:].replace("\n"," // "))
u=next(f.materia(l)["imagem"] for l in links if f.materia(l)["imagem"])
from PIL import Image; import io
for v in (u,u.replace("/m_","/g_"),u.replace("/m_","/")):
    r=requests.get(v,headers={"User-Agent":robo.NAVEGADORES[0]},timeout=25); t=""
    try: t=Image.open(io.BytesIO(r.content)).size
    except Exception: pass
    print("@@@ FOTO",v[-60:],r.status_code,len(r.content),t)
for casa, (url, nome) in f.FEEDS.items():      # as quatro prefeituras (28/12/2026)
    ls = list(dict.fromkeys((i.findtext("link") or "").strip() for i in f._itens(url)))
    print("@@@ ==", nome, "| itens", len(ls), "| links reconhecidos", sum(f.serve(l) for l in ls))
    for l in ls[:5]:
        m = f.materia(l) if f.serve(l) else None
        print("@@@  ", l[:110], "|", "letras %d fotos %d %s" % (len(m["texto"]), bool(m["imagem"]) + len(m["fotos_corpo"]), m["credito_foto"]) if m else "sem leitura")
