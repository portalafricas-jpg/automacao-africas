"""Envia só as telas (6.7", 6.5" e iPad) para a versão 71.0.1 do Araraquara News, em preparação. Não mexe em textos."""
import os, time, glob, hashlib, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
VERSAO = "71.0.1"
# (tipo de tela na Apple, pasta com as cinco telas)
CONJUNTOS = [
    ("APP_IPHONE_67", "lojas/ficha/telas"),
    ("APP_IPHONE_65", "lojas/ficha/telas65"),
    ("APP_IPAD_PRO_3GEN_129", "lojas/ficha/telasipad"),
]
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
falhas = []


def pedir(m, caminho, corpo=None):
    r = requests.request(m, A + caminho, headers=H, json=corpo, timeout=120)
    if r.status_code >= 300:
        falhas.append(f"{m} {caminho}: {r.status_code} {r.text[:300]}")
        print("ERRO", m, caminho, r.status_code, r.text[:300])
        return None
    return r.json() if r.text else {}


versoes = pedir("GET", f"/apps/{APP}/appStoreVersions?limit=20")["data"]
v = next(x for x in versoes if x["attributes"]["versionString"] == VERSAO)
print("versão", VERSAO, v["attributes"]["appStoreState"])
locs = pedir("GET", f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")["data"]
loc = next(x for x in locs if x["attributes"]["locale"] == "pt-BR")
lid = loc["id"]
sets = pedir("GET", f"/appStoreVersionLocalizations/{lid}/appScreenshotSets")["data"]

CONJUNTOS = [("APP_IPHONE_55", "lojas/ficha/telas55"), ("APP_IPAD_PRO_129", "lojas/ficha/telasipad")] if os.environ.get("SO_TIPOS") == "substituir_antigas" else CONJUNTOS
if os.environ.get("SO_IPAD"):
    CONJUNTOS = [c for c in CONJUNTOS if c[0] == "APP_IPAD_PRO_3GEN_129"]
for tipo, pasta in CONJUNTOS:
    s = next((x for x in sets if x["attributes"]["screenshotDisplayType"] == tipo), None)
    if s is None:
        r = pedir("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets",
                  "attributes": {"screenshotDisplayType": tipo},
                  "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": lid}}}}})
        s = r["data"] if r else None
    if not s:
        continue
    print("conjunto", tipo)
    for antiga in pedir("GET", f"/appScreenshotSets/{s['id']}/appScreenshots")["data"]:
        pedir("DELETE", f"/appScreenshots/{antiga['id']}")
    for arq in sorted(glob.glob(f"{pasta}/*.png")):
        dados = open(arq, "rb").read()
        r = pedir("POST", "/appScreenshots", {"data": {"type": "appScreenshots",
                  "attributes": {"fileName": os.path.basename(arq), "fileSize": len(dados)},
                  "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": s["id"]}}}}})
        if not r:
            continue
        sid = r["data"]["id"]
        for op in r["data"]["attributes"]["uploadOperations"]:
            cab = {c["name"]: c["value"] for c in op.get("requestHeaders", [])}
            parte = dados[op["offset"]:op["offset"] + op["length"]]
            up = requests.request(op["method"], op["url"], headers=cab, data=parte, timeout=300)
            if up.status_code >= 300:
                falhas.append(f"upload {arq}: {up.status_code}")
        pedir("PATCH", f"/appScreenshots/{sid}", {"data": {"type": "appScreenshots", "id": sid,
              "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(dados).hexdigest()}}})
        print("tela enviada", tipo, os.path.basename(arq))
print("FALHAS:", len(falhas))
for f in falhas:
    print(" -", f)
sys.exit(1 if falhas else 0)
