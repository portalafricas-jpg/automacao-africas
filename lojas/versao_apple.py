"""Cria a versão 71.0.0 do Araraquara News na App Store (sem enviar para análise)."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
A = "https://api.appstoreconnect.apple.com/v1"
v = requests.get(A + "/apps/6476938050/appStoreVersions?limit=10", headers=h, timeout=30).json()["data"]
print("versões:", [(x["attributes"]["versionString"], x["attributes"]["appStoreState"]) for x in v])
if any(x["attributes"]["versionString"] == "71.0.0" for x in v):
    print("71.0.0 já existe: nada a criar")
else:
    r = requests.post(A + "/appStoreVersions", headers=h, timeout=30, json={"data": {"type": "appStoreVersions",
        "attributes": {"platform": "IOS", "versionString": "71.0.0"},
        "relationships": {"app": {"data": {"type": "apps", "id": "6476938050"}}}}})
    print("criar 71.0.0:", r.status_code, r.text[:300])
