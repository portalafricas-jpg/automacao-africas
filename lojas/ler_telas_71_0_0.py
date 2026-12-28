"""Só leitura: lista os conjuntos de telas e as telas da versão 71.0.1 (pt-BR)."""
import os, time, requests, jwt, sys
from lojas_chave_listar import chave_listar
APP="6476938050"; A="https://api.appstoreconnect.apple.com/v1"
tok=jwt.encode({"iss":"a7095f27-98a1-4d57-9d36-74e4e3d958ba","iat":int(time.time()),"exp":int(time.time())+900,"aud":"appstoreconnect-v1"},chave_listar(os.environ["ASC_KEY"]),algorithm="ES256",headers={"kid":"TLWVT7GWDT"})
H={"Authorization":f"Bearer {tok}"}
def g(p): 
    r=requests.get(A+p,headers=H,timeout=120); return r.json() if r.status_code<300 else {"erro":r.status_code,"t":r.text[:200]}
vs=g(f"/apps/{APP}/appStoreVersions?limit=20")["data"]
v=next(x for x in vs if x["attributes"]["versionString"]=="71.0.0")
locs=g(f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")["data"]
loc=next(x for x in locs if x["attributes"]["locale"]=="pt-BR")
for s in g(f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]:
    tipo=s["attributes"]["screenshotDisplayType"]
    tels=g(f"/appScreenshotSets/{s['id']}/appScreenshots")
    nomes=[(t["attributes"]["fileName"], t["attributes"].get("assetDeliveryState",{}).get("state")) for t in tels.get("data",[])]
    print(tipo, len(nomes), nomes)
