"""Só leitura: baixa as telas que estão na App Store (pt-BR) das versões 71.0.0 e 71.0.1.
Grava em lojas/ficha/loja-atual/<versao>/<tamanho>/ com o nome que a Apple deu."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}"}


def g(p):
    r = requests.get(A + p, headers=H, timeout=120)
    return r.json() if r.status_code < 300 else {"erro": r.status_code, "t": r.text[:200]}


vs = g(f"/apps/{APP}/appStoreVersions?limit=20")["data"]
for versao in ["71.0.0", "71.0.1"]:
    v = next(x for x in vs if x["attributes"]["versionString"] == versao)
    locs = g(f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")["data"]
    loc = next(x for x in locs if x["attributes"]["locale"] == "pt-BR")
    for s in g(f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]:
        tipo = s["attributes"]["screenshotDisplayType"]
        pasta = f"lojas/ficha/loja-atual/{versao}/{tipo}"
        os.makedirs(pasta, exist_ok=True)
        telas = g(f"/appScreenshotSets/{s['id']}/appScreenshots").get("data", [])
        for n, t in enumerate(telas, 1):
            a = t["attributes"]["imageAsset"]
            url = a["templateUrl"].replace("{w}", str(a["width"])).replace("{h}", str(a["height"])).replace("{f}", "png")
            r = requests.get(url, timeout=120)
            nome = f"tela{n}_{a['width']}x{a['height']}.png"
            if r.status_code < 300:
                open(os.path.join(pasta, nome), "wb").write(r.content)
                print(versao, tipo, nome, len(r.content))
            else:
                print("ERRO", versao, tipo, n, r.status_code)
