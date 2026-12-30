"""Teste dos avisos do app Araraquara News: lista os celulares inscritos (KV do app, chaves tk:) e manda um aviso de
teste pelo serviço gratuito do Expo; depois lê o recibo para saber se o Google/Apple entregou. Só os 4 primeiros
caracteres finais do endereço do celular aparecem no registro."""
import json, os, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf
NS = "ee1d1aec13994bcdb9a7064608bb12b7"
cid = cf.conta()
chaves = cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{NS}/keys?prefix=tk:&limit=1000")["result"]
toks = [k["name"][3:] for k in chaves]
print("Celulares inscritos nos avisos:", len(toks))
for k in chaves:
    m = k.get("metadata") or {}
    print(" -", "…" + k["name"][-5:-1], "| assuntos:", ",".join(m.get("temas", []) or []) or "-", "| linhas:", len(m.get("linhas", []) or []))
if not toks: sys.exit("Nenhum celular inscrito: o app não entregou o endereço de avisos.")
# Segurança: o teste nunca vai para todos. Sem o final do celular escolhido, só lista.
SUFIXO = os.environ.get("SUFIXO", "").strip()
if not SUFIXO: sys.exit("Só listei os celulares. Para mandar o teste, informe os 4 últimos caracteres do celular escolhido.")
if SUFIXO != "TODOS":
    toks = [t for t in toks if t[-5:-1] == SUFIXO]
    if len(toks) != 1: sys.exit(f"Encontrei {len(toks)} celular(es) com esse final. Preciso de exatamente 1.")
def expo(url, corpo):
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "robo-africas"})
    return json.load(urllib.request.urlopen(req, timeout=30))
LINK = os.environ.get("LINK_TESTE", "").strip()
if LINK:
    TIT = os.environ.get("TITULO_TESTE", "").strip() or "Teste do Urgente: toque aqui para abrir a matéria."
    FOTO = os.environ.get("FOTO_TESTE", "").strip()
    msgs = [dict({"to": t, "title": "Urgente", "body": TIT, "sound": "default", "data": {"tipo": "materia", "id": LINK, "link": LINK}}, **({"richContent": {"image": FOTO}} if FOTO else {})) for t in toks]
else:
    msgs = [{"to": t, "title": "Araraquara News", "body": "Aviso de teste: os avisos do app estão funcionando.", "sound": "default"} for t in toks]
r = expo("https://exp.host/--/api/v2/push/send", msgs)
ids = []
for t in r.get("data", []):
    print("Envio:", t.get("status"), t.get("message", ""), (t.get("details") or {}).get("error", ""))
    if t.get("id"): ids.append(t["id"])
time.sleep(20)
if ids:
    rec = expo("https://exp.host/--/api/v2/push/getReceipts", {"ids": ids}).get("data", {})
    for i, v in rec.items():
        print("Recibo:", v.get("status"), v.get("message", ""), (v.get("details") or {}).get("error", ""))
