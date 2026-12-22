"""Mede as operações do KV da Cloudflare por espaço e tipo (últimas 48h). Só leitura."""
import json, os, urllib.request, datetime as dt
T = os.environ["CLOUDFLARE_API_TOKEN"]; H = {"Authorization": "Bearer " + T, "Content-Type": "application/json"}
def req(url, data=None):
    r = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=H)
    return json.load(urllib.request.urlopen(r))
conta = req("https://api.cloudflare.com/client/v4/accounts")["result"][0]["id"]
nomes = {n["id"]: n["title"] for n in req(f"https://api.cloudflare.com/client/v4/accounts/{conta}/storage/kv/namespaces?per_page=100")["result"]}
fim = dt.datetime.utcnow().replace(microsecond=0); ini = fim - dt.timedelta(hours=48)
q = """query($a:String!,$i:Time!,$f:Time!){viewer{accounts(filter:{accountTag:$a}){
kvOperationsAdaptiveGroups(limit:1000,filter:{datetime_geq:$i,datetime_leq:$f}){sum{requests} dimensions{namespaceId actionType date}}}}}"""
r = req("https://api.cloudflare.com/client/v4/graphql", {"query": q, "variables": {"a": conta, "i": ini.isoformat()+"Z", "f": fim.isoformat()+"Z"}})
out = {"medido": fim.isoformat()+"Z", "erros": r.get("errors"), "linhas": []}
try:
    for g in r["data"]["viewer"]["accounts"][0]["kvOperationsAdaptiveGroups"]:
        d = g["dimensions"]; out["linhas"].append([d["date"], nomes.get(d["namespaceId"], d["namespaceId"]), d["actionType"], g["sum"]["requests"]])
except Exception as e: out["falha"] = str(e)
out["linhas"].sort()
q2 = """query($a:String!,$i:Time!,$f:Time!){viewer{accounts(filter:{accountTag:$a}){
kvOperationsAdaptiveGroups(limit:2000,filter:{datetime_geq:$i,datetime_leq:$f,actionType_in:["list","write","delete"]}){sum{requests} dimensions{namespaceId actionType datetimeMinute}}}}}"""
r2 = req("https://api.cloudflare.com/client/v4/graphql", {"query": q2, "variables": {"a": conta, "i": (fim - dt.timedelta(hours=4)).isoformat()+"Z", "f": fim.isoformat()+"Z"}})
try:
    out["minutos"] = sorted([g["dimensions"]["datetimeMinute"][11:16], nomes.get(g["dimensions"]["namespaceId"], "?"), g["dimensions"]["actionType"], g["sum"]["requests"]] for g in r2["data"]["viewer"]["accounts"][0]["kvOperationsAdaptiveGroups"])
except Exception as e: out["falha_minutos"] = str(e) + str(r2.get("errors"))
os.makedirs("estado", exist_ok=True); json.dump(out, open("estado/kv-uso.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
