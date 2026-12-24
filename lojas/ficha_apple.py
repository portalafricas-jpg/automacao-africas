"""Preenche a ficha da versão 71.0.0 do Araraquara News na App Store (sem enviar para análise).

Lê lojas/ficha/textos.json e as oito telas em lojas/ficha/telas/ (ordem pelo nome).
"""
import os, time, json, glob, hashlib, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
T = json.load(open("lojas/ficha/textos.json", encoding="utf-8"))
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


def atributos(d):
    return {k: v for k, v in d.items()}


# 1. versão 71.0.0 (editável)
versoes = pedir("GET", f"/apps/{APP}/appStoreVersions?limit=20")["data"]
v = next(x for x in versoes if x["attributes"]["versionString"] == T["versao"])
vid = v["id"]
print("versão", T["versao"], v["attributes"]["appStoreState"])

# 2. textos pt-BR da versão
locs = pedir("GET", f"/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]
loc = next((x for x in locs if x["attributes"]["locale"] == "pt-BR"), None)
attrs = {"description": T["descricao"], "keywords": T["palavras_chave"], "promotionalText": T["texto_promocional"]}
if loc:
    pedir("PATCH", f"/appStoreVersionLocalizations/{loc['id']}",
          {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"], "attributes": attrs}})
    lid = loc["id"]
else:
    r = pedir("POST", "/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations",
              "attributes": {"locale": "pt-BR", **attrs},
              "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": vid}}}}})
    lid = r["data"]["id"] if r else None
print("localização pt-BR", lid)

# 3. nome e subtítulo (informações do app)
infos = pedir("GET", f"/apps/{APP}/appInfos")["data"]
info_id = infos[0]["id"]
il = pedir("GET", f"/appInfos/{info_id}/appInfoLocalizations")["data"]
ilo = next((x for x in il if x["attributes"]["locale"] == "pt-BR"), None)
ia = {"name": T["app_nome"], "subtitle": T["subtitulo"], "privacyPolicyUrl": T["privacidade_url"]}
if ilo:
    pedir("PATCH", f"/appInfoLocalizations/{ilo['id']}",
          {"data": {"type": "appInfoLocalizations", "id": ilo["id"], "attributes": ia}})
else:
    pedir("POST", "/appInfoLocalizations", {"data": {"type": "appInfoLocalizations", "attributes": {"locale": "pt-BR", **ia},
          "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info_id}}}}})

# 4. telas do iPhone 6.7" (1290 x 2796)
if lid:
    sets = pedir("GET", f"/appStoreVersionLocalizations/{lid}/appScreenshotSets")["data"]
    s = next((x for x in sets if x["attributes"]["screenshotDisplayType"] == "APP_IPHONE_67"), None)
    if s is None:
        r = pedir("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets",
                  "attributes": {"screenshotDisplayType": "APP_IPHONE_67"},
                  "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": lid}}}}})
        s = r["data"] if r else None
    if s:
        for antiga in pedir("GET", f"/appScreenshotSets/{s['id']}/appScreenshots")["data"]:
            pedir("DELETE", f"/appScreenshots/{antiga['id']}")
        for arq in sorted(glob.glob("lojas/ficha/telas/*.png")):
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
            print("tela enviada", os.path.basename(arq))

print("FALHAS:", len(falhas))
for f in falhas:
    print(" -", f)
sys.exit(1 if falhas else 0)
