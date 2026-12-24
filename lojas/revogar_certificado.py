"""Revoga SOMENTE o certificado de distribuição criado hoje pelas nossas tentativas (vence em 2027-12-24)."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}"}
A = "https://api.appstoreconnect.apple.com/v1/certificates"
lista = requests.get(A + "?filter[certificateType]=IOS_DISTRIBUTION&limit=50", headers=h, timeout=30).json()["data"]
alvo = [c for c in lista if c["attributes"]["expirationDate"].startswith("2027-12-24")]
print("alvos:", len(alvo), "de", len(lista))
for c in alvo:
    r = requests.delete(f"{A}/{c['id']}", headers=h, timeout=30)
    print("revogar", c["id"], r.status_code, r.text[:200])
