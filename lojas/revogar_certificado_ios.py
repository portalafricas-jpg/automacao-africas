"""Revoga o certificado de distribuição iOS mais antigo (o que expira primeiro), para liberar o limite da conta Apple."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}"}
r = requests.get(A + "/certificates", headers=h, timeout=60,
                 params={"filter[certificateType]": "IOS_DISTRIBUTION", "limit": 200})
r.raise_for_status()
certs = sorted(r.json()["data"], key=lambda c: c["attributes"]["expirationDate"])
for c in certs:
    print("certificado", c["id"], c["attributes"]["name"], "expira", c["attributes"]["expirationDate"])
if not certs:
    raise SystemExit("nenhum certificado de distribuição encontrado")
alvo = certs[0]
d = requests.delete(A + f"/certificates/{alvo['id']}", headers=h, timeout=60)
print("revogado", alvo["id"], "status", d.status_code, d.text[:200])
if d.status_code not in (200, 204):
    raise SystemExit(1)
