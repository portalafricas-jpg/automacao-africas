"""Lê (só leitura) as capacidades do identificador do app na Apple, incluindo Push Notifications."""
import os, time, sys, requests, jwt
from lojas_chave_listar import chave_listar

A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}"}


def ler(c):
    r = requests.get(A + c, headers=H, timeout=120)
    if r.status_code >= 300:
        print("ERRO", c, r.status_code, r.text[:600].replace("\n", " "))
        return None
    return r.json()


b = ler("/bundleIds?filter[identifier]=br.com.araraquaranews.app")
for item in (b or {}).get("data", []):
    print("bundle", item["id"], item["attributes"]["identifier"])
    caps = ler(f"/bundleIds/{item['id']}/bundleIdCapabilities") or {"data": []}
    if not caps["data"]:
        print("  sem capacidades ativadas")
    for c in caps["data"]:
        print("  capacidade:", c["attributes"]["capabilityType"], c["attributes"].get("settings") and "com ajustes")
if not (b or {}).get("data"):
    print("identificador não encontrado")
