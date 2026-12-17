"""Liga a chave de avisos do Firebase (FCM V1, guardada no cofre da Cloudflare: segredos-robo/fcm-expo) ao projeto
EAS do Araraquara News, pela API do Expo (EXPO_TOKEN no cofre do GitHub). Seguro para repetir. Nada de chave no registro."""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf

PROJETO = "85760441-331b-4be1-9a00-df880a491612"
PACOTE = "br.com.app.gpu1790768.gpua94bcb5dbc4a88328419089403ed4821"
TOKEN = os.environ["EXPO_TOKEN"].strip()

def gql(q, v=None):
    req = urllib.request.Request("https://api.expo.dev/graphql", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "eas-cli/16 robo-africas"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        sys.exit(f"Expo recusou: {e.code} {e.read().decode()[:300]}")
    if r.get("errors"):
        sys.exit("Erro na API do Expo: " + json.dumps(r["errors"], ensure_ascii=False)[:500])
    return r["data"]

eu = gql("{ meActor { __typename ... on User { username } ... on Robot { firstName } accounts { id name } } }")["meActor"]
conta = next((a for a in eu["accounts"] if a["name"] == "africasplay"), None)
if not conta:
    sys.exit("O token não dá acesso à conta africasplay.")
print("Token OK; conta africasplay.")
app = gql("""query($id:String!,$p:String!){ app { byId(appId:$id){ fullName
  androidAppCredentials(filter:{applicationIdentifier:$p}){ id googleServiceAccountKeyForFcmV1{ id } } } } }""",
          {"id": PROJETO, "p": PACOTE})["app"]["byId"]
print("Projeto:", app["fullName"])
creds = app["androidAppCredentials"]
if creds and creds[0].get("googleServiceAccountKeyForFcmV1"):
    print("A chave de avisos já estava ligada ao projeto."); sys.exit(0)

cid = cf.conta()
ns = next(n["id"] for n in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"] if n["title"] == "segredos-robo")
chave = json.loads(cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/fcm-expo", cru=True).decode())
k = gql("""mutation($c:ID!,$j:JSONObject!){ googleServiceAccountKey { createGoogleServiceAccountKey(
  googleServiceAccountKeyInput:{jsonKey:$j}, accountId:$c){ id } } }""", {"c": conta["id"], "j": chave})
kid = k["googleServiceAccountKey"]["createGoogleServiceAccountKey"]["id"]
print("Chave de avisos enviada ao Expo.")
if creds:
    gql("""mutation($i:ID!,$k:ID!){ androidAppCredentials { setGoogleServiceAccountKeyForFcmV1(id:$i, googleServiceAccountKeyId:$k){ id } } }""",
        {"i": creds[0]["id"], "k": kid})
else:
    gql("""mutation($a:ID!,$p:String!,$k:ID!){ androidAppCredentials { createAndroidAppCredentials(
      androidAppCredentialsInput:{googleServiceAccountKeyForFcmV1Id:$k}, appId:$a, applicationIdentifier:$p){ id } } }""",
        {"a": PROJETO, "p": PACOTE, "k": kid})
fim = gql("""query($id:String!,$p:String!){ app { byId(appId:$id){ androidAppCredentials(filter:{applicationIdentifier:$p}){
  googleServiceAccountKeyForFcmV1{ id clientEmail } } } } }""", {"id": PROJETO, "p": PACOTE})
print("Conferido:", fim["app"]["byId"]["androidAppCredentials"][0]["googleServiceAccountKeyForFcmV1"]["clientEmail"])
