"""Somente leitura: estado das versões do app na App Store e do build anexado a cada uma."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}"}
vs = requests.get(A + f"/apps/{APP}/appStoreVersions", headers=h, timeout=60, params={"limit": 20}).json()["data"]
for v in vs[:4]:
    b = requests.get(A + f"/appStoreVersions/{v['id']}/build", headers=h, timeout=60).json()
    bd = b.get("data") or {}
    print("VERSAO", v["attributes"]["versionString"], v["attributes"]["appStoreState"], "build", bd.get("attributes", {}).get("version"), bd.get("id"))
