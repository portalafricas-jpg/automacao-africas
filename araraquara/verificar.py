"""Araraquara News: trailers no YouTube (API do canal) e teste do site da Moviecom."""
import json, os, re, sys, urllib.parse, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import youtube, robo
tok = youtube.token()
filmes = ["Vingadores: Doutor Destino", "Duna: Parte Três", "Homem-Aranha: Um Novo Dia", "Jogos Vorazes: Amanhecer na Colheita",
          "Enfeitiçadas: Bem-vindos a Hexe", "Noite Ainda Mais Infeliz", "Entrando Numa Grande Fria"]
saida = {}
for f in filmes:
    r = requests.get("https://www.googleapis.com/youtube/v3/search", params={"part": "snippet", "q": f + " trailer oficial dublado",
                     "type": "video", "maxResults": 4, "regionCode": "BR", "relevanceLanguage": "pt"},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30).json()
    saida[f] = [{"id": i["id"]["videoId"], "titulo": i["snippet"]["title"], "canal": i["snippet"]["channelTitle"]} for i in r.get("items", [])]
    print("##", f)
    for v in saida[f]: print("   ", v["id"], "|", v["canal"], "|", v["titulo"][:80])
for u in ["https://moviecom.com.br/cinema/araraquara-jaragua/em-cartaz/", "https://moviecom.com.br/novidades"]:
    try:
        p = robo.baixar(u)
        imgs = list(dict.fromkeys(re.findall(r'(https?://[^"\' ]+\.(?:jpg|jpeg|png|webp))', p)))
        print("SITE", u, len(p), "imagens:", len(imgs)); [print("   ", x) for x in imgs[:12]]
        print("   textos:", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))[:600])
    except Exception as e:
        print("SITE", u, "ERRO", e)
json.dump(saida, open("araraquara/estado/trailers-teste.json", "w"), ensure_ascii=False, indent=1)
