"""AdMob: troca o código de autorização pela chave permanente do robô, guarda no cofre da Cloudflare
(espaço "segredos-robo", chave "admob") e testa a leitura: conta, apps e blocos de anúncio."""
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
cf.api("PUT", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/admob",
       json.dumps({"refresh_token": r["refresh_token"], "escopo": r.get("scope")}).encode(), {"Content-Type": "text/plain"})
print("Chave do AdMob guardada no cofre.")
tok = r["access_token"]
def g(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    return json.load(urllib.request.urlopen(req, timeout=30))
resumo = {}
try:
    contas = g("https://admob.googleapis.com/v1/accounts").get("account", [])
    for c in contas:
        nome = c["name"]
        apps = g(f"https://admob.googleapis.com/v1/{nome}/apps").get("apps", [])
        blocos = g(f"https://admob.googleapis.com/v1/{nome}/adUnits").get("adUnits", [])
        resumo[c.get("publisherId", nome)] = {
            "moeda": c.get("currencyCode"), "fuso": c.get("reportingTimeZone"),
            "apps": [{"id": a.get("appId"), "plataforma": a.get("platform"),
                      "nome": (a.get("manualAppInfo") or {}).get("displayName") or (a.get("linkedAppInfo") or {}).get("displayName")} for a in apps],
            "blocos": [{"nome": b.get("displayName"), "id": b.get("adUnitId"), "formato": b.get("adFormat"), "app": b.get("appId")} for b in blocos]}
    print("Teste OK:", json.dumps(resumo, ensure_ascii=False))
except urllib.error.HTTPError as e:
    corpo = e.read().decode()[:300]
    resumo = {"erro": corpo}
    print("Chave guardada, mas a leitura falhou (a API do AdMob precisa estar ativada no projeto robo-africas):", corpo)
os.makedirs("anuncios/estado", exist_ok=True)
json.dump(resumo, open("anuncios/estado/admob.json", "w"), ensure_ascii=False, indent=1)
