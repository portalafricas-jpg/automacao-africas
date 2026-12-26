"""Fase 2 dos trailers de streaming (aprovada por Washington em 17/12/2026).

Lê os vídeos novos dos canais oficiais confirmados (araraquara/streaming-canais.json, campo "oficial") pela API do
YouTube (poucas unidades da cota; sem API do Claude, sem e-mail). Filtro: só trailer, teaser e anúncio de estreia ou
temporada; fora bastidores, entrevistas, cenas, clipes, Shorts (menos de 60 segundos) e versão repetida (dublado e
legendado do mesmo título fica só um). Resultado em app-an/public/trailers.json: os 30 mais novos, e cada um fica
3 dias no topo do box de Cultura do app (campo topo_ate). O vídeo toca pelo player do YouTube, nunca é baixado.
"""
import json
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone

import requests

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import youtube  # noqa: E402

CANAIS = os.path.join(RAIZ, "araraquara", "streaming-canais.json")
SAIDA = os.path.join(RAIZ, "app-an", "public", "trailers.json")
API = "https://www.googleapis.com/youtube/v3/"
ENTRA = re.compile(r"trailer|teaser", re.I)  # só vídeo que se apresenta como trailer ou teaser
SAI = re.compile(r"bastidor|making.?of|entrevista|cena |cena:|clipe|clip |#shorts|react|podcast|resumo|recap|ao vivo|live|"
                 r"trilha|karaok|lyric|letra|reação|reacao|elenco fala|comercial|assine|planos|preço|preco|assista|\?|nfl|nba|futebol", re.I)
DIAS_NO_TOPO = 3


# Trailer de estúdio não diz o canal do stream: procura o nome do serviço no título e na descrição do vídeo.
SERVICOS = [("Netflix", "Netflix Brasil"), ("Disney+", "Disney+ Brasil"), ("Disney Plus", "Disney+ Brasil"), ("Prime Video", "Prime Video Brasil"),
            ("Amazon Prime", "Prime Video Brasil"), ("Max", "Max Brasil"), ("Globoplay", "Globoplay"), ("Apple TV", "Apple TV Brasil"),
            ("Paramount+", "Paramount+ Brasil")]
def plataforma_do_texto(texto):
    for chave, nome in SERVICOS:
        if re.search(r"(?<![A-Za-zÀ-ú])" + re.escape(chave) + r"(?![A-Za-zÀ-ú])", texto, re.I):
            return nome
    return ""

def chave(titulo):
    t = unicodedata.normalize("NFD", titulo.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = re.split(r"\s[|l]\s|\btrailer\b|\bteaser\b", t)[0]  # só o nome da obra, antes de "| Trailer..."
    t = re.sub(r"\b(dublado|legendado|oficial|official|final|novo)\b", " ", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()[:40]


def nome_obra(titulo):
    """Só o nome do filme ou da série (pedido do Washington em 17/12/2026): sem "Trailer oficial", "Dublado", nome do canal."""
    t = re.split(r"\s[|l]\s|\b(?:trailer|teaser)\b", titulo, flags=re.I)[0]
    t = re.sub(r"\s*(\(|\[)?(dublado|legendado|oficial)(\)|\])?\s*$", "", t.strip(), flags=re.I)
    return t.strip(" -–|:") or titulo


def segundos(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def main():
    canais = json.load(open(CANAIS, encoding="utf-8"))["canais"]
    h = {"Authorization": f"Bearer {youtube.token()}"}
    antigos = {}
    if os.path.exists(SAIDA):
        antigos = {x["id"]: x for x in json.load(open(SAIDA, encoding="utf-8")).get("trailers", [])}
    candidatos = []
    for c in canais:
        for cid in c.get("oficial") or []:
            r = requests.get(API + "playlistItems", headers=h, timeout=30,
                             params={"part": "snippet", "playlistId": "UU" + cid[2:], "maxResults": 15}).json()
            for it in r.get("items") or []:
                s = it["snippet"]
                titulo = s.get("title") or ""
                if not ENTRA.search(titulo) or SAI.search(titulo):
                    continue
                candidatos.append({"id": s["resourceId"]["videoId"], "titulo": titulo, "marca": c["marca"], "tipo": c["tipo"], "plataforma": c["marca"] if c["tipo"] == "streaming" else plataforma_do_texto(titulo + " " + (s.get("description") or "")),
                                   "publicado": s.get("publishedAt"), "canal": cid})
    # duração e se pode tocar fora do YouTube (incorporável)
    ok = {}
    ids = [x["id"] for x in candidatos]
    for i in range(0, len(ids), 50):
        r = requests.get(API + "videos", headers=h, timeout=30,
                         params={"part": "contentDetails,status", "id": ",".join(ids[i:i + 50])}).json()
        for v in r.get("items") or []:
            if segundos(v["contentDetails"].get("duration")) >= 60 and v["status"].get("embeddable", True) and v["status"].get("privacyStatus") == "public":
                ok[v["id"]] = True
    vistos, lista = set(), []
    for x in sorted(candidatos, key=lambda x: x["publicado"] or "", reverse=True):
        k = chave(x["titulo"])
        if x["id"] not in ok or k in vistos:
            continue
        vistos.add(k)
        pub = datetime.fromisoformat(x["publicado"].replace("Z", "+00:00"))
        x["nome"] = nome_obra(x["titulo"])
        x["topo_ate"] = antigos.get(x["id"], {}).get("topo_ate") or (pub + timedelta(days=DIAS_NO_TOPO)).isoformat()
        lista.append(x)
    lista = lista[:30]
    novo = {"atualizado": datetime.now(timezone.utc).isoformat(timespec="minutes"), "dias_no_topo": DIAS_NO_TOPO, "trailers": lista}
    if [x["id"] for x in lista] == list(antigos)[:len(lista)] and len(lista) == len(antigos) and all(a.get("nome") for a in antigos.values()):
        print("Trailers: nada novo.")
        return
    json.dump(novo, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in lista[:12]:
        print(f"- {x['publicado'][:10]} | {x['marca']} | {x['titulo']}")


if __name__ == "__main__":
    main()
