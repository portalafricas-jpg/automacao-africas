"""Anexa o build novo (71.0.1) à versão 71.0.1 e envia para análise. Não mexe na 71.0.0 (no ar)."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
NOVO = "5f8aff70-3e68-434a-b7f6-d65628ed71f9"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
b = requests.get(A + f"/builds/{NOVO}", headers=h, timeout=60).json()["data"]
print("BUILD", b["attributes"]["processingState"], b["attributes"]["version"])
vs = requests.get(A + f"/apps/{APP}/appStoreVersions", headers=h, timeout=60, params={"limit": 20}).json()["data"]
v = next(x for x in vs if x["attributes"]["versionString"] == "71.0.1")
print("VERSAO 71.0.1", v["id"], v["attributes"]["appStoreState"])
r = requests.patch(A + f"/appStoreVersions/{v['id']}/relationships/build", headers=h, timeout=60,
                   json={"data": {"type": "builds", "id": NOVO}})
print("anexar", r.status_code, r.text[:200])
if r.status_code >= 300:
    raise SystemExit(1)
s = requests.post(A + "/reviewSubmissions", headers=h, timeout=60, json={"data": {"type": "reviewSubmissions",
    "attributes": {"platform": "IOS"}, "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})
print("envio criado", s.status_code, s.text[:200])
if s.status_code >= 300:
    raise SystemExit(1)
sid = s.json()["data"]["id"]
i = requests.post(A + "/reviewSubmissionItems", headers=h, timeout=60, json={"data": {"type": "reviewSubmissionItems",
    "relationships": {"reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sid}},
                      "appStoreVersion": {"data": {"type": "appStoreVersions", "id": v["id"]}}}}})
print("item", i.status_code, i.text[:200])
if i.status_code >= 300:
    raise SystemExit(1)
f = requests.patch(A + f"/reviewSubmissions/{sid}", headers=h, timeout=60, json={"data": {"type": "reviewSubmissions",
    "id": sid, "attributes": {"submitted": True}}})
print("ENVIADO 71.0.1", f.status_code, f.text[:200])
