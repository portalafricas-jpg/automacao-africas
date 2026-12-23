# Quadros de efeitos do catálogo público do HyperFrames (pedido por Washington em 23/12/2026). NÃO PUBLICA NADA.
# Para cada efeito escolhido, gera um vídeo curto de teste e salva um quadro (PNG) no meio da animação.
# Os efeitos são versões simplificadas, feitas à mão a partir da descrição de cada um no catálogo.
# Textos de teste, sem data e sem "hoje". Saída: ensaio/catalogo/quadros/<efeito>.png

import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from PIL import Image  # noqa: E402

import redes as R  # noqa: E402

L, A, FPS = 1080, 1920, 30
FOTO = os.path.join(RAIZ, "calendario", "2026-12", "06-joao-candido", "imagens", "01_Joao_Candido.jpg")
SAIDA = os.path.join(RAIZ, "ensaio", "catalogo")
QUADROS = os.path.join(SAIDA, "quadros")
DUR = 3.0
QUADRO_EM = 1.8

CSS = f"""
@font-face {{ font-family: "Poppins"; src: url("./assets/poppins-forte.ttf"); }}
html, body {{ margin: 0; background: #0b0b0b; }}
#root {{ position: relative; width: {L}px; height: {A}px; overflow: hidden; font-family: "Poppins", sans-serif; color: #ffffff; }}
.clip {{ position: absolute; inset: 0; background: #0b0b0b; }}
.c {{ position: absolute; left: 60px; right: 60px; text-align: center; }}
.amar {{ color: #ffd400; }}
.foto {{ position: absolute; inset: 0; width: {L}px; height: {A}px; object-fit: cover; }}
.barra {{ position: absolute; bottom: 420px; width: 140px; background: #ffffff; }}
.rotulo {{ position: absolute; bottom: 360px; width: 140px; text-align: center; font-size: 40px; }}
.caixa {{ position: absolute; left: 0; top: 0; width: 50%; height: 100%; background: #1f3b57; }}
.caixa2 {{ position: absolute; left: 50%; top: 0; width: 50%; height: 100%; background: #6b2d2d; }}
.pill {{ position: absolute; left: 50%; top: 1200px; transform: translateX(-50%); background: #ffd400; color: #0b0b0b; font-size: 60px; font-weight: 800; padding: 22px 46px; border-radius: 80px; }}
"""

EFEITOS = {}


def efeito(nome):
    def reg(f):
        EFEITOS[nome] = f
        return f
    return reg


@efeito("count-up")
def _count():
    html = '<div class="c" style="top:760px;font-size:150px;font-weight:800;color:#ffd400" id="n">0</div>' \
           '<div class="c" style="top:960px;font-size:56px">pessoas atendidas</div>'
    js = ['const k = {v: 0};',
          'tl.to(k, {v: 1000000, duration: 2.4, ease: "power1.out", onUpdate: function () {'
          'document.getElementById("n").textContent = Math.round(k.v).toLocaleString("pt-BR"); }}, 0.2);']
    return html, js


@efeito("chart-story")
def _chart():
    vals = [12, 28, 45, 64]
    html = ""
    js = []
    for i, v in enumerate(vals):
        x = 180 + i * 200
        cor = "amar" if i == 3 else ""
        html += f'<div class="barra {cor}" id="b{i}" style="left:{x}px;height:{v * 8}px;bottom:420px;background:{"#ffd400" if i == 3 else "#ffffff"}"></div>'
        html += f'<div class="rotulo" style="left:{x}px">Q{i + 1}</div>'
        js.append(f'tl.fromTo("#b{i}", {{scaleY: 0}}, {{scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "power2.out"}}, {0.2 + i * 0.25});')
    html += '<div class="c" style="top:300px;font-size:70px;font-weight:800;color:#ffd400">64%</div>'
    return html, js


