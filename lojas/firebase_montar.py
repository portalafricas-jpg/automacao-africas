"""Firebase do app Araraquara News (Android), feito uma vez e seguro para repetir:
1) troca o código de autorização pela chave permanente (guardada no cofre da Cloudflare, segredos-robo/firebase);
2) liga as APIs e o Firebase (plano gratuito) no projeto Google robo-africas;
3) cria o app Android com o identificador atual da loja (não muda a ficha);
4) guarda o google-services.json no cofre (segredos-robo/google-services-an), fora do repositório público;
5) cria a conta de serviço "expo-avisos" com o papel de enviar avisos (FCM) e guarda a chave dela no cofre
   (segredos-robo/fcm-expo), para depois ser ligada ao projeto EAS. Nada de chave aparece no registro."""
import json, os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf

PROJ = "robo-africas"
PACOTE = "br.com.app.gpu1790768.gpua94bcb5dbc4a88328419089403ed4821"
NOME = "Araraquara News"
SA = "expo-avisos"

cid = cf.conta()
ns = next((n["id"] for n in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"]
           if n["title"] == "segredos-robo"), None)
if not ns:
    ns = cf.api("POST", f"/accounts/{cid}/storage/kv/namespaces", {"title": "segredos-robo"})["result"]["id"]
def kv_put(chave, texto):
    cf.api("PUT", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{chave}", texto.encode(), {"Content-Type": "text/plain"})
def kv_get(chave):
    try:
        return cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{chave}", cru=True).decode()
    except Exception:
        return None

def token_google(dados):
    try:
        return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token",
                                                data=urllib.parse.urlencode(dados).encode(), timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit("O Google recusou a autorização: " + e.read().decode()[:200])

base = {"client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip()}
codigo = (os.environ.get("CODIGO") or "").strip()
if codigo:
    if "code=" in codigo:
        codigo = urllib.parse.parse_qs(urllib.parse.urlparse(codigo).query).get("code", [""])[0]
    r = token_google({**base, "code": codigo, "redirect_uri": "https://developers.google.com/oauthplayground",
                      "grant_type": "authorization_code"})
    if not r.get("refresh_token"):
        sys.exit("O Google não devolveu a chave permanente (refresh_token).")
    kv_put("firebase", json.dumps({"refresh_token": r["refresh_token"], "escopo": r.get("scope")}))
    print("Autorização guardada no cofre.")
    tok = r["access_token"]
else:
    guardado = kv_get("firebase")
    if not guardado:
        sys.exit("Sem autorização no cofre: rode primeiro o link (app-an-firebase-link.yml).")
    tok = token_google({**base, "refresh_token": json.loads(guardado)["refresh_token"], "grant_type": "refresh_token"})["access_token"]

def g(metodo, url, corpo=None, tolera=()):
    req = urllib.request.Request(url, method=metodo, data=None if corpo is None else json.dumps(corpo).encode(),
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            b = resp.read()
            return json.loads(b or b"{}")
    except urllib.error.HTTPError as e:
        b = e.read().decode()
        if e.code in tolera:
            return {"_erro": e.code, "_corpo": b}
        sys.exit(f"Falhou {metodo} {url.split('?')[0]}: {e.code} {b[:400]}")

def espera(op, servico):
    raiz = {"serviceusage.googleapis.com": "https://serviceusage.googleapis.com/v1/",
            "firebase.googleapis.com": "https://firebase.googleapis.com/v1beta1/"}[servico]
    for _ in range(40):
        if op.get("done") or not op.get("name") or "DONE_OPERATION" in op.get("name", ""):
            if op.get("error"):
                sys.exit("Operação falhou: " + json.dumps(op["error"])[:300])
            return op
        time.sleep(5)
        op = g("GET", raiz + op["name"])
    sys.exit("Operação demorou demais: " + str(op.get("name")))

# 1a) projeto do cliente de autorização (onde a cota é contada): liga o Resource Manager lá
QUOTA = "437675562748"
r0 = g("POST", f"https://serviceusage.googleapis.com/v1/projects/{QUOTA}/services:batchEnable",
       {"serviceIds": ["cloudresourcemanager.googleapis.com"]}, tolera=(403, 400))
print("Liga Resource Manager no projeto", QUOTA, ":", "ok" if "_erro" not in r0 else r0["_corpo"][:300])
if "_erro" not in r0:
    espera(r0, "serviceusage.googleapis.com"); time.sleep(20)
info = g("GET", f"https://cloudresourcemanager.googleapis.com/v1/projects/{QUOTA}", tolera=(403, 404))
print("Projeto do cliente:", info.get("projectId"), info.get("name"), info.get("_corpo", "")[:200])

# 1b) descobre o identificador real do projeto (o nome pode ser diferente do ID)
lista = g("GET", "https://cloudresourcemanager.googleapis.com/v1/projects?pageSize=200", tolera=(403,))
projs = lista.get("projects", [])
print("Projetos que essa conta enxerga:", [(x["projectId"], x.get("name")) for x in projs] or lista.get("_corpo", "")[:300])
achado = next((x["projectId"] for x in projs if x["projectId"] == PROJ), None) or \
         next((x["projectId"] for x in projs if (x.get("name") or "").lower() == PROJ), None)
if not achado:
    sys.exit(f"Essa conta não enxerga o projeto {PROJ}: a autorização veio de outra conta do Google.")
PROJ = achado
print("Projeto:", PROJ)

# 2) APIs e Firebase
apis = ["firebase.googleapis.com", "fcm.googleapis.com", "iam.googleapis.com", "cloudresourcemanager.googleapis.com",
        "firebaseinstallations.googleapis.com"]
op = g("POST", f"https://serviceusage.googleapis.com/v1/projects/{PROJ}/services:batchEnable", {"serviceIds": apis})
espera(op, "serviceusage.googleapis.com")
print("APIs ligadas:", ", ".join(apis))
proj = g("GET", f"https://firebase.googleapis.com/v1beta1/projects/{PROJ}", tolera=(403, 404))
if "_erro" in proj:
    op = g("POST", f"https://firebase.googleapis.com/v1beta1/projects/{PROJ}:addFirebase", {})
    espera(op, "firebase.googleapis.com")
    print("Firebase ligado no projeto", PROJ)
else:
    print("Firebase já estava ligado no projeto", PROJ)

# 3) app Android
apps = g("GET", f"https://firebase.googleapis.com/v1beta1/projects/{PROJ}/androidApps?pageSize=100").get("apps", [])
app = next((a for a in apps if a.get("packageName") == PACOTE), None)
if not app:
    op = g("POST", f"https://firebase.googleapis.com/v1beta1/projects/{PROJ}/androidApps",
           {"packageName": PACOTE, "displayName": NOME})
    app = espera(op, "firebase.googleapis.com").get("response", {})
    print("App Android criado no Firebase.")
else:
    print("App Android já existia no Firebase.")
app_id = app.get("appId")

# 4) google-services.json
cfg = g("GET", f"https://firebase.googleapis.com/v1beta1/projects/{PROJ}/androidApps/{app_id}/config")
import base64
gs = base64.b64decode(cfg["configFileContents"]).decode()
assert PACOTE in gs, "google-services.json sem o pacote do app"
kv_put("google-services-an", gs)
print("google-services.json guardado no cofre.")

# 5) conta de serviço dos avisos (FCM V1) e chave
email = f"{SA}@{PROJ}.iam.gserviceaccount.com"
sa = g("GET", f"https://iam.googleapis.com/v1/projects/{PROJ}/serviceAccounts/{email}", tolera=(404,))
if "_erro" in sa:
    g("POST", f"https://iam.googleapis.com/v1/projects/{PROJ}/serviceAccounts",
      {"accountId": SA, "serviceAccount": {"displayName": "Avisos do app (Expo/FCM)"}})
    print("Conta de serviço criada:", email)
    time.sleep(10)
pol = g("POST", f"https://cloudresourcemanager.googleapis.com/v1/projects/{PROJ}:getIamPolicy", {})
papel, membro = "roles/firebasecloudmessaging.admin", f"serviceAccount:{email}"
b = next((x for x in pol.setdefault("bindings", []) if x["role"] == papel), None)
if not b or membro not in b["members"]:
    if b: b["members"].append(membro)
    else: pol["bindings"].append({"role": papel, "members": [membro]})
    g("POST", f"https://cloudresourcemanager.googleapis.com/v1/projects/{PROJ}:setIamPolicy", {"policy": pol})
    print("Papel de enviar avisos dado à conta de serviço.")
if not kv_get("fcm-expo"):
    k = g("POST", f"https://iam.googleapis.com/v1/projects/{PROJ}/serviceAccounts/{email}/keys", {})
    kv_put("fcm-expo", base64.b64decode(k["privateKeyData"]).decode())
    print("Chave dos avisos (FCM V1) guardada no cofre.")
else:
    print("Chave dos avisos já estava no cofre.")
os.makedirs("lojas/estado", exist_ok=True)
json.dump({"projeto": PROJ, "app_android": app_id, "pacote": PACOTE, "conta_avisos": email,
           "cofre": ["segredos-robo/firebase", "segredos-robo/google-services-an", "segredos-robo/fcm-expo"],
           "feito": time.strftime("%Y-%m-%d %H:%M")}, open("lojas/estado/firebase.json", "w"), ensure_ascii=False, indent=1)
print("Pronto.")
