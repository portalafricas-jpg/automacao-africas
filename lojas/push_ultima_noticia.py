"""Manda um aviso com a notícia mais recente (feeds do Araraquara News) para todos os celulares inscritos no app, pelo Expo."""
import glob, json, os, sys, time, urllib.request
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf
NS = "ee1d1aec13994bcdb9a7064608bb12b7"

melhor = None
if os.environ.get("INCLUIR_PREVISAO") == "1":
    print("modo: inclui previsão do tempo")
for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "araraquara/feeds/*.xml")):
    for it in ET.parse(f).findall(".//item"):
        try:
            data = parsedate_to_datetime(it.findtext("pubDate"))
        except Exception:
            continue
        if os.environ.get("INCLUIR_PREVISAO") != "1" and (it.findtext("title") or "").lower().startswith("previsão do tempo"):
            continue
        if melhor is None or data > melhor[0]:
            melhor = (data, it.findtext("title"), it.findtext("link"))
if not melhor:
    sys.exit("Nenhuma notícia encontrada nos feeds.")
titulo = melhor[1]
print("Notícia escolhida:", titulo, "|", melhor[2])

cid = cf.conta()
chaves = cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{NS}/keys?prefix=tk:&limit=1000")["result"]
toks = [k["name"][3:] for k in chaves]
print("Celulares inscritos:", len(toks))
if not toks:
    sys.exit("Nenhum celular inscrito.")
corpo = [{"to": t, "title": "Araraquara News", "body": titulo[:180], "sound": "default", "data": {"url": melhor[2]}} for t in toks]
req = urllib.request.Request("https://exp.host/--/api/v2/push/send", data=json.dumps(corpo).encode(),
                             headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "robo-africas"})
r = json.load(urllib.request.urlopen(req, timeout=60))
ids = []
for t in r.get("data", []):
    print("Envio:", t.get("status"), t.get("message", ""), (t.get("details") or {}).get("error", ""))
    if t.get("id"): ids.append(t["id"])
time.sleep(20)
if ids:
    rec = json.load(urllib.request.urlopen(urllib.request.Request("https://exp.host/--/api/v2/push/getReceipts",
            data=json.dumps({"ids": ids}).encode(), headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "robo-africas"}), timeout=60)).get("data", {})
    for i, v in rec.items():
        print("Recibo:", v.get("status"), v.get("message", ""), (v.get("details") or {}).get("error", ""))
