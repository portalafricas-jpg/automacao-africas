import os, time, requests, jwt
from lojas_chave_listar import chave_listar
A = "https://api.appstoreconnect.apple.com/v1"
APP = "6476938050"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()), "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"}, chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}"}
vs = requests.get(A + f"/apps/{APP}/appStoreVersions?limit=10", headers=H, timeout=120).json()["data"]
v = next(x for x in vs if x["attributes"]["versionString"] == "71.0.1")
print("COPYRIGHT:", v["attributes"].get("copyright"))
for loc in requests.get(A + f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations", headers=H, timeout=120).json()["data"]:
    a = loc["attributes"]
    if a["locale"] == "pt-BR":
        print("KEYWORDS:", a.get("keywords"))
        print("DESCRIPTION_INICIO:", (a.get("description") or "")[:160].replace("\n", " "))
        print("DESCRIPTION_TEM_NOME_TIME:", any(t in (a.get("description") or "") for t in ["Corinthians", "Santos", "Palmeiras"]))
        print("WHATSNEW_INICIO:", (a.get("whatsNew") or "")[:60])
