# Reels/Short do Afro Cubo Day (Cubo Itaú, 04/12/2026) com o material gravado por Washington.
# Feito a partir de expo_dia1_reels.py.
# Abertura com cenas do evento, fala de divulgação com cenas de apoio, legenda com a palavra em amarelo,
# caixa BAIXE O APP com os selos, logo à esquerda e tela final padrão do Radar (Comente APP).
# Uso: python video-ferramentas/afro_cubo_reels.py <pasta_midia> <saida.mp4> [youtube]
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import redes as R  # noqa: E402
import video as V  # noqa: E402

M, SAIDA = sys.argv[1], sys.argv[2]
YT = len(sys.argv) > 3 and sys.argv[3] == "youtube"
W, H, FPS = 1080, 1920, 30
FALA = "1001140617.mp4"
OFF = -1.8  # tempo de saída = tempo da fala original - OFF
# (início na saída, fim na saída, arquivo, início no arquivo)
CENAS = [  # cortes mais longos e menos rosto (pedido do Washington, 04/12/2026)
    (0.0, 3.4, "f83f8c44-1001140526.mp4", 1.5),    # teatro lotado
    (3.4, 6.0, FALA, 1.6),                          # Olá, Afro Cubo Day
    (6.0, 9.4, "1001140527.mp4", 1.0),             # auditório
    (9.4, 12.8, "6402fa74-1001140179.mp4", 0.5),   # palestra
    (12.8, 16.0, "89d3d88f-1001140392.mp4", 0.5),  # almoço
    (16.0, 19.4, "1001140152.mp4", 2.0),           # público nas mesas
    (19.4, 24.2, FALA, 17.6),                       # baixe o aplicativo
]
T_FIM_FALA, T_FINAL = 24.2, 4.2
DUR = T_FIM_FALA + T_FINAL
# texto revisado; o tempo de cada frase vem da transcrição (tempo da fala original)
FRASES = [
    (1.6, 3.2, "Olá, tudo bem?"),
    (3.2, 6.6, "Estamos aqui no Afro Cubo Day 2026."),
    (6.6, 8.6, "É uma parceria com o Sebrae."),
    (8.6, 11.6, "Estamos no stand com toda a equipe do Sebrae,"),
    (11.6, 13.9, "trazendo conteúdo para vocês."),
    (13.9, 17.6, "A cobertura completa você tem nas nossas redes sociais,"),
    (17.6, 20.2, "no Áfricas Play, no aplicativo."),
    (20.2, 22.5, "Baixe o aplicativo e seja a primeira a ser informada."),
]
APP = (17.6 - OFF, 22.5 - OFF)


def rodar(cmd):
    subprocess.run(cmd, check=True)


def leitor(arq, ini, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", os.path.join(M, arq), "-vf",
           f"scale={W}:-2,crop={W}:{H},fps={FPS}" if True else "", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    # vídeos 720x1600 e 720x1280: escala pela largura e, se faltar altura, pela altura
    cmd[cmd.index("-vf") + 1] = (f"scale='max({W},iw*{H}/ih)':'max({H},ih*{W}/iw)',crop={W}:{H},fps={FPS}")
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)


def legenda(d, t_src):
    for ini, fim, txt in FRASES:
        if ini <= t_src < fim:
            ws = txt.split()
            k = min(int((t_src - ini) / (fim - ini) * len(ws)), len(ws) - 1)
            f = R.fonte("extra", 58)
            linhas, cur = [], []
            for i, w in enumerate(ws):
                cur.append(i)
                if d.textlength(" ".join(ws[j] for j in cur), font=f) > 900:
                    cur.pop(); linhas.append(cur); cur = [i]
            linhas.append(cur)
            y = 1500 - (len(linhas) - 1) * 40
            for ln in linhas:
                larg = d.textlength(" ".join(ws[j] for j in ln), font=f)
                x = (W - larg) / 2
                for j in ln:
                    cor = R.COR_AMARELO if j == k else (255, 255, 255)
                    d.text((x, y), ws[j], font=f, fill=cor, stroke_width=5, stroke_fill=(0, 0, 0))
                    x += d.textlength(ws[j] + " ", font=f)
                y += 80
            return


def quadro(base, t):
    img = Image.fromarray(base)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, W, 260), fill=(0, 0, 0, 70))
    R.colar_logo(img, 60, 60, 280)  # logo sempre à esquerda
    if t < 3.4:  # abertura
        a = min(1, t / 0.4)
        d.rectangle((0, 1180, W, 1520), fill=(0, 0, 0, int(150 * a)))
        d.text((70, 1210), "AFRO CUBO", font=R.fonte("extra", 112), fill=(255, 255, 255))
        d.text((70, 1330), "DAY 2026", font=R.fonte("extra", 112), fill=R.COR_AMARELO)
        d.text((74, 1460), "Cubo Itaú · São Paulo", font=R.fonte("forte", 40), fill=(255, 255, 255))
    else:
        legenda(d, t + OFF)
    if APP[0] <= t < APP[1]:
        p = min(1, (t - APP[0]) / 0.35)
        x = int(-700 + p * 770)
        d.rounded_rectangle((x, 1120, x + 560, 1240), radius=20, fill=R.COR_AMARELO)
        d.text((x + 40, 1135), "BAIXE O APP", font=R.fonte("extra", 70), fill=(0, 0, 0))
        dx = int(((t - APP[0]) * 160) % 40) if False else 0
        w1 = R.botao_loja(d, x + dx, 1265, "DISPONÍVEL NO", "Google Play", 0.85)
        R.botao_loja(d, x + dx + w1 + 24, 1265, "BAIXAR NA", "App Store", 0.85)
    return np.asarray(img.convert("RGB"))


def main():
    tmp = "/tmp/afro_cubo"; os.makedirs(tmp, exist_ok=True)
    mudo = os.path.join(tmp, "mudo.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    n = W * H * 3
    for ini, fim, arq, src in CENAS:
        r = leitor(arq, src, fim - ini + 0.2)
        ultimo = None
        for k in range(round((fim - ini) * FPS)):
            buf = r.stdout.read(n)
            if len(buf) == n:
                ultimo = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            enc.stdin.write(quadro(ultimo, ini + k / FPS).tobytes())
        r.kill()
    fim_img = np.asarray(V.tela_final(1, youtube=YT).convert("RGB"))
    for k in range(round(T_FINAL * FPS)):
        enc.stdin.write(fim_img.tobytes())
    enc.stdin.close(); enc.wait()
    # áudio: fala tratada (redução de ruído, corte de grave, compressão) + música baixa sob a fala, alta na abertura e no final
    musica = os.path.join(RAIZ, "musicas", "afrobeat-2.mp3")
    vol = (f"volume='if(lt(t,3.4),0.6,if(lt(t,{T_FIM_FALA}),0.05,0.6))':eval=frame")
    rodar(["ffmpeg", "-v", "error", "-y", "-i", mudo, "-ss", "1.6", "-t", f"{T_FIM_FALA - 3.4}",
           "-i", os.path.join(M, FALA), "-stream_loop", "-1", "-i", musica, "-filter_complex",
           "[1:a]highpass=f=90,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,volume=2.0,"
           "adelay=3400|3400,apad[f];"
           f"[2:a]atrim=0:{DUR},{vol},afade=t=out:st={DUR - 1.2}:d=1.2[m];"
           f"[f][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
           "-shortest", SAIDA])
    print("ok", SAIDA)


main()
