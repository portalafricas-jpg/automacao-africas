"""Lê (só leitura) a ficha atual do Araraquara News na App Store Connect e imprime o que está preenchido."""
import os, time, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}"}


def ler(c):
    r = requests.get(A + c, headers=H, timeout=120)
    if r.status_code >= 300:
        print("ERRO", c, r.status_code, r.text[:800].replace("\n", " "))
        return None
    return r.json()


def campos(d):
    for k, v in (d or {}).items():
        print(f"  {k}: {v!r}"[:600])


print("== VERSÕES")
vs = ler(f"/apps/{APP}/appStoreVersions?limit=5") or {"data": []}
for v in vs["data"]:
    print(v["id"], v["attributes"].get("versionString"), v["attributes"].get("appStoreState"), v["attributes"].get("platform"))
vid = next((v["id"] for v in vs["data"] if v["attributes"].get("versionString") == "71.0.0"), None)

print("== TEXTOS DA VERSÃO 71.0.0")
if vid:
    for loc in (ler(f"/appStoreVersions/{vid}/appStoreVersionLocalizations") or {"data": []})["data"]:
        print("localização", loc["attributes"].get("locale"), loc["id"])
        campos(loc["attributes"])
        for ss in (ler(f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets") or {"data": []})["data"]:
            n = ler(f"/appScreenshotSets/{ss['id']}/appScreenshots") or {"data": []}
            print("  telas", ss["attributes"].get("screenshotDisplayType"), "quantidade", len(n["data"]))
else:
    print("versão 71.0.0 não encontrada")

print("== INFORMAÇÕES DO APP (nome, subtítulo, privacidade)")
for info in (ler(f"/apps/{APP}/appInfos") or {"data": []})["data"]:
    for loc in (ler(f"/appInfos/{info['id']}/appInfoLocalizations") or {"data": []})["data"]:
        print("localização", loc["attributes"].get("locale"))
        campos(loc["attributes"])

print("== APP")
campos((ler(f"/apps/{APP}") or {"data": {}})["data"]["attributes"])
