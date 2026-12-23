# Teste de efeitos novos do HyperFrames (pedido por Washington em 23/12/2026). NÃO PUBLICA NADA.
# Três cenas com os equivalentes escolhidos no catálogo público (repositório heygen-com/hyperframes):
#   1) título em entrada de palavras (equivalente de "Walk-through text" e "Titlecard lockup");
#   2) número que conta até o valor + barras que sobem (equivalente de "Count up" e "Animated bar chart");
#   3) zoom de ênfase no rosto e frase em destaque (equivalente de "Punch-in zoom" / "Cinematic zoom").
# "Palavra atrás da cabeça" ainda não entra: depende da máscara da pessoa, a ser testada à parte.
# Usa a foto da decupagem do Calendário Afro (João Cândido), já conferida. Sem data e sem "hoje" dentro do vídeo.
# Saída: ensaio/efeitos-novos/efeitos-novos.mp4 (sem música e sem tela final, só para avaliar os efeitos).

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
PROJETO = os.path.join(SAIDA, "projeto")
T1, T2, T3 = 3.0, 4.0, 4.0
TOTAL = T1 + T2 + T3


def log(t):
    print(f"[efeitos-novos] {t}", flush=True)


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


def montar_html():
    if os.path.isdir(PROJETO):
        shutil.rmtree(PROJETO)
    pasta = os.path.join(PROJETO, "assets")
    os.makedirs(pasta)
    shutil.copy(R.caminho_fonte("forte"), os.path.join(pasta, "poppins-forte.ttf"))
    preparar_foto(os.path.join(pasta, "foto.jpg"))

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family: "Poppins"; src: url("./assets/poppins-forte.ttf"); }}
html, body {{ margin: 0; background: #0b0b0b; }}
#root {{ position: relative; width: {L}px; height: {A}px; overflow: hidden; font-family: "Poppins", sans-serif; color: #ffffff; }}
.clip {{ position: absolute; inset: 0; }}
.fundo {{ position: absolute; inset: 0; background: #0b0b0b; }}
.titulo {{ position: absolute; left: 60px; right: 60px; top: 760px; font-size: 130px; line-height: 1.02; font-weight: 800; text-align: center; }}
.linha {{ display: block; }}
.selo {{ position: absolute; left: 60px; top: 560px; background: #ffd400; color: #0b0b0b; font-size: 40px; font-weight: 800; padding: 10px 22px; }}
.numero {{ position: absolute; left: 60px; right: 60px; top: 700px; text-align: center; font-size: 150px; font-weight: 800; color: #ffd400; }}
.legenda {{ position: absolute; left: 60px; right: 60px; top: 900px; text-align: center; font-size: 56px; font-weight: 500; }}
.barras {{ position: absolute; left: 180px; bottom: 360px; display: flex; align-items: flex-end; gap: 60px; }}
.barra {{ width: 120px; background: #ffffff; height: 1px; }}
.foto {{ position: absolute; left: 0; top: 0; width: {L}px; height: 1350px; object-fit: cover; }}
.frase {{ position: absolute; left: 60px; right: 60px; bottom: 260px; font-size: 110px; font-weight: 800; text-align: center; color: #ffd400; }}
</style>
</head>
<body>
<div id="root" data-composition-id="efeitos-novos" data-start="0" data-duration="{TOTAL}" data-width="{L}" data-height="{A}">
  <div id="c1" class="clip" data-start="0" data-duration="{T1}" data-track-index="0">
    <div class="fundo"></div>
    <div class="selo" id="s1">TESTE</div>
    <div class="titulo"><span class="linha" id="t1">Efeitos novos</span><span class="linha" id="t2">no Áfricas Play</span></div>
  </div>
  <div id="c2" class="clip" data-start="{T1}" data-duration="{T2}" data-track-index="0">
    <div class="fundo"></div>
    <div class="numero" id="num">0</div>
    <div class="legenda" id="leg">pessoas atendidas</div>
    <div class="barras">
      <div class="barra" id="b1" style="height:260px"></div>
      <div class="barra" id="b2" style="height:420px"></div>
      <div class="barra" id="b3" style="height:580px"></div>
    </div>
  </div>
  <div id="c3" class="clip" data-start="{T1 + T2}" data-duration="{T3}" data-track-index="0">
    <img class="foto" id="foto" src="./assets/foto.jpg" alt="" />
    <div class="frase" id="fr">Liberdade</div>
  </div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    tl.from("#s1", {{ x: -60, opacity: 0, duration: 0.4, ease: "power3.out" }}, 0.1);
    tl.from("#t1", {{ y: 90, opacity: 0, duration: 0.55, ease: "power3.out" }}, 0.35);
    tl.from("#t2", {{ y: 90, opacity: 0, duration: 0.55, ease: "power3.out" }}, 0.6);
    tl.to({{}}, {{ duration: 0.01 }}, {T1 + T2 + T3 - 0.01});
    const cont = {{ v: 0 }};
    tl.to(cont, {{ v: 1000000, duration: 2.2, ease: "power1.out",
      onUpdate: function () {{ document.getElementById("num").textContent = Math.round(cont.v).toLocaleString("pt-BR"); }} }}, {T1 + 0.2});
    tl.from("#leg", {{ y: 40, opacity: 0, duration: 0.45, ease: "power2.out" }}, {T1 + 0.6});
    tl.fromTo("#b1", {{ scaleY: 0 }}, {{ scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)" }}, {T1 + 0.8});
    tl.fromTo("#b2", {{ scaleY: 0 }}, {{ scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)" }}, {T1 + 1.0});
    tl.fromTo("#b3", {{ scaleY: 0 }}, {{ scaleY: 1, transformOrigin: "bottom", duration: 0.5, ease: "back.out(1.4)" }}, {T1 + 1.2});
    tl.fromTo("#foto", {{ scale: 1.0 }}, {{ scale: 1.16, transformOrigin: "50% 30%", duration: {T3}, ease: "power1.in" }}, {T1 + T2});
    tl.from("#fr", {{ scale: 0.4, opacity: 0, duration: 0.35, ease: "back.out(1.6)" }}, {T1 + T2 + 0.5});
    window.__timelines["efeitos-novos"] = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(PROJETO, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    log(f"Projeto montado: {TOTAL:g}s")


def rodar(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        log("erro: " + " ".join(cmd)[:120] + "\n" + (r.stderr or r.stdout)[-800:])
        raise SystemExit(1)
    return r


def main():
    os.makedirs(SAIDA, exist_ok=True)
    montar_html()
    hf = ["npx", "-y", "hyperframes@latest"]
    subprocess.run(hf + ["lint"], cwd=PROJETO)
    final = os.path.join(SAIDA, "efeitos-novos.mp4")
    rodar(hf + ["render", "--output", final, "--fps", str(FPS), "--quality", "high"], cwd=PROJETO)
    log(f"pronto: {final}")


if __name__ == "__main__":
    main()
