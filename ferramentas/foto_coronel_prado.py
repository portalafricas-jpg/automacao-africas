"""Baixa a foto do Coronel Prado do site da Câmara de Araraquara e salva na pasta de fotos dos políticos. Só lê o site e grava a foto."""
import os, re, sys
import requests
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO=os.path.join(RAIZ,"app-an","assets","politicos","coronel-prado.jpg")
PAGINAS=["https://www.camara-arq.sp.gov.br/","https://www.camara-arq.sp.gov.br/vereadores","https://www.camara-arq.sp.gov.br/vereadores/"]
H={"User-Agent":"Mozilla/5.0"}
achados=[]
for p in PAGINAS:
    try:
        r=requests.get(p,headers=H,timeout=30)
        print("@@@ pagina",p,r.status_code,len(r.text))
        if r.status_code!=200: continue
        for m in re.finditer(r"<img[^>]+>",r.text,re.I):
            tag=m.group(0)
            ctx=r.text[max(0,m.start()-400):m.end()+400].lower()
            if "prado" in tag.lower() or "prado" in ctx:
                src=re.search(r'src=["\']([^"\']+)',tag)
                if src: achados.append((p,src.group(1)))
    except Exception as e:
        print("@@@ erro",p,str(e)[:150])
vistos=[]
for p,s in achados:
    if s not in vistos: vistos.append(s)
print("@@@ candidatos:",len(vistos))
for s in vistos[:8]: print("@@@ src:",s)
if not vistos: sys.exit(0)
from urllib.parse import urljoin
url=urljoin("https://www.camara-arq.sp.gov.br/",vistos[0])
img=requests.get(url,headers=H,timeout=30)
print("@@@ baixou",url,img.status_code,len(img.content),img.headers.get("content-type"))
if img.status_code==200 and len(img.content)>5000:
    from PIL import Image
    import io
    im=Image.open(io.BytesIO(img.content)).convert("RGB")
    print("@@@ tamanho",im.size)
    os.makedirs(os.path.dirname(DESTINO),exist_ok=True)
    im.save(DESTINO,"JPEG",quality=92)
    print("@@@ salvo em app-an/assets/politicos/coronel-prado.jpg")
