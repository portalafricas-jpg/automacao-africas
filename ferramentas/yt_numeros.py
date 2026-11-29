# Números dos vídeos do YouTube (só leitura): visualizações, curtidas e comentários. Uso: python yt_numeros.py ID1 ID2...
import sys
import requests
sys.path.insert(0, ".")
import youtube
H = {"Authorization": "Bearer " + youtube.token()}
r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H,
                 params={"part": "snippet,statistics", "id": ",".join(sys.argv[1:])}, timeout=30).json()
for v in r.get("items", []):
    s = v["statistics"]
    print(f"NUMEROS | {v['id']} | {v['snippet']['publishedAt'][:16]} | views {s.get('viewCount')} | "
          f"curtidas {s.get('likeCount')} | comentarios {s.get('commentCount')} | {v['snippet']['title'][:60]}")
if "error" in r:
    print("ERRO", r["error"].get("message"))
