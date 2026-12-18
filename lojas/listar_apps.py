"""Lista os apps da conta WL Andrade nas lojas (só leitura). Grava lojas/estado/apps.json."""
import json, os, time, jwt, requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

saida = {"apple": [], "google_usuarios": [], "erros": []}

def chave_apple(t):
    import base64, re
    t = t.strip().replace("\\n", "\n")
    if "BEGIN" not in t:
        try:
            d = base64.b64decode(t).decode()
            if "BEGIN" in d:
                t = d
        except Exception:
            pass
    if "BEGIN" in t and "\n" not in t.strip():
        corpo = re.sub(r"-----[^-]+-----", "", t).replace(" ", "")
        t = "-----BEGIN PRIVATE KEY-----\n" + corpo + "\n-----END PRIVATE KEY-----\n"
    if "BEGIN" not in t:
        t = "-----BEGIN PRIVATE KEY-----\n" + t.replace(" ", "") + "\n-----END PRIVATE KEY-----\n"
    return t

# Apple: App Store Connect API
try:
    tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                      "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                     chave_apple(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
    r = requests.get("https://api.appstoreconnect.apple.com/v1/apps?limit=200",
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    r.raise_for_status()
    for a in r.json()["data"]:
        saida["apple"].append({"id": a["id"], "nome": a["attributes"].get("name"),
                               "bundle": a["attributes"].get("bundleId")})
except Exception as e:
    saida["erros"].append(f"apple: {e}")

# Google: a API não lista apps; os acessos por app dos usuários mostram os pacotes
try:
    cred = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["PLAY_JSON"]), scopes=["https://www.googleapis.com/auth/androidpublisher"])
    cred.refresh(Request())
    r = requests.get("https://androidpublisher.googleapis.com/androidpublisher/v3/developers/9057758388223315712/users?pageSize=-1",
                     headers={"Authorization": f"Bearer {cred.token}"}, timeout=30)
    if r.status_code != 200:
        raise Exception(f"{r.status_code} {r.text[:300]}")
    pacotes = set()
    for u in r.json().get("users", []):
        for g in u.get("grants", []):
            pacotes.add(g.get("packageName"))
    saida["google_usuarios"] = sorted(p for p in pacotes if p)
except Exception as e:
    saida["erros"].append(f"google: {e}")

# Google: confere se o mesmo identificador da Apple existe na conta (abre e descarta um rascunho, sem mudar nada)
try:
    saida["google_confere"] = {}
    base = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/"
    h = {"Authorization": f"Bearer {cred.token}"}
    for a in saida["apple"]:
        pk = a["bundle"]
        r = requests.post(base + pk + "/edits", headers=h, timeout=30)
        if r.status_code == 200:
            eid = r.json()["id"]
            d = requests.get(base + pk + f"/edits/{eid}/details", headers=h, timeout=30).json()
            requests.delete(base + pk + f"/edits/{eid}", headers=h, timeout=30)
            saida["google_confere"][pk] = {"existe": True, "detalhes": d}
        else:
            saida["google_confere"][pk] = {"existe": False, "status": r.status_code}
except Exception as e:
    saida["erros"].append(f"google: {e}")

os.makedirs("lojas/estado", exist_ok=True)
json.dump(saida, open("lojas/estado/apps.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(saida, ensure_ascii=False, indent=1))
