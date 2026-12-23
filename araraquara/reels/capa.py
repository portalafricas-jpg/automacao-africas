"""Capa do Reels do Araraquara News (23/12/2026): é a imagem que fica na grade do perfil e antes de tocar.
Frame do vídeo com escurecimento embaixo, logo em cima à esquerda, selo amarelo e o título em branco embaixo."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poppins-bold.ttf")
LOGO = os.path.join(RAIZ, "app-an", "assets", "logo-branco.png")
W, H = 1080, 1920


def _quebrar(d, texto, fonte, largura):
    linhas, atual = [], ""
    for p in texto.split():
        teste = (atual + " " + p).strip()
        if d.textlength(teste, font=fonte) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def gerar(frame, titulo, selo):
    """frame: caminho de uma imagem do vídeo (já na proporção 9:16). Devolve a capa em PIL (1080x1920)."""
    img = Image.open(frame).convert("RGB").resize((W, H))
    grad = Image.new("L", (W, H), 0)
    dg = ImageDraw.Draw(grad)
    for y in range(1000, H):
        dg.line([(0, y), (W, y)], fill=int(230 * (y - 1000) / 920))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, grad)
    logo = Image.open(LOGO).convert("RGBA")
    lw = 300
    logo = logo.resize((lw, int(logo.height * lw / logo.width)))
    img.paste(logo, (60, 60), logo)
    d = ImageDraw.Draw(img)
    fs = ImageFont.truetype(FONTE, 38)
    bb = d.textbbox((0, 0), selo, font=fs)
    d.rectangle([70, 1340, 70 + bb[2] + 40, 1340 + bb[3] + 30], fill=(255, 204, 0))
    d.text((90, 1352), selo, font=fs, fill=(0, 0, 0))
    ft = ImageFont.truetype(FONTE, 84)
    y = 1420
    for linha in _quebrar(d, titulo, ft, W - 140):
        d.text((70, y), linha, font=ft, fill=(255, 255, 255))
        y += 100
    return img
