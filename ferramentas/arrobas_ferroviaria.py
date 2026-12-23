"""Lê o Instagram da Ferroviária e das Guerreiras (últimos meses) pela consulta oficial da Meta
e lista os @ marcados nas legendas, com um trecho de contexto de cada um. Só lê, não publica."""
import os, sys, re, time
from collections import defaultdict
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[RAIZ, os.path.join(RAIZ,"araraquara")]
import comentarios as c, comentarios_an as an
c.TOKEN,c.PAGINA,c.IG=an.chave_da_conta()

CONTAS=["ferroviariasaf","grenasguerreiras"]
DIAS=180
LIMITE=time.time()-DIAS*86400
PADRAO=re.compile(r"@([A-Za-z0-9._]{3,30})")
IGNORAR={"ferroviariasaf","grenasguerreiras","tvferroviaria","guerreirastv","araraquara_news"}

def campo(after):
    a=f".after({after})" if after else ""
    return f"business_discovery.username({{conta}}){{username,followers_count,media.limit(50){a}{{caption,timestamp,permalink,media_type}}}}"

for conta in CONTAS:
    print(f"@@@ ==== {conta}")
    marcados=defaultdict(list); total=0; cursor=None; paginas=0
    while paginas<12:
        paginas+=1
        try:
            r=c.meta("GET",c.IG,{"fields":campo(cursor).replace("{conta}",conta)})
        except Exception as e:
            print("@@@ erro:",str(e)[:300]); break
        bd=r.get("business_discovery",{})
        if paginas==1: print("@@@ seguidores:",bd.get("followers_count"),"| usuário:",bd.get("username"))
        midia=bd.get("media",{})
        posts=midia.get("data",[])
        parar=False
        for m in posts:
            ts=time.mktime(time.strptime(m["timestamp"][:19],"%Y-%m-%dT%H:%M:%S"))
            if ts<LIMITE: parar=True; break
            total+=1
            for linha in (m.get("caption") or "").splitlines():
                for h in PADRAO.findall(linha):
                    if h.lower() in IGNORAR: continue
                    if len(marcados[h.lower()])<3: marcados[h.lower()].append(linha.strip()[:110])
                    else: marcados[h.lower()].append(None)
        cursor=midia.get("paging",{}).get("cursors",{}).get("after")
        if parar or not midia.get("paging",{}).get("next") or not cursor: break
    print(f"@@@ posts lidos ({DIAS} dias): {total} em {paginas} página(s)")
    for h,ctx in sorted(marcados.items(), key=lambda kv:-len(kv[1])):
        vezes=len(ctx); exemplo=next((x for x in ctx if x), "")
        print(f"@@@ @{h} | {vezes}x | {exemplo}")
    print(f"@@@ arrobas diferentes: {len(marcados)}")
