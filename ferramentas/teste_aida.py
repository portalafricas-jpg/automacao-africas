"""Teste (não publica): monta o Reels do Araraquara News em dois modelos a partir da foto original da matéria.

Modelo A (vertical preenchido): a foto ocupa a tela 1080x1920, com zoom lento, título fixo e etiqueta amarela.
Modelo B (foto horizontal): a foto inteira na largura, com cópia desfocada da própria foto no fundo, título embaixo.
Os dois têm capa, legenda que segue a narração (palavra falada em amarelo) e tela final de 3 s (padrão AN, fundo preto).

Entradas: --foto (arquivo), --audio (mp3), --tempos (JSON com texto, inicio, fim), --titulo, --tag, --saida (pasta).
Os tempos de cada palavra são distribuídos pelo tamanho da palavra dentro de cada fala (aproximação para o teste).
"""
import argparse
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "araraquara", "reels", "poppins-bold.ttf")
FINAL = os.environ.get("FINAL_TELA") or os.path.join(RAIZ, "araraquara", "assets", "tela-app-an.jpg")
W, H = 1080, 1920
AMARELO = (255, 204, 0)
BRANCO = (255, 255, 255)
FPS = 30
TITULO_S = 0.5       # título piscando por meio segundo; a narração só começa depois que ele sai
FINAL_S = 3.0        # tela final


def fonte(tam):
    return ImageFont.truetype(FONTE, tam)


