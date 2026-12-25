# Previsão do tempo em vídeo com música (24/12/2026): as mesmas telas aprovadas, em pé (1080x1920), entrando uma a uma.
# O redes_an.py monta o vídeo na hora de publicar (Instagram, Facebook e Portal Cidade).
import json, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import tempo_carrossel as C

L, A, FPS = 1080, 1920, 30
DESCE = 250                          # as telas 4:5 ficam no meio do vídeo, longe dos botões do Instagram
CENAS = ((1, 3.6), (2, 4.6), (3, 5.2), (4, 3.2))
SAIDA = 0.3                          # os textos somem no fim de cada tela
TROCA = 0.35                         # o céu escurece para a tela final
MUSICA = os.path.join(RAIZ, "musicas", "noticias-1.mp3")

def suave(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def camada(f):
    """Um pedaço do desenho recortado: (cor, transparência, x, y)."""
    im = Image.new("RGBA", (L, C.H), (0, 0, 0, 0)); f(ImageDraw.Draw(im))
    x0, y0, x1, y1 = im.getbbox()
    p = np.array(im.crop((x0, y0, x1, y1)))
    return p[..., :3].astype(np.uint16), p[..., 3:].astype(np.uint16), x0, y0 + DESCE

def colar(q, peca, op, dy):
    cor, alfa, x, y = peca; y += dy; h, w = cor.shape[:2]
    a = alfa if op >= 1 else (alfa * int(op * 256)) >> 8
    r = q[y:y + h, x:x + w].astype(np.uint16)
    q[y:y + h, x:x + w] = ((cor * a + r * (255 - a) + 127) // 255).astype(np.uint8)

def tela_final():
    t = np.array(Image.open(os.path.join(AQUI, "assets", "tela-app-an.jpg")).convert("RGB"))
    q = np.empty((A, L, 3), np.uint8); q[:] = t[60, 20]
    q[:16] = t[6, 20]
    q[DESCE + 40:DESCE + C.H] = t[40:]
    return q

def montar(ara, regiao, dia):
    fundo = np.array(C.fundo(ara, A).convert("RGB"))
    cenas = {n: [camada(f) for f in C.pecas(n, ara, regiao, dia)] for n in (1, 2, 3)}
    return fundo, cenas, tela_final()

def quadro(base, n, t, corrido):
    fundo, cenas, final = base
    if n == 4:
        return final.copy()
    z = 1.0 + 0.007 * corrido        # o céu se aproxima devagar, sem pular entre as telas
    M = np.float32([[z, 0, (1 - z) * L / 2], [0, z, (1 - z) * A / 2]])
    q = cv2.warpAffine(fundo, M, (L, A), flags=cv2.INTER_LINEAR)
    dur = dict(CENAS)[n]
    for k, p in enumerate(cenas[n]):
        nasce = (n == 1 and k < 2) or (n == 2 and k == 0)      # a 1ª imagem já nasce com dia e grau; a faixa do dia fica parada
        v = 1 if nasce else suave((t - (0 if k == 0 else 0.15 + 0.28 * k)) / 0.5)
        if not (n == 1 and k == 0):      # os textos saem antes de a próxima tela entrar: nunca ficam um em cima do outro
            v = min(v, (dur - t) / SAIDA)
        if v > 0:
            colar(q, p, v, int(50 * (1 - v)) if t < dur - SAIDA else 0)
    return q

def capa(ara, regiao, dia, saida):
    Image.fromarray(quadro(montar(ara, regiao, dia), 1, 3, 0)).save(saida, quality=92)

def video(ara, regiao, dia, saida):
    base = montar(ara, regiao, dia)
    total = sum(s for _, s in CENAS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-",
                           "-i", MUSICA, "-t", str(total), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={total - 1.8}:d=1.8",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                           "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    ini = 0.0
    for i, (n, dur) in enumerate(CENAS):
        for f in range(round(ini * FPS), round((ini + dur) * FPS)):
            t = f / FPS - ini
            q = quadro(base, n, t, f / FPS)
            if n == 4 and t < TROCA:
                q = cv2.addWeighted(q, t / TROCA, quadro(base, 3, dict(CENAS)[3], f / FPS), 1 - t / TROCA, 0)
            ff.stdin.write(q.tobytes())
        ini += dur
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("o vídeo do tempo não fechou")
    return saida

def do_dia(saida):
    """Vídeo da previsão publicada hoje, a partir dos dados guardados. Devolve (vídeo, endereço da capa)."""
    dia = json.load(open(C.ARQ_FEITO))["dia"]
    rel = f"araraquara/previas/tempo/{dia}"
    d = json.load(open(os.path.join(RAIZ, rel, "dados.json")))
    return video(d["araraquara"], d["regiao"], d["dia"], saida), f"{C.RAW}{rel}/capa.jpg"
