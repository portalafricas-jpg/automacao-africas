"""PADRÃO DE VÍDEO DE FALA do Áfricas (modelo aprovado na CASE em 27/11/2026, generalizado em 10/12/2026).
Vale para fala de evento, vídeo bruto de assessoria e entrevista curta. Ler antes: PADROES.md.

  1. Abertura curta (1,6 s): o próprio vídeo com degradê escuro, etiqueta da categoria e título grande.
  2. A fala, cortada num final de frase (nunca seco no meio), com:
     - áudio tratado (corte de grave, redução de ruído, compressão, voz na frente, -14 LUFS);
     - legenda embaixo, padrão de filme: frase curta em branco e a palavra falada em amarelo (texto REVISADO);
     - POUCAS palavras-chave (no máximo 2 em ~30 s, só as mais fortes), por trás da pessoa, com respiro de 2 a 3 s entre elas;
     - zoom suave nas falas fortes (entra e sai em 0,4 s);
     - logo do Áfricas à esquerda, em cima; "Siga @africasplay" embaixo;
     - caixa amarela BAIXE O APP + selos das lojas nos últimos segundos da fala.
  3. Saída com escurecimento (0,6 s) e áudio em fade, entrando na tela final padrão do Radar (3 s).
Uso: python video-ferramentas/reels_fala_padrao.py config.json   (config: video, mascara, palavras, inicio, fim,
     titulo, categoria, palavras_chave [[texto, s, e]], zoom [[s, e]], saida)
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import redes as R  # noqa: E402
import video as V  # noqa: E402

W, H, FPS = 1080, 1920, 30
Y, WH = (255, 204, 0), (255, 255, 255)
ABERTURA, SAIDA_FADE, FINAL = 1.6, 0.6, 3.0
FILTRO_VIDEO = "hqdn3d=1.5:1.5:6:6,eq=contrast=1.05:saturation=1.05:gamma=1.02,unsharp=5:5:0.55:5:5:0.0"
FILTRO_AUDIO = ("highpass=f=90,lowpass=f=11000,afftdn=nf=-28:nr=18:tn=1,equalizer=f=3000:t=q:w=1.2:g=3,"
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5")


def F(tipo, n):
    return R.fonte(tipo, n)


def reader(path, ini, dur, ch):
    vf = (FILTRO_VIDEO + "," if ch == 3 else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(dur), "-i", path, "-vf", vf, "-r", str(FPS),
                             "-f", "rawvideo", "-pix_fmt", "rgb24" if ch == 3 else "gray", "-"], stdout=subprocess.PIPE)


def kw_img(txt, cor, size=300):
    f = F("extra", size)
    w = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)) + 60
    h = int(size * 1.35)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((30, 10), txt, font=f, fill=(0, 0, 0, 170))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text((30, 0), txt, font=f, fill=cor + (255,))
    return im


def main(cfg):
    T0, T1 = cfg["inicio"], cfg["fim"]
    DUR = T1 - T0
    words = [(w, t - T0) for w, t in cfg["palavras"] if T0 <= t < T1]
    ends = [words[i + 1][1] for i in range(len(words) - 1)] + [DUR]
    chunks, cur = [], []
    for i, (w, t) in enumerate(words):
        cur.append(i)
        if w[-1] in ".?!," and len(cur) >= 3 or len(cur) >= 5:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    fsub = F("forte", 56)

    def legenda(t):
        for ci, ch in enumerate(chunks):
            st = words[ch[0]][1]
            en = words[chunks[ci + 1][0]][1] if ci + 1 < len(chunks) else DUR
            if st - 0.05 <= t < en:
                cw = next((i for i in ch if words[i][1] <= t < ends[i]), None)
                d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
                sp = d0.textlength(" ", font=fsub)
                tw = sum(d0.textlength(words[i][0], font=fsub) for i in ch) + sp * (len(ch) - 1)
                im = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                x = (W - tw) / 2
                for i in ch:
                    d.text((x, 30), words[i][0], font=fsub, fill=Y if i == cw else WH, stroke_width=5, stroke_fill=(0, 0, 0))
                    x += d.textlength(words[i][0], font=fsub) + sp
                return im
        return None

    KWI = [(kw_img(t.upper(), Y if k % 2 == 0 else WH), s - T0, e - T0) for k, (t, s, e) in enumerate(cfg["palavras_chave"])]
    ZOOM = [(s - T0, e - T0) for s, e in cfg.get("zoom", [])]
    # logo, handle, caixa do app, faixa das lojas
    logo = Image.new("RGBA", (330, 120), (0, 0, 0, 0))
    R.colar_logo(logo, 0, 0, 330)
    handle = Image.new("RGBA", (W, 70), (0, 0, 0, 0))
    hd = ImageDraw.Draw(handle)
    ht = "Siga @africasplay"
    hd.text(((W - hd.textlength(ht, font=F("forte", 40))) / 2, 10), ht, font=F("forte", 40), fill=WH, stroke_width=3, stroke_fill=(0, 0, 0))
    box = Image.new("RGBA", (400, 140), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((0, 0, 399, 139), radius=24, fill=Y + (255,))
    bd.text(((400 - bd.textlength("BAIXE O APP", font=F("extra", 56))) / 2, 36), "BAIXE O APP", font=F("extra", 56), fill=(0, 0, 0))
    strip = Image.new("RGBA", (1100, 140), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    w1 = R.botao_loja(sd, 20, 10, "DISPONÍVEL NO", "Google Play", 0.95)
    R.botao_loja(sd, 50 + w1, 10, "BAIXAR NA", "App Store", 0.95)
    APP0, APP1 = max(ABERTURA, DUR - 5.5), DUR
    # abertura
    fcat = F("forte", 40)
    ftit = F("extra", 92)
    tit_linhas = R.quebrar(ImageDraw.Draw(Image.new("RGB", (1, 1))), cfg["titulo"].upper(), "extra", 92, W - 160)[1]
    grad = Image.new("L", (1, H))
    for yy in range(H):
        grad.putpixel((0, yy), int(235 * max(0, (yy - H * 0.35) / (H * 0.65))))
    grad = grad.resize((W, H))
    preto = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    main_r = reader(cfg["video"], T0, DUR, 3)
    mask_r = reader(cfg["mascara"], T0, DUR, 1)
    tmp = cfg["saida"] + ".fala.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", str(T0), "-t", str(DUR), "-i", cfg["video"], "-map", "0:v", "-map", "1:a",
                            "-af", FILTRO_AUDIO + f",afade=t=out:st={DUR - SAIDA_FADE:.2f}:d={SAIDA_FADE}",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000",
                            "-ac", "2", "-shortest", tmp], stdin=subprocess.PIPE)
    NF = int(DUR * FPS)
    for n in range(NF):
        t = n / FPS
        fb = main_r.stdout.read(W * H * 3)
        mb = mask_r.stdout.read(W * H)
        if len(fb) < W * H * 3:
            break
        base = Image.frombytes("RGB", (W, H), fb).convert("RGBA")
        m = Image.frombytes("L", (W, H), mb) if len(mb) == W * H else Image.new("L", (W, H), 0)
        # zoom suave nas falas fortes
        z = 1.0
        for s, e in ZOOM:
            if s <= t < e:
                z = 1 + 0.10 * min(1, (t - s) / 0.4, (e - t) / 0.4)
        if z > 1.001:
            cw_, chh = int(W / z), int(H / z)
            x0, y0 = (W - cw_) // 2, int((H - chh) * 0.35)
            base = base.crop((x0, y0, x0 + cw_, y0 + chh)).resize((W, H))
            m = m.crop((x0, y0, x0 + cw_, y0 + chh)).resize((W, H))
        frame = base.copy()
        for im, s_, e_ in KWI:
            if s_ <= t < e_:
                p = (t - s_) / (e_ - s_)
                frame.paste(im, (int(W - (W + im.width) * p), 560 - im.height // 2), im)
        frame.paste(base, (0, 0), m)       # pessoa por cima das palavras
        if t < ABERTURA:                   # abertura
            k = min(1, t / 0.3) if t < ABERTURA - 0.3 else max(0, (ABERTURA - t) / 0.3)
            camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            camada.paste(preto, (0, 0), grad)
            d = ImageDraw.Draw(camada)
            y = 1180
            cat = cfg.get("categoria", "").upper()
            if cat:
                cwid = d.textlength(cat, font=fcat) + 40
                d.rounded_rectangle((80, y, 80 + cwid, y + 64), radius=10, fill=Y)
                d.text((100, y + 8), cat, font=fcat, fill=(0, 0, 0))
                y += 100
            for linha in tit_linhas[:4]:
                d.text((80, y), linha, font=ftit, fill=WH)
                y += 104
            camada.putalpha(camada.getchannel("A").point(lambda a: int(a * k)))
            frame.alpha_composite(camada)
        else:
            sl = legenda(t)
            if sl:
                frame.alpha_composite(sl, (0, 1540))
            frame.alpha_composite(handle, (0, 1740))
        if APP0 <= t < APP1:
            kk = min(1, (t - APP0) / 0.35)
            bx = int(-420 + 480 * kk)
            off = int((t - APP0) * 140)
            view = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
            view.paste(strip, (W - off, 0), strip)
            frame.alpha_composite(view, (0, 1340))
            if bx > -400:
                frame.paste(box, (bx, 1340), box)
        frame.alpha_composite(logo, (60, 80))   # logo sempre à esquerda
        if t > DUR - SAIDA_FADE:                # saída escurecendo
            a = int(255 * (t - (DUR - SAIDA_FADE)) / SAIDA_FADE)
            frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, a)))
        enc.stdin.write(frame.convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    # tela final padrão (Radar) entrando do preto
    fim_png = cfg["saida"] + ".fim.png"
    V.tela_final(youtube=bool(cfg.get("youtube"))).save(fim_png)   # Short do YouTube: final próprio (link não é clicável)
    fim_mp4 = cfg["saida"] + ".fim.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", fim_png, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", f"fade=t=in:st=0:d=0.4,scale={W}:{H},format=yuv420p", "-t", str(FINAL), "-r", str(FPS), "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "48000", "-ac", "2", fim_mp4], check=True)
    lista = cfg["saida"] + ".lista.txt"
    open(lista, "w").write(f"file '{os.path.abspath(tmp)}'\nfile '{os.path.abspath(fim_mp4)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", "-movflags", "+faststart", cfg["saida"]], check=True)
    for f in (tmp, fim_png, fim_mp4, lista):
        os.remove(f)
    print("ok", cfg["saida"])


if __name__ == "__main__":
    main(json.load(open(sys.argv[1], encoding="utf-8")))
