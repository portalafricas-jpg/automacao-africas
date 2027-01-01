"""Lê os canais oficiais dos clubes no YouTube (só leitura): acha o canal, inscritos e os 6 últimos vídeos.
Usa o mesmo acesso do canal do Áfricas (youtube.token()). Não altera nada."""
import requests, youtube
H = {"Authorization": "Bearer " + youtube.token()}
G = "https://www.googleapis.com/youtube/v3/"
BUSCAS = ["TV Ferroviária OFICIAL", "TV Palmeiras", "Corinthians TV", "São Paulo FC oficial", "Santos TV oficial", "Paulistão FPF TV"]
for q in BUSCAS:
    r = requests.get(G + "search", headers=H, params={"part": "snippet", "type": "channel", "q": q, "maxResults": 1}, timeout=30).json()
    if "error" in r or not r.get("items"):
        print("CANAL", q, "-> sem resultado", (r.get("error") or {}).get("message", "")[:120]); continue
    cid = r["items"][0]["id"]["channelId"]
    c = requests.get(G + "channels", headers=H, params={"part": "snippet,statistics,contentDetails", "id": cid}, timeout=30).json()["items"][0]
    sn, st = c["snippet"], c["statistics"]
    print("CANAL", q, "|", sn.get("title"), "|", sn.get("customUrl", "sem @"), "| https://www.youtube.com/channel/" + cid,
          "| inscritos:", st.get("subscriberCount", "oculto"), "| vídeos:", st.get("videoCount"))
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    v = requests.get(G + "playlistItems", headers=H, params={"part": "snippet", "playlistId": up, "maxResults": 6}, timeout=30).json()
    for it in v.get("items", []):
        s = it["snippet"]
        print("   VIDEO", s.get("publishedAt", "")[:10], "|", s.get("title", "")[:90], "| https://youtu.be/" + s["resourceId"]["videoId"])
