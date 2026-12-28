"""Devolve o build antigo à versão 71.0.0 (no ar) e põe o build novo na 71.0.1."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
NOVO = "0a3e89c9-154b-41e8-bd80-1f6b2524a964"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
builds = requests.get(A + f"/builds", headers=h, timeout=60,
                      params={"filter[app]": APP, "sort": "-uploadedDate", "limit": 30,
                              "include": "preReleaseVersion"}).json()
pre = {p["id"]: p["attributes"]["version"] for p in builds.get("included", [])}
antigos = []
for b in builds["data"]:
    v = pre.get(b["relationships"]["preReleaseVersion"]["data"]["id"])
    print("BUILD", b["id"], v, b["attributes"]["version"], b["attributes"]["uploadedDate"])
    if v == "71.0.0" and b["id"] != NOVO:
        antigos.append(b)
if not antigos:
    raise SystemExit("build antigo da 71.0.0 não encontrado")
antigo = antigos[0]
print("ANTIGO escolhido", antigo["id"], antigo["attributes"]["version"], antigo["attributes"]["uploadedDate"])
vs = requests.get(A + f"/apps/{APP}/appStoreVersions", headers=h, timeout=60, params={"limit": 20}).json()["data"]
v71_0 = next(x["id"] for x in vs if x["attributes"]["versionString"] == "71.0.0")
v71_1 = next(x["id"] for x in vs if x["attributes"]["versionString"] == "71.0.1")
r1 = requests.patch(A + f"/appStoreVersions/{v71_0}/relationships/build", headers=h, timeout=60,
                    json={"data": {"type": "builds", "id": antigo["id"]}})
print("71.0.0 <- antigo", r1.status_code, r1.text[:200])
r2 = requests.patch(A + f"/appStoreVersions/{v71_1}/relationships/build", headers=h, timeout=60,
                    json={"data": {"type": "builds", "id": NOVO}})
print("71.0.1 <- novo", r2.status_code, r2.text[:200])
