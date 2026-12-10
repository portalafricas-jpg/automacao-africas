"""Araraquara News: troca o código de autorização do Google Drive pela chave permanente do robô e guarda
a chave num cofre da Cloudflare (espaço "segredos-robo", não ligado a nenhuma página). Nada aparece no registro."""
import json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf

codigo = os.environ["CODIGO"].strip()
if "code=" in codigo:
    codigo = urllib.parse.parse_qs(urllib.parse.urlparse(codigo).query).get("code", [""])[0]
dados = urllib.parse.urlencode({"code": codigo, "client_id": os.environ["YT_CLIENT_ID"].strip(),
                                "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
                                "redirect_uri": "https://developers.google.com/oauthplayground",
                                "grant_type": "authorization_code"}).encode()
try:
    r = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=dados, timeout=30))
except urllib.error.HTTPError as e:
    sys.exit("O Google recusou o código: " + e.read().decode()[:200])
if not r.get("refresh_token"):
    sys.exit("O Google não devolveu a chave permanente (refresh_token).")
cid = cf.conta()
ns = next((n["id"] for n in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"] if n["title"] == "segredos-robo"), None)
if not ns:
    ns = cf.api("POST", f"/accounts/{cid}/storage/kv/namespaces", {"title": "segredos-robo"})["result"]["id"]
cf.api("PUT", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/drive-araraquara",
       json.dumps({"refresh_token": r["refresh_token"], "escopo": r.get("scope")}).encode(), {"Content-Type": "text/plain"})
# teste: cria (ou acha) a pasta da biblioteca no Drive
tok = r["access_token"]
def g(metodo, url, corpo=None):
    req = urllib.request.Request(url, data=json.dumps(corpo).encode() if corpo else None, method=metodo,
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))
pasta = g("POST", "https://www.googleapis.com/drive/v3/files", {"name": "Biblioteca Araraquara News", "mimeType": "application/vnd.google-apps.folder"})
g("POST", f"https://www.googleapis.com/drive/v3/files/{pasta['id']}/permissions", {"role": "reader", "type": "anyone"})
json.dump({"biblioteca_drive": pasta["id"]}, open("araraquara/estado/drive.json", "w"))
print("Autorização guardada. Pasta Biblioteca Araraquara News criada:", pasta["id"])
