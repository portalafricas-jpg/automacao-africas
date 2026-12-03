# Reordena uma playlist do canal: o vídeo mais recente fica em cima (ordem decrescente de publicação).
# Uso: python yt_ordenar_playlist.py "Expo"
import sys
import time
import requests
import youtube as Y

API = "https://www.googleapis.com/youtube/v3"


def itens_da_playlist(pl, H):
    itens, tok = [], None
    while True:
        p = {"part": "snippet,contentDetails", "playlistId": pl, "maxResults": 50}
        if tok:
            p["pageToken"] = tok
        r = requests.get(f"{API}/playlistItems", headers=H, params=p, timeout=30)
        if r.status_code != 200:
            raise SystemExit(f"Erro ao ler a playlist ({r.status_code}): {r.text[:300]}")
        d = r.json()
        itens += d.get("items", [])
        tok = d.get("nextPageToken")
        if not tok:
            return itens


def main(nome):
    pl = Y.id_playlist(nome)
    if not pl:
        raise SystemExit(f"Playlist com '{nome}' no título não encontrada")
    H = {"Authorization": f"Bearer {Y.token()}", "Content-Type": "application/json"}
    itens = itens_da_playlist(pl, H)
    print(f"Playlist {pl}: {len(itens)} vídeos")
    print("ANTES:")
    for it in itens:
        print(" -", it["contentDetails"].get("videoPublishedAt", "agendado"), it["snippet"]["title"])

    # Vídeo ainda agendado (sem data de publicação) conta como o mais novo.
    ordem = sorted(itens, key=lambda it: it["contentDetails"].get("videoPublishedAt", "9999"), reverse=True)

    # Do mais antigo ao mais novo, cada um vai para o topo: no fim, o mais novo fica em cima.
    for it in reversed(ordem):
        corpo = {"id": it["id"], "snippet": {"playlistId": pl, "position": 0,
                                             "resourceId": it["snippet"]["resourceId"]}}
        r = requests.put(f"{API}/playlistItems", params={"part": "snippet"}, headers=H, json=corpo, timeout=30)
        if r.status_code != 200:
            raise SystemExit(f"Erro ao mover '{it['snippet']['title']}' ({r.status_code}): {r.text[:300]}")
        time.sleep(3)  # o YouTube demora a gravar cada mudança

    time.sleep(15)

    print("DEPOIS:")
    for it in itens_da_playlist(pl, H):
        print(" -", it["contentDetails"].get("videoPublishedAt", "agendado"), it["snippet"]["title"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Expo")