def quebrar(texto, f, largura):
    linhas, atual = [], ""
    for p in texto.split():
        teste = (atual + " " + p).strip()
        if f.getlength(teste) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def cover(img, w, h):
    esc = max(w / img.width, h / img.height)
    im = img.resize((int(img.width * esc) + 1, int(img.height * esc) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def bloco_titulo(titulo, tag):
    """Etiqueta amarela + título em branco, em uma camada transparente 1000x520."""
    camada = Image.new("RGBA", (1000, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    ft = fonte(40)
    tw = int(ft.getlength(tag)) + 40
    d.rectangle((0, 0, tw, 62), fill=AMARELO)
    d.text((20, 8), tag, font=ft, fill=(0, 0, 0, 255))
    f = fonte(84)
    y = 90
    for linha in quebrar(titulo, f, 1000):
        d.text((0, y), linha, font=f, fill=BRANCO + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        y += 96
    return camada


def tempo_palavras(fala):
    """Tempo de cada palavra da fala (proporcional ao tamanho da palavra)."""
    if fala.get("palavras"):
        # tempos medidos no áudio (início e fim de cada palavra)
        return [(w, i, f) for (w, i, f) in fala["palavras"]]
    palavras = fala["texto"].split()
    if not palavras:
        return []
    pesos = [max(len(p), 2) for p in palavras]
    total = sum(pesos)
    dur = fala["fim"] - fala["inicio"]
    t = fala["inicio"]
    out = []
    for p, pz in zip(palavras, pesos):
        d = dur * pz / total
        out.append((p, t, t + d))
        t += d
    return out


def legenda_bloco(falas, tamanho=120, linhas_max=4, centro=1500):
    """Legenda em bloco de até 4 linhas, como o título: o bloco aparece inteiro e a palavra falada fica amarela."""
    f = fonte(tamanho)
    lh = int(tamanho * 1.15)
    todas = []
    for fala in falas:
        todas += tempo_palavras(fala)
    blocos, bloco = [], [[]]
    for w, ini, fim in todas:
        if not bloco[-1]:
            bloco[-1].append((w, ini, fim))
            continue
        cand = " ".join(x[0] for x in bloco[-1]) + " " + w
        if f.getlength(cand) <= 960:
            bloco[-1].append((w, ini, fim))
            continue
        if len(bloco) < linhas_max:
            bloco.append([(w, ini, fim)])
        else:
            blocos.append(bloco)
            bloco = [[(w, ini, fim)]]
    if any(bloco):
        blocos.append(bloco)
    dir_tmp = os.environ.get("TMP_LEG", "/tmp/leg")
    os.makedirs(dir_tmp, exist_ok=True)
    itens = []
    n = 0
    for bl in blocos:
        ig = bl[0][0][1]
        fg = bl[-1][-1][2]
        y_topo = centro - (lh * len(bl)) // 2  # bloco centralizado na área preta
        base = Image.new("RGBA", (1000, lh * len(bl)), (0, 0, 0, 0))
        db = ImageDraw.Draw(base)
        pos = []  # (palavra, x, y, ini, fim)
        for li, linha in enumerate(bl):
            texto = " ".join(x[0] for x in linha)
            x0 = (1000 - int(f.getlength(texto))) // 2
            for k, (w, ini, fim) in enumerate(linha):
                pre = " ".join(x[0] for x in linha[:k]) + (" " if k else "")
                px = x0 + int(f.getlength(pre))
                py = li * lh
                db.text((px, py), w, font=f, fill=BRANCO + (255,), stroke_width=4, stroke_fill=(0, 0, 0, 255))
                pos.append((w, px, py, ini, fim))
        arq_b = os.path.join(dir_tmp, f"bb{n}.png")
        base.save(arq_b)
        for k, (w, px, py, ini, fim) in enumerate(pos):
            fr = Image.new("RGBA", (1000, lh * len(bl)), (0, 0, 0, 0))
            ImageDraw.Draw(fr).text((px, py), w, font=f, fill=AMARELO + (255,), stroke_width=4, stroke_fill=(0, 0, 0, 255))
            arq_y = os.path.join(dir_tmp, f"by{n}_{k}.png")
            fr.save(arq_y)
            itens.append((arq_b, arq_y, ig, fg, ini, fim, y_topo))
        n += 1
    return itens


def legenda_palavras(falas, tamanho=78):
    """Gera, para cada grupo de até 3 palavras, uma faixa branca e uma faixa amarela por palavra.
    Devolve lista de (arquivo_branco, arquivo_amarelo, inicio, fim, x, y) por palavra."""
    f = fonte(tamanho)
    altura = int(tamanho * 1.7)
    itens = []
    n = 0
    dir_tmp = os.environ.get("TMP_LEG", "/tmp/leg")
    os.makedirs(dir_tmp, exist_ok=True)
    for fala in falas:
        palavras = fala["texto"].split()
        t0, t1 = fala["inicio"], fala["fim"]
        pesos = [max(len(p), 2) for p in palavras]
        total = sum(pesos)
        t = t0
        dur_pal = []
        for pz in pesos:
            d = (t1 - t0) * pz / total
            dur_pal.append((t, t + d))
            t += d
        grupos_idx, ini = [], 0
        while ini < len(palavras):
            fim_i = ini + 1
            while fim_i < len(palavras) and fim_i - ini < 3 and f.getlength(" ".join(palavras[ini:fim_i + 1])) <= 960:
                fim_i += 1
            grupos_idx.append((ini, fim_i))
            ini = fim_i
        for g0, g1 in grupos_idx:
            grupo = palavras[g0:g1]
            g = g0
            linha = " ".join(grupo)
            lw = int(f.getlength(linha))
            base = Image.new("RGBA", (1000, altura), (0, 0, 0, 0))
            d = ImageDraw.Draw(base)
            x0 = (1000 - lw) // 2
            d.text((x0, 20), linha, font=f, fill=BRANCO + (255,), stroke_width=4, stroke_fill=(0, 0, 0, 255))
            ini_g = dur_pal[g][0]
            fim_g = dur_pal[g1 - 1][1]
            arq_b = os.path.join(dir_tmp, f"b{n}.png")
            base.save(arq_b)
            for k, palavra in enumerate(grupo):
                pre = " ".join(grupo[:k]) + (" " if k else "")
                px = x0 + int(f.getlength(pre))
                fr = Image.new("RGBA", (1000, altura), (0, 0, 0, 0))
                ImageDraw.Draw(fr).text((px, 20), palavra, font=f, fill=AMARELO + (255,),
                                        stroke_width=4, stroke_fill=(0, 0, 0, 255))
                arq_y = os.path.join(dir_tmp, f"y{n}_{k}.png")
                fr.save(arq_y)
                ws, we = dur_pal[g0 + k]
                itens.append((arq_b, arq_y, ini_g, fim_g, ws, we))
            n += 1
    return itens


def video(modelo, foto, audio, falas, titulo, tag, saida, duracao, quadro=0.0):
    img = Image.open(foto).convert("RGB")
    base = os.path.join(os.environ.get("TMP_LEG", "/tmp/leg"), f"base_{modelo}.png")
    if modelo == "A":
        fundo = cover(img, W, H)
        fundo = Image.blend(fundo, Image.new("RGB", (W, H), (0, 0, 0)), 0.15)
        fundo.save(base)
        t_pos = (60, 960)
        leg_y = 1560
    else:
        # janela quadrada encostada no topo, foto preenchendo; barra de baixo preta e fixa com o título
        JAN = W
        alt_c = JAN
        y0 = 0
        base_img = Image.new("RGB", (W, H), (14, 14, 14))
        if modelo != "C":
            base_img.paste(cover(img, JAN, JAN), (0, y0))
        base_img.save(base)
        t_pos = (60, JAN + 60)
        leg_y = 1400
        if modelo == "C":
            # câmera: começa numa ponta da foto e vai até a outra (sem zoom de quadro, só a foto se mexe)
            # foto um pouco maior que a janela (folga para o zoom lento de 6% na capa e para a ida e volta)
            ALTO = JAN
            escala = max(ALTO / img.height, ALTO / img.width if False else JAN / img.width)
            pw, ph = round(img.width * escala), round(img.height * escala)
            grande = img.resize((pw, ph), Image.LANCZOS)
            grande.save(os.path.join(os.environ.get("TMP_LEG", "/tmp/leg"), "pan_C.png"))
    tit = bloco_titulo(titulo, tag)
    tit_arq = os.path.join(os.environ.get("TMP_LEG", "/tmp/leg"), f"tit_{modelo}.png")
    tit.save(tit_arq)
    if modelo == "A":
        legs = [(b, y, ig, fg, ws, we, 1560) for (b, y, ig, fg, ws, we) in legenda_palavras(falas[1:2])]
        ts, te = falas[-1]["inicio"], falas[-1]["fim"]
    else:
        # o app entra quando começa a palavra "Comente": a imagem vai até ali
        pal = tempo_palavras(falas[-1])
        k = next((i for i, (w, _, _) in enumerate(pal) if w.lower().startswith("comente")), None)
        t_sw = pal[k][1] if k is not None else falas[-1]["inicio"]
        partes = falas[:-1]
        if k:
            partes = partes + [dict(texto=" ".join(w for w, _, _ in pal[:k]), inicio=falas[-1]["inicio"], fim=t_sw, palavras=pal[:k])]
        partes = [dict(f, inicio=max(f["inicio"], TITULO_S), fim=max(f["fim"], TITULO_S + 0.01)) for f in partes]
        legs = legenda_bloco(partes, tamanho=120, centro=1500)
        ts, te = t_sw, falas[-1]["fim"]
    camadas = camadas_final(FINAL, os.environ.get("TMP_LEG", "/tmp/leg"), ts, te)

    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-loop", "1", "-t", str(duracao), "-i", base,
           "-loop", "1", "-t", str(duracao), "-i", tit_arq,
           "-i", audio]
    idx_cam = 3  # entradas: base, titulo, audio, camadas da tela final, legendas
    for c in camadas:
        cmd += ["-loop", "1", "-t", str(duracao), "-i", c[0]]
    pan = modelo == "C"
    if pan:
        cmd += ["-loop", "1", "-t", str(duracao), "-i", os.path.join(os.environ.get("TMP_LEG", "/tmp/leg"), "pan_C.png")]
    idx_foto = 3 + len(camadas)
    filtro = []
    # zoom lento na foto (modelo A) e na composição (modelo B)
    zoom = f"1+0.12*min(on/{FPS}/{duracao:.2f},1)" if modelo == "A" else "min(zoom+0.0003,1.05)"
    filtro.append(f"[0:v]zoompan=z='{zoom}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},"
                  f"format=rgba[bg]")
    filtro.append("[1:v]format=rgba[tit]")
    atual = "[bg]"
    if pan:
        T1 = max(4.0, ts)  # uma ida e uma volta suave durante a narração do fato, até começar a tela final
        filtro.append(f"[{idx_foto}:v]crop={JAN}:{JAN}:x='(iw-{JAN})*0.6*(0.5-0.5*cos(2*PI*clip(t/{T1:.2f},0,1)))':y='(ih-{JAN})/2',format=rgba[ph]")
        filtro.append(f"{atual}[ph]overlay=0:{y0}[bgp]")
        atual = "[bgp]"
    filtro.append(f"{atual}[tit]overlay={t_pos[0]}:{t_pos[1]}:enable='lt(t,{TITULO_S})'[v0]")
    atual = "[v0]"
    # a base da legenda (branca) entra uma vez por bloco; o destaque amarelo vem depois dela,
    # senão cada base nova cobre o amarelo da palavra anterior
    bases = {}
    for i, (b, yv, ig, fg, ws, we, yl) in enumerate(legs):
        cmd += ["-i", yv]
        idx_y = 3 + len(camadas) + (1 if pan else 0) + len(bases) + i
        filtro.append(f"[{idx_y}:v]format=rgba[ly{i}]")
        if b not in bases:
            cmd += ["-i", b]
            idx_b = idx_y + 1
            bases[b] = idx_b
            filtro.append(f"[{idx_b}:v]format=rgba[lb{i}]")
            filtro.append(f"{atual}[lb{i}]overlay=0:{yl}:enable='between(t,{ig:.2f},{fg:.2f})'[a{i}]")
            atual = f"[a{i}]"
        filtro.append(f"{atual}[ly{i}]overlay=0:{yl}:enable='between(t,{ws:.2f},{we:.2f})'[c{i}]")
        atual = f"[c{i}]"
    for k, c in enumerate(camadas):
        filtro.append(f"[{idx_cam + k}:v]format=rgba[cam{k}]")
        filtro.append(f"{atual}[cam{k}]overlay=0:0:enable='gte(t,{c[1]:.2f})'[camv{k}]")
        atual = f"[camv{k}]"
    filtro.append(f"{atual}null[vout]")
    if saida.endswith(".png"):
        # quadro único no instante "quadro" (segundos): só imagem, sem áudio
        cmd += ["-filter_complex", ";".join(filtro), "-map", "[vout]", "-ss", str(quadro),
                "-frames:v", "1", "-an", saida]
    else:
        cmd += ["-filter_complex", ";".join(filtro), "-map", "[vout]", "-map", "2:a",
                "-t", str(duracao), "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", saida]
    subprocess.run(cmd, check=True)


def camadas_final(tela, pasta, ts, te):
    """Tela final que monta conforme a narração lê: cada bloco aparece na palavra certa."""
    full = Image.open(tela).convert("RGB")
    fundo = Image.new("RGB", (W, H), (14, 14, 14))
    base = os.path.join(pasta, "final-base.png")
    fundo.save(base)
    # blocos da tela (recortes da arte aprovada): logo, pergunta, Comente, APP, link, lojas
    blocos = [("logo", (60, 110, 540, 300)), ("pergunta", (60, 300, 1020, 510)),
              ("comente", (60, 510, 1020, 740)), ("app", (60, 740, 1020, 1070)),
              ("link", (60, 1070, 1020, 1170)), ("lojas", (60, 1170, 1020, 1340))]
    frases = ["logo", "pergunta", "comente", "app", "link", "lojas"]
    pesos = [0.5, 1.6, 1.4, 1.6, 2.0, 1.2]
    # momentos: proporcional ao número de caracteres da fala de fechamento
    frases = ["logo", "pergunta", "comente", "app", "link", "lojas"]
    pesos = [0.5, 1.6, 1.4, 1.6, 2.0, 1.2]
    total = sum(pesos); durac = max(0.5, te - ts - 0.2)
    t = ts; cams = [(base, ts)]
    for nome, p in zip(frases, pesos):
        arq = os.path.join(pasta, f"final-{nome}.png")
        cam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        caixa = dict(blocos)[nome]
        cam.paste(full.crop(caixa), (caixa[0], caixa[1]))
        cam.save(arq)
        if nome == "lojas":   # selos das lojas entram inteiros, de uma vez, no fim da narração
            cams.append((arq, te))
            continue
        cams.append((arq, t))
        t += durac * p / total
    return cams


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--foto", required=True)
    p.add_argument("--audio", required=True)
    p.add_argument("--tempos", required=True)
    p.add_argument("--titulo", required=True)
    p.add_argument("--tag", default="POLICIAL")
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    os.environ.setdefault("TMP_LEG", os.path.join(a.saida, "tmp"))
    os.makedirs(os.environ["TMP_LEG"], exist_ok=True)
    # narração direto no gancho: tira o respiro de 0,8 s do começo
    RESPIRO = 0.8
    # a narração entra depois do título (meio segundo de silêncio no começo)
    LEAD = TITULO_S
    falas = [dict(f, inicio=max(0.0, f["inicio"] - RESPIRO) + LEAD, fim=f["fim"] - RESPIRO + LEAD) for f in json.load(open(a.tempos, encoding="utf-8"))]
    dur_narr = max(f["fim"] for f in falas)
    duracao = round(dur_narr + 1.5, 2)
    audio_ret = os.path.join(a.saida, "narracao-direto.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(RESPIRO), "-i", a.audio, "-af", f"adelay={int(LEAD*1000)}:all=1", "-t", str(duracao), audio_ret], check=True)
    if os.environ.get("GERAR_VIDEO"):
        for modelo in ("A", "C"):
            video(modelo, a.foto, audio_ret, falas, a.titulo, a.tag, os.path.join(a.saida, f"video-{modelo}.mp4"), duracao)
            print("ok video", modelo)
    for modelo, nome in (("A", "reels-A-vertical-preenchido"), ("B", "reels-B-foto-horizontal"), ("C", "reels-C-foto-horizontal-camera")):
        for quadro, rotulo in ((1.5, "1-capa"), (8.0, "2-narracao"), (round(duracao - 1.5, 2), "3-final")):
            arq = f"{nome}-{rotulo}.png"
            video(modelo, a.foto, audio_ret, falas, a.titulo, a.tag, os.path.join(a.saida, arq), duracao, quadro)
            print("ok", arq)


if __name__ == "__main__":
    main()
