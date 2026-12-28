import os, time, requests, jwt
from lojas_chave_listar import chave_listar
A = "https://api.appstoreconnect.apple.com/v1"
APP = "6476938050"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()), "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"}, chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}"}
for info in requests.get(A + f"/apps/{APP}/appInfos", headers=H, timeout=120).json()["data"]:
    print("APPINFO", info["id"], info["attributes"].get("appStoreState"))
    for loc in requests.get(A + f"/appInfos/{info['id']}/appInfoLocalizations", headers=H, timeout=120).json()["data"]:
        print("  LOC", loc["attributes"]["locale"], "subtitle=", loc["attributes"].get("subtitle"))
