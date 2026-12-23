# Teste de efeitos novos do HyperFrames (pedido por Washington em 23/12/2026). NÃO PUBLICA NADA.
# Um vídeo separado para cada efeito, para ver um de cada vez:
#   titulo: título em entrada de palavras (equivalente de "Walk-through text" / "Titlecard lockup");
#   numero: número que conta até o valor + barras que sobem (equivalente de "Count up" / "Animated bar chart");
#   zoom:   zoom lento na foto + palavra em destaque (equivalente de "Punch-in zoom" / "Cinematic zoom").
# "Palavra atrás da cabeça" ainda não entra: depende da máscara da pessoa, a ser testada à parte.
# Usa a foto da decupagem do Calendário Afro (João Cândido), já conferida. Sem data e sem "hoje" dentro do vídeo.
# Saída: ensaio/efeitos-novos/<efeito>.mp4 (vertical, sem música e sem tela final, só para avaliar).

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
SAIDA = os.path.join(RAIZ, "ensaio", "efeitos-novos")
DUR = {"titulo": 4.0, "numero": 4.5, "zoom": 4.0}

CSS = f"""
@font-face {{ font-family: "Poppins"; src: url("./assets/poppins-forte.ttf"); }}
html, body {{ margin: 0; background: #0b0b0b; }}
#root {{ position: relative; width: {L}px; height: {A}px; overflow: hidden; font-family: "Poppins", sans-serif; color: #ffffff; }}
.clip {{ position: absolute; inset: 0; }}
.fundo {{ position: absolute; inset: 0; background: #0b0b0b; }}
.selo {{ position: absolute; left: 60px; top: 560px; background: #ffd400; color: #0b0b0b; font-size: 40px; font-weight: 800; padding: 10px 22px; }}
.titulo {{ position: absolute; left: 60px; right: 60px; top: 760px; font-size: 130px; line-height: 1.02; font-weight: 800; text-align: center; }}
.linha {{ display: block; }}
.numero {{ position: absolute; left: 60px; right: 60px; top: 700px; text-align: center; font-size: 150px; font-weight: 800; color: #ffd400; }}
.legenda {{ position: absolute; left: 60px; right: 60px; top: 900px; text-align: center; font-size: 56px; font-weight: 500; }}
.barras {{ position: absolute; left: 180px; bottom: 360px; display: flex; align-items: flex-end; gap: 60px; }}
.barra {{ width: 120px; background: #ffffff; height: 1px; }}
.foto {{ position: absolute; left: 0; top: 0; width: {L}px; height: 1350px; object-fit: cover; }}
.frase {{ position: absolute; left: 60px; right: 60px; bottom: 260px; font-size: 110px; font-weight: 800; text-align: center; color: #ffd400; }}
"""


def preparar_foto(destino):
    im = Image.open(FOTO).convert("RGB")
    w, h = im.size
    alvo = L / 1350
    if w / h > alvo:
        nova = int(h * alvo)
        x = (w - nova) // 2
        im = im.crop((x, 0, x + nova, h))
    else:
        nova = int(w / alvo)
        y = (h - nova) // 3
        im = im.crop((0, y, w, y + nova))
    im.resize((L, 1350), Image.LANCZOS).save(destino, quality=92)


def cena(nome):
    """Devolve (marcação da cena, linhas do GSAP) do efeito, sem deslocamento de tempo."""
    d = DUR[nome]
    if nome == "titulo":
        clip = f"""
  <div class="clip" data-start="0" data-duration="{d}" data-track-index="0">
    <div class="fundo"></div>
    <div class="selo" id="s1">TESTE</div>
    <div class="titulo"><span class="linha" id="t1">Efeitos novos</span><span class="linha" id="t2">no Áfricas Play</span></div>
  </div>"""
        js = ['tl.from("#s1", {x: -60, opacity: 0, duration: 0.4, ease: "power3.out"}, 0.1);',
              'tl.from("#t1", {y: 90, opacity: 0, duration: 0.55, ease: "power3.out"}, 0.35);',
              'tl.from("#t2", {y: 90, opacity: 0, duration: 0.55, ease: "power3.out"}, 0.6);']
    elif nome == "numero":
        clip = f"""
  <div class="clip" data-start="0" data-duration="{d}" data-track-index="0">
    <div class="fundo"></div>
    <div class="numero" id="num">0</div>
    <div class="legenda" id="leg">pessoas atendidas</div>
    <div class="barras">
      <div class="barra" id="b1" style="height:260px"></div>
      <div class="barra" id="b2" style="height:420px"></div>
      <div class="barra" id="b3" style="height:580px"></div>
    </div>
  </div>"""
        js = ['const cont = {v: 0};',
              'tl.to(cont, {v: 1000000, duration: 2.2, ease: "power1.out", onUpdate: function () {'
              'document.getElementById("num").textContent = Math.round(cont.v).toLocaleString("pt-BR"); }}, 0.2);',
              'tl.from("#leg", {y: 40, opacity: 0, duration: 0.45, ease: "power2.out"}, 0.6);',
              'tl.fromTo("#b1", {scaleY: 0}, {scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)"}, 0.8);',
              'tl.fromTo("#b2", {scaleY: 0}, {scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)"}, 1.0);',
              'tl.fromTo("#b3", {scaleY: 0}, {scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)"}, 1.2);']
    else:
        clip = f"""
  <div class="clip" data-start="0" data-duration="{d}" data-track-index="0">
    <img class="foto" id="foto" src="./assets/foto.jpg" alt="" />
    <div class="frase" id="fr">Liberdade</div>
  </div>"""
        js = [f'tl.fromTo("#foto", {{scale: 1.0}}, {{scale: 1.16, transformOrigin: "50% 30%", duration: {d}, ease: "power1.in"}}, 0);',
              'tl.from("#fr", {scale: 0.4, opacity: 0, duration: 0.35, ease: "back.out(1.6)"}, 0.5);']
    return clip, js


def montar(nome, projeto):
    if os.path.isdir(projeto):
        shutil.rmtree(projeto)
    pasta = os.path.join(projeto, "assets")
    os.makedirs(pasta)
    shutil.copy(R.caminho_fonte("forte"), os.path.join(pasta, "poppins-forte.ttf"))
    preparar_foto(os.path.join(pasta, "foto.jpg"))
    clip, js = cena(nome)
    d = DUR[nome]
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="efeito" data-start="0" data-duration="{d}" data-width="{L}" data-height="{A}">{clip}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in js)}
    tl.to({{}}, {{duration: 0.01}}, {d - 0.01});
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
        print("erro: " + " ".join(cmd)[:120] + "\n" + (r.stderr or r.stdout)[-800:], flush=True)
        raise SystemExit(1)
    return r


def main():
    os.makedirs(SAIDA, exist_ok=True)
    hf = ["npx", "-y", "hyperframes@latest"]
    for nome in DUR:
        projeto = os.path.join(SAIDA, f"projeto-{nome}")
        montar(nome, projeto)
        subprocess.run(hf + ["lint"], cwd=projeto)
        final = os.path.join(SAIDA, f"{nome}.mp4")
        rodar(hf + ["render", "--output", final, "--fps", str(FPS), "--quality", "high"], cwd=projeto)
        print(f"[efeitos-novos] pronto: {nome}.mp4", flush=True)


if __name__ == "__main__":
    main()
