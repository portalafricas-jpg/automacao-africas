"""Teste só de leitura: confere um perfil do Instagram antes de virar fonte. Não publica nada."""
import json, os, urllib.parse, urllib.request
TOKEN, IG = os.environ["META_USER_TOKEN"], os.environ["IG_USER_ID"]
for u in ["moviecomcinemas", "sescararaquara", "sesisp.araraquara", "sesisp.araraquarabasquete"]:
  campos = f"business_discovery.username({u}){{username,name,biography,followers_count,media.limit(8){{media_type,timestamp,caption}}}}"
  url = f"https://graph.facebook.com/v21.0/{IG}?fields={urllib.parse.quote(campos)}&access_token={urllib.parse.quote(TOKEN)}"
  try:
      b = json.loads(urllib.request.urlopen(url, timeout=60).read())["business_discovery"]
      print(f"[@{u}] {b.get('name')} | {b.get('followers_count')} seguidores | bio: {(b.get('biography') or '')[:200]}")
      for m in b["media"]["data"]:
          print("  ", m["timestamp"], m["media_type"], "|", (m.get("caption") or "")[:90].replace("\n", " "))
  except urllib.error.HTTPError as e:
      print(f"[@{u}] não deu:", e.read()[:300])