@efeito("per-word-rise")
def _rise():
    palavras = ["Cada", "dia", "mais", "famílias"]
    html = '<div class="c" style="top:820px;font-size:110px;font-weight:800;line-height:1.1">'
    html += "".join(f'<span id="w{i}" style="display:inline-block">{p}&nbsp;</span>' for i, p in enumerate(palavras))
    html += "</div>"
    js = [f'tl.from("#w{i}", {{y: 90, opacity: 0, filter: "blur(12px)", duration: 0.5, ease: "power3.out"}}, {0.2 + i * 0.3});'
          for i in range(len(palavras))]
    return html, js


@efeito("titlecard-lockup")
def _title():
    html = ('<div class="c" style="top:300px;font-size:34px;letter-spacing:6px">MÍDIA PRETA</div>'
            '<div class="c" id="t" style="top:860px;font-size:120px;font-weight:800">Áfricas Play</div>'
            '<div id="r" style="position:absolute;left:300px;right:300px;top:1010px;height:4px;background:#ffd400"></div>'
            '<div class="c" id="l" style="top:1060px;font-size:40px">audiovisual e tecnologia</div>')
    js = ['tl.from("#t", {opacity: 0, y: 30, duration: 0.6, ease: "power2.out"}, 0.2);',
          'tl.fromTo("#r", {scaleX: 0}, {scaleX: 1, transformOrigin: "left", duration: 0.6, ease: "power2.out"}, 0.7);',
          'tl.from("#l", {opacity: 0, duration: 0.5}, 1.2);']
    return html, js


@efeito("vox-annotate")
def _vox():
    html = ('<div class="c" style="top:820px;font-size:100px;font-weight:800">A cultura <span id="k" style="color:#ffd400">preta</span> é nossa</div>'
            '<div id="circ" style="position:absolute;left:600px;top:795px;width:380px;height:150px;border:6px solid #ffd400;border-radius:50%"></div>'
            '<div class="c" id="nota" style="top:1030px;font-size:44px;color:#ffd400">destaque da palavra</div>')
    js = ['tl.from("#k", {opacity: 0, duration: 0.4}, 0.2);',
          'tl.fromTo("#circ", {scale: 0.4, opacity: 0}, {scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.5)"}, 0.6);',
          'tl.from("#nota", {opacity: 0, y: 20, duration: 0.4}, 1.0);']
    return html, js


@efeito("kinetic-type-swap")
def _swap():
    html = ('<div class="c" style="top:860px;font-size:100px;font-weight:800">Cresça <span id="s" style="color:#ffd400">mais</span></div>')
    js = ['tl.fromTo("#s", {y: 60, opacity: 0}, {y: 0, opacity: 1, duration: 0.35, ease: "power2.out"}, 0.2);',
          'tl.to("#s", {y: -60, opacity: 0, duration: 0.3}, 1.2);',
          'tl.fromTo("#s", {y: 60, opacity: 0}, {y: 0, opacity: 1, duration: 0.35}, 1.4);',
          'tl.set("#s", {innerHTML: "melhor"}, 1.4);']
    return html, js


@efeito("iris-reveal")
def _iris():
    html = ('<img class="foto" src="./assets/foto.jpg" style="filter:grayscale(1)" />'
            '<div id="iris" style="position:absolute;inset:0;overflow:hidden;clip-path:circle(0px at 50% 45%)">'
            '<img class="foto" src="./assets/foto.jpg" /></div>')
    js = ['tl.to("#iris", {clipPath: "circle(900px at 50% 45%)", duration: 1.2, ease: "power2.inOut"}, 0.3);']
    return html, js


