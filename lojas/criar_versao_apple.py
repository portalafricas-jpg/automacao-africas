"""Cria a versão 71.0.1 na App Store (iOS, sem build) para os campos aparecerem na loja. Confere o resultado."""
import os, time, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
NOVA = "71.0.1"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}

vs = requests.get(A + f"/apps/{APP}/appStoreVersions?limit=10", headers=H, timeout=120).json()["data"]
print("VERSÕES ATUAIS:", [(x["attributes"]["versionString"], x["attributes"]["appStoreState"]) for x in vs])
if any(x["attributes"]["versionString"] == NOVA for x in vs):
    print("CONFERÊNCIA: 71.0.1 já existe")
    sys.exit(0)
r = requests.post(A + "/appStoreVersions", headers=H, timeout=120, json={"data": {
    "type": "appStoreVersions",
    "attributes": {"platform": "IOS", "versionString": NOVA},
    "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
if r.status_code >= 300:
    print("ERRO", r.status_code, r.text[:800].replace("\n", " "))
    sys.exit(1)
print("CONFERÊNCIA: versão", NOVA, "criada, estado", r.json()["data"]["attributes"].get("appStoreState"))
