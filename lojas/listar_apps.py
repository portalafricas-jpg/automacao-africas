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
    extras = ["br.com.app.gpu845709.gpu146be644af879e7c2d30bdf4151f4ef6", "br.com.app.gpu1790768.gpua94bcb5dbc4a88328419089403ed4821", "br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c"]  # HoraBus e Áfricas no Android (só leitura)
    for pk in [a["bundle"] for a in saida["apple"]] + extras:
        r = requests.post(base + pk + "/edits", headers=h, timeout=30)
        if r.status_code == 200:
            eid = r.json()["id"]
            d = requests.get(base + pk + f"/edits/{eid}/details", headers=h, timeout=30).json()
            tr = requests.get(base + pk + f"/edits/{eid}/tracks", headers=h, timeout=30).json()
            li = requests.get(base + pk + f"/edits/{eid}/listings", headers=h, timeout=30).json()
            d["tracks"] = tr.get("tracks")
            d["titulos"] = [(l.get("language"), l.get("title")) for l in li.get("listings", [])]
            vcs = [int(v) for t in tr.get("tracks", []) for r in t.get("releases", []) for v in r.get("versionCodes", [])]
            if vcs:
                g = requests.get(base + pk + f"/generatedApks/{max(vcs)}", headers=h, timeout=30)
                d["assinatura_google"] = {"status": g.status_code, "resposta": g.text[:200]}
            requests.delete(base + pk + f"/edits/{eid}", headers=h, timeout=30)
            saida["google_confere"][pk] = {"existe": True, "detalhes": d}
        else:
            saida["google_confere"][pk] = {"existe": False, "status": r.status_code}
except Exception as e:
    saida["erros"].append(f"google: {e}")

os.makedirs("lojas/estado", exist_ok=True)

# Apple: só leitura das versões do Araraquara News (versão em preparação e build)
try:
    tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                      "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                     chave_apple(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
    h = {"Authorization": f"Bearer {tok}"}
    r = requests.get("https://api.appstoreconnect.apple.com/v1/apps/6476938050/appStoreVersions?limit=10",
                     headers=h, timeout=30)
    r.raise_for_status()
    saida["apple_versoes_an"] = [{"id": v["id"], "versao": v["attributes"].get("versionString"),
                                  "estado": v["attributes"].get("appStoreState")} for v in r.json()["data"]]
    r = requests.get("https://api.appstoreconnect.apple.com/v1/apps/6476938050/builds?limit=5&sort=-uploadedDate",
                     headers=h, timeout=30)
    r.raise_for_status()
    saida["apple_builds_an"] = [{"versao": b["attributes"].get("version"), "estado": b["attributes"].get("processingState"),
                                 "enviado": b["attributes"].get("uploadedDate")} for b in r.json()["data"]]
except Exception as e:
    saida["erros"].append(f"apple_versoes_an: {e}")

json.dump(saida, open("lojas/estado/apps.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(saida, ensure_ascii=False, indent=1))