@efeito("before-after-wipe")
def _wipe():
    html = ('<div class="caixa"></div><div class="caixa2"></div>'
            '<div class="c" style="top:600px;font-size:70px;font-weight:800;left:60px;right:auto;width:400px">Antes</div>'
            '<div class="c" style="top:600px;font-size:70px;font-weight:800;left:600px;right:auto;width:400px">Depois</div>'
            '<div id="div" style="position:absolute;top:0;bottom:0;left:50%;width:8px;background:#ffd400"></div>')
    js = ['tl.fromTo("#div", {left: "0%"}, {left: "50%", duration: 1.0, ease: "power2.inOut"}, 0.3);']
    return html, js


@efeito("cta-close")
def _cta():
    html = ('<div class="c" id="a" style="top:820px;font-size:110px;font-weight:800">Baixe o app</div>'
            '<div class="pill" id="p">Comece agora</div>')
    js = ['tl.from("#a", {y: 80, opacity: 0, duration: 0.6, ease: "power3.out"}, 0.2);',
          'tl.from("#p", {scale: 0.6, opacity: 0, duration: 0.4, ease: "back.out(1.6)"}, 0.9);']
    return html, js


@efeito("logo-brand-close")
def _logo():
    html = ('<div class="c" id="m" style="top:820px;font-size:130px;font-weight:800">ÁFRICAS PLAY<span class="amar">.</span></div>'
            '<div class="c" id="tg" style="top:1020px;font-size:44px">Mídia, audiovisual e tecnologia</div>'
            '<div class="c" id="u" style="top:1100px;font-size:34px;letter-spacing:2px">africas.com.br</div>')
    js = ['tl.from("#m", {opacity: 0, y: 30, duration: 0.6, ease: "power2.out"}, 0.2);',
          'tl.from("#tg", {opacity: 0, duration: 0.5}, 0.9);',
          'tl.from("#u", {opacity: 0, duration: 0.5}, 1.3);']
    return html, js


def preparar_foto(destino):
    im = Image.open(FOTO).convert("RGB")
    w, h = im.size
    alvo = L / A
    if w / h > alvo:
        nova = int(h * alvo)
        x = (w - nova) // 2
        im = im.crop((x, 0, x + nova, h))
    else:
        nova = int(w / alvo)
        y = (h - nova) // 3
        im = im.crop((0, y, w, y + nova))
    im.resize((L, A), Image.LANCZOS).save(destino, quality=92)


def montar(nome, projeto):
    if os.path.isdir(projeto):
        shutil.rmtree(projeto)
    pasta = os.path.join(projeto, "assets")
    os.makedirs(pasta)
    shutil.copy(R.caminho_fonte("forte"), os.path.join(pasta, "poppins-forte.ttf"))
    preparar_foto(os.path.join(pasta, "foto.jpg"))
    html, js = EFEITOS[nome]()
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="efeito" data-start="0" data-duration="{DUR}" data-width="{L}" data-height="{A}">
  <div class="clip" data-start="0" data-duration="{DUR}" data-track-index="0">{html}</div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in js)}
    tl.to({{}}, {{duration: 0.01}}, {DUR - 0.01});
    window.__timelines.efeito = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(projeto, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)


def rodar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("erro: " + " ".join(cmd)[:120] + "\n" + (r.stderr or r.stdout)[-600:], flush=True)
        return False
    return True


def main():
    os.makedirs(QUADROS, exist_ok=True)
    hf = ["npx", "-y", "hyperframes@latest"]
    for nome in EFEITOS:
        projeto = os.path.join(SAIDA, f"projeto-{nome}")
        montar(nome, projeto)
        mp4 = os.path.join(SAIDA, f"{nome}.mp4")
        if not rodar(hf + ["render", "--output", mp4, "--fps", str(FPS), "--quality", "high"], cwd=projeto):
            continue
        png = os.path.join(QUADROS, f"{nome}.png")
        rodar(["ffmpeg", "-v", "error", "-y", "-ss", str(QUADRO_EM), "-i", mp4, "-frames:v", "1", "-vf", "scale=540:-1", png])
        print(f"[catalogo] quadro: {nome}", flush=True)


if __name__ == "__main__":
    main()
