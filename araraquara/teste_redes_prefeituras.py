"""Teste só de leitura (15/12/2026): o robô consegue baixar VÍDEO (Reels) do Instagram das fontes?
Não publica nada."""
import json, os, subprocess, urllib.parse, urllib.request
TOKEN, IG = os.environ["META_USER_TOKEN"], os.environ["IG_USER_ID"]
for u in ["prefeituradeararaquara", "prefeituradematao", "ferroviariasaf"]:
    campos = f"business_discovery.username({u}){{media.limit(25){{media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,caption}}}}"
    url = f"https://graph.facebook.com/v21.0/{IG}?fields={urllib.parse.quote(campos)}&access_token={urllib.parse.quote(TOKEN)}"
    try:
        dados = json.loads(urllib.request.urlopen(url, timeout=60).read())
    except Exception as e:
        print(f"[@{u}] erro: {e}"); continue
    videos = [m for m in dados["business_discovery"]["media"]["data"] if m.get("media_type") == "VIDEO"]
    print(f"\n[@{u}] {len(videos)} vídeo(s) entre os últimos 25 posts")
    for m in videos[:1]:
        print("   post:", m["timestamp"], m.get("media_product_type"), m["permalink"])
        print("   legenda:", (m.get("caption") or "")[:120].replace("\n", " "))
        if not m.get("media_url"):
            print("   SEM endereço do vídeo (a Meta não entregou)"); continue
        arq = f"/tmp/{u}.mp4"
        try:
            req = urllib.request.Request(m["media_url"], headers={"User-Agent": "Mozilla/5.0"})
            open(arq, "wb").write(urllib.request.urlopen(req, timeout=120).read())
            info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                                   "-of", "compact", arq], capture_output=True, text=True).stdout.strip().replace("\n", " | ")
            print(f"   BAIXADO: {os.path.getsize(arq)//1024} KB | {info}")
        except Exception as e:
            print("   FALHOU ao baixar:", str(e)[:150])
