# Vigia o canal oficial da Ferroviária no YouTube e registra vídeos novos (só leitura do YouTube).
import json, os, sys
sys.path.insert(0, os.getcwd())
import requests, youtube
CANAL = "araraquara/estado/canal-tvferroviaria.json"
ESTADO = "araraquara/estado/alertas-ferroviaria.json"
G = "https://www.googleapis.com/youtube/v3/"
H = {"Authorization": "Bearer " + youtube.token()}
canal = json.load(open(CANAL, encoding="utf-8"))["channel_id"]
r = requests.get(G + "channels", headers=H, params={"part": "contentDetails", "id": canal}, timeout=30).json()
up = r["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
v = requests.get(G + "playlistItems", headers=H, params={"part": "snippet", "playlistId": up, "maxResults": 10}, timeout=30).json()
itens = [{"id": it["snippet"]["resourceId"]["videoId"], "titulo": it["snippet"]["title"], "publicado": it["snippet"]["publishedAt"]} for it in v.get("items", [])]
if os.path.exists(ESTADO):
    est = json.load(open(ESTADO, encoding="utf-8"))
    vistos = set(est["vistos"])
    novos = [i for i in itens if i["id"] not in vistos]
else:
    # primeira execução: marca o que já existe como visto, sem alertar
    est = {"vistos": [], "alertas": []}
    vistos = set()
    novos = []
    est["vistos"] = [i["id"] for i in itens]
for n in novos:
    est["alertas"].append({"video": n["id"], "titulo": n["titulo"], "publicado": n["publicado"], "link": "https://youtu.be/" + n["id"], "status": "pendente: matéria com vídeo embutido"})
    print("NOVO", n["publicado"][:10], "|", n["titulo"], "| https://youtu.be/" + n["id"])
est["vistos"] = sorted(set(est["vistos"]) | {i["id"] for i in itens})
json.dump(est, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("vídeos novos:", len(novos))
