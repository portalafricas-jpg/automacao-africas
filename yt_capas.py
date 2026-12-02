"""Troca a capa (miniatura) de vídeos do canal. Uso: python yt_capas.py pasta  (cada arquivo ID_DO_VIDEO.jpg)

Se alguma troca falhar, o robô termina com erro (vermelho no painel), em vez de aparecer como concluído.
Motivo mais comum do erro 403 "forbidden": o vídeo está com "Teste e comparação" de capas (teste A/B)
em andamento no YouTube Studio. Enquanto o teste roda, o YouTube não aceita troca de capa.
"""
import sys, os, requests, youtube
H = {"Authorization": "Bearer " + youtube.token()}
pasta = sys.argv[1]
falhas = 0
for nome in sorted(os.listdir(pasta)):
    if not nome.endswith(".jpg"):
        continue
    vid = nome[:-4]
    with open(os.path.join(pasta, nome), "rb") as f:
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                          headers={**H, "Content-Type": "image/jpeg"}, params={"videoId": vid}, data=f.read(), timeout=60)
    if r.status_code == 200:
        print(vid, "OK")
        continue
    falhas += 1
    dica = " (provável teste A/B de capas em andamento no YouTube Studio)" if r.status_code == 403 and "youtube.thumbnail" in r.text else ""
    print(vid, f"ERRO {r.status_code}{dica} {' '.join(r.text.split())[:300]}")
if falhas:
    print(f"{falhas} capa(s) não trocada(s).")
    sys.exit(1)
