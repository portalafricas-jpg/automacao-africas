# Teste de efeitos de câmera e transições (pedido por Washington em 29/11/2026). NÃO PUBLICA NADA.
# Usa as técnicas das skills oficiais do HyperFrames (HeyGen, gratuitas):
#   - zoom lento estilo Ken Burns e aproximação no rosto (references/motion.md da skill hyperframes);
#   - transições da skill cut-the-curve: zoom-through, cut-the-curve, corte com desfoque (rack-focus)
#     e zoom-through inverso (só no momento de virada da história).
# Episódio de teste: Calendário Afro, João Cândido (fotos e legendas já conferidas na decupagem do episódio).
# Sai um vídeo vertical (Reels/Shorts/TikTok) em -14 LUFS, guardado no galho midia para a prévia na conversa.

import html
import json
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from PIL import Image, ImageFilter  # noqa: E402

import redes as R  # noqa: E402
import tratamento_foto as T  # noqa: E402

L, A, FPS = 1080, 1920, 30
EP = os.path.join(RAIZ, "calendario", "2026-12", "06-joao-candido")
FOTOS = os.path.join(EP, "imagens")
SAIDA = os.path.join(RAIZ, "ensaio", "efeitos")
PROJETO = os.path.join(RAIZ, "ensaio", "efeitos-projeto")
MUSICA = os.path.join(RAIZ, "musicas", "afrobeat-3.mp3")
FOTO_A = 1250            # altura da área da foto (em cima); embaixo fica o preto leve com o texto
SOBRA = 1.5              # foto preparada 1,5x maior que a tela, para o zoom não perder nitidez

# Cada cena: foto (com a legenda já conferida na decupagem), movimento de câmera e texto do roteiro aprovado.
# "pessoa": nome que tem de aparecer no arquivo da foto (conferência foto × nome).
CENAS = [
    {"id": "s2", "foto": "20_Jo_o_C_ndido_1910.jpg", "pessoa": "Jo_o_C_ndido", "mov": "aproxima",
     "origem": "50% 32%", "rotulo": "João Cândido · 1910",
     "selo": "CALENDÁRIO AFRO", "t1": "JOÃO CÂNDIDO", "t2": "o Almirante Negro", "dur": 4.8},
    {"id": "s3", "foto": "07_Jornal_Correio_da_Manh_em_24_de_novembro_de_1910.jpg", "pessoa": None,
     "mov": "passeia", "origem": "50% 30%", "rotulo": "Correio da Manhã · 24 de novembro de 1910",
     "selo": "NOVEMBRO DE 1910", "t1": "Mais de 2.300 marinheiros", "t2": "tomaram os navios", "dur": 4.8},
    {"id": "s4", "foto": "23_Brazilian_battleship_Minas_Geraes_firing_a_broadside.jpg", "pessoa": None,
     "mov": "aproxima", "origem": "40% 45%", "rotulo": "Canhões do Minas Geraes em teste · 1909",
     "selo": "A REVOLTA DA CHIBATA", "t1": "Os canhões apontados", "t2": "para a capital do país", "dur": 4.2},
    {"id": "s5", "foto": "05_Jo_o_C_ndido_lendo_o_manifesto_da_Revolta_da_Chibata.jpg", "pessoa": "Jo_o_C_ndido",
     "mov": "aproxima", "origem": "62% 30%", "rotulo": "João Cândido (à direita) lê o manifesto · 1910",
     "selo": "O QUE ELES QUERIAM", "t1": "O fim da chibata,", "t2": "comida digna e salário justo", "dur": 5.0},
    {"id": "s6", "foto": "11_Jo_o_C_ndido_1963.jpg", "pessoa": "Jo_o_C_ndido", "mov": "lento",
     "origem": "45% 25%", "rotulo": "João Cândido · 1963 · Arquivo Nacional",
     "selo": "O ALMIRANTE NEGRO", "t1": "Morreu em 1969, aos 89 anos,", "t2": "sem o reconhecimento que merecia",
     "dur": 5.4},
]
T_GANCHO, T_FINAL = 3.6, 4.2
# Transição de SAÍDA de cada cena (a da última foto leva para a tela final)
SAIDAS = ["zoom", "curva-esq", "foco", "curva-esq", "zoom-inverso", "curva-cima"]


def log(t):
    print(t, flush=True)


def rodar(cmd, **kw):
    log("$ " + " ".join(cmd))
    return subprocess.run(cmd, check=True, **kw)


def e(t):
    return html.escape(t, quote=True)


# ---------------- Fotos ----------------
def conferir_fotos():
    erros = []
    for c in CENAS:
        caminho = os.path.join(FOTOS, c["foto"])
        if not os.path.exists(caminho):
            erros.append(f"foto não encontrada: {c['foto']}")
        if c["pessoa"] and c["pessoa"] not in c["foto"]:
            erros.append(f"{c['foto']} não corresponde a {c['pessoa']}")
    if erros:
        raise SystemExit("CONFERÊNCIA FOTO × NOME FALHOU:\n" + "\n".join(erros))
    log("Conferência foto × nome: ok (todas as fotos de João Cândido vêm da pasta do episódio com o nome dele)")


def recorte_foco(img, largura, altura, origem):
    """Recorte sem distorcer, centrado no ponto de foco (para fotos sem rosto ou panorâmicas)."""
    fx, fy = [float(v.strip("%")) / 100 for v in origem.split()]
    esc = max(largura / img.width, altura / img.height)
    nova = img.resize((int(img.width * esc) + 1, int(img.height * esc) + 1), Image.LANCZOS)
    x = int(max(0, min(nova.width - largura, fx * nova.width - largura / 2)))
    y = int(max(0, min(nova.height - altura, fy * nova.height - altura / 2)))
    return nova.crop((x, y, x + largura, y + altura))


def preparar(c, destino):
    img = T.tratar(Image.open(os.path.join(FOTOS, c["foto"])).convert("RGB"), historica=True)
    if c["mov"] == "passeia":   # jornal largo: a câmera passeia da esquerda para a direita
        largura, altura = int(1700 * SOBRA), int(FOTO_A * SOBRA)
        final = recorte_foco(img, largura, altura, "50% 25%")
    elif c["pessoa"]:           # foto de gente: rosto centralizado (foco na pessoa negra)
        final = T.recortar(img, int(L * SOBRA), int(FOTO_A * SOBRA), topo=0.30)
    else:
        final = recorte_foco(img, int(L * SOBRA), int(FOTO_A * SOBRA), c["origem"])
    final = final.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3))
    final.save(destino, quality=92)


# ---------------- HTML ----------------
CSS = """
@font-face { font-family: 'Poppins'; font-weight: 800; src: url('./assets/poppins-extra.ttf'); }
@font-face { font-family: 'Poppins'; font-weight: 700; src: url('./assets/poppins-forte.ttf'); }
@font-face { font-family: 'Poppins'; font-weight: 500; src: url('./assets/poppins-media.ttf'); }
html, body { margin: 0; background: #0e0e0e; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0e0e0e;
        font-family: 'Poppins', sans-serif; color: #fff; }
.clip { position: absolute; inset: 0; overflow: hidden; background: #0e0e0e; }
.seam { position: absolute; inset: 0; transform-origin: 50% 40%; }
.barra { position: absolute; left: 0; top: 0; width: 1080px; height: 14px; background: #ffcc00; z-index: 9; }
.janela { position: absolute; left: 0; top: 0; width: 1080px; height: 1250px; overflow: hidden; }
.cam { position: absolute; left: 0; top: 0; width: 1080px; height: 1250px; }
.cam.larga { width: 1700px; }
.cam img { width: 100%; height: 100%; display: block; }
.preto-leve { position: absolute; inset: 0;
              background: linear-gradient(180deg, rgba(30,27,25,0) 0px, rgba(30,27,25,0) 780px,
                                          rgba(30,27,25,.88) 1110px, #1e1b19 1250px, #1e1b19 1920px); }
.rotulo { position: absolute; left: 90px; top: 1150px; font-weight: 500; font-size: 30px; color: #cfcfcf; }
.texto { position: absolute; left: 90px; right: 110px; top: 1260px; }
.selo { display: inline-block; background: #ffcc00; color: #0e0e0e; font-weight: 800; font-size: 34px;
        padding: 6px 22px; border-radius: 10px; letter-spacing: 1px; }
.t1 { font-weight: 800; font-size: 82px; line-height: 1.06; margin-top: 30px; }
.t2 { font-weight: 800; font-size: 66px; line-height: 1.1; color: #ffcc00; margin-top: 10px; }
.gancho { position: absolute; left: 90px; right: 90px; top: 640px; }
.n250 { font-weight: 800; font-size: 330px; line-height: .95; color: #ffcc00; }
.chib { font-weight: 800; font-size: 120px; line-height: 1; letter-spacing: 2px; }
.sub { font-weight: 700; font-size: 54px; line-height: 1.25; margin-top: 40px; color: #ddd; }
.logo { position: absolute; left: 90px; top: 1640px; width: 300px; }
.caixa-app { position: absolute; left: 90px; right: 90px; top: 520px; border: 6px solid #ffcc00;
             border-radius: 34px; padding: 60px 56px 70px; background: #141414; }
.caixa-app .a1 { font-weight: 800; font-size: 132px; line-height: 1; }
.caixa-app .a2 { font-weight: 800; font-size: 132px; line-height: 1; color: #ffcc00; }
.caixa-app .a3 { font-weight: 700; font-size: 48px; margin-top: 30px; line-height: 1.25; }
.lojas { display: flex; gap: 24px; margin-top: 50px; }
.loja { height: 120px; padding: 0 30px; border-radius: 22px; background: #000; border: 4px solid #c8c8c8;
        display: flex; flex-direction: column; justify-content: center; }
.loja .s1 { font-weight: 500; font-size: 24px; color: #c8c8c8; }
.loja .s2 { font-weight: 800; font-size: 42px; line-height: 1.1; }
.site { position: absolute; left: 90px; top: 1330px; font-weight: 800; font-size: 64px; }
.site b { color: #ffcc00; }
"""


def saida_tl(tipo, cena, fim):
    """Transição de saída (skill cut-the-curve). O corte seco acontece em `fim`; a cena seguinte faz a entrada."""
    s, c = f"#{cena}-seam", f"#{cena}"
    if tipo == "zoom":            # zoom-through: tudo cresce em direção à câmera
        return [f'tl.to("{s}", {{scale: 1.2, filter: "blur(18px)", duration: 0.2, ease: "power3.in"}}, {fim - 0.2:.2f});',
                f'tl.to("{c}", {{opacity: 0.15, duration: 0.2, ease: "none"}}, {fim - 0.2:.2f});']
    if tipo == "zoom-inverso":    # zoom-through inverso: a cena recua (momento de virada)
        return [f'tl.to("{s}", {{scale: 0.8, filter: "blur(18px)", duration: 0.22, ease: "power3.in"}}, {fim - 0.22:.2f});',
                f'tl.to("{c}", {{opacity: 0.15, duration: 0.22, ease: "none"}}, {fim - 0.22:.2f});']
    if tipo.startswith("curva"):  # cut-the-curve: desliza ~12% da tela e corta no meio do movimento
        eixo, val = ("x", -230) if tipo == "curva-esq" else ("y", -230)
        return [f'tl.to("{s}", {{{eixo}: {val}, duration: 0.32, ease: "power4.in"}}, {fim - 0.32:.2f});',
                f'tl.to("{c}", {{opacity: 0.35, duration: 0.24, ease: "none"}}, {fim - 0.32:.2f});']
    if tipo == "foco":            # rack-focus: a foto fica inteira e perde o foco; o corte some no desfoque
        return [f'tl.to("{s}", {{scale: 1.06, filter: "blur(12px)", duration: 0.3, ease: "power2.in"}}, {fim - 0.3:.2f});']
    return []


def entrada_tl(tipo, cena, ini):
    """Entrada da cena seguinte, espelhando a saída da anterior (mesma velocidade no corte)."""
    s, c = f"#{cena}-seam", f"#{cena}"
    if tipo == "zoom":
        return [f'tl.fromTo("{s}", {{scale: 0.75, filter: "blur(18px)"}}, {{scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out"}}, {ini:.2f});',
                f'tl.fromTo("{c}", {{opacity: 0.15}}, {{opacity: 1, duration: 0.5, ease: "expo.out"}}, {ini:.2f});']
    if tipo == "zoom-inverso":
        return [f'tl.fromTo("{s}", {{scale: 1.25, filter: "blur(18px)"}}, {{scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out"}}, {ini:.2f});',
                f'tl.fromTo("{c}", {{opacity: 0.15}}, {{opacity: 1, duration: 0.5, ease: "expo.out"}}, {ini:.2f});']
    if tipo.startswith("curva"):
        eixo = "x" if tipo == "curva-esq" else "y"
        return [f'tl.fromTo("{s}", {{{eixo}: 230}}, {{{eixo}: 0, duration: 0.36, ease: "power4.out"}}, {ini:.2f});',
                f'tl.fromTo("{c}", {{opacity: 0.35}}, {{opacity: 1, duration: 0.2, ease: "none"}}, {ini:.2f});']
    if tipo == "foco":
        return [f'tl.fromTo("{s}", {{scale: 1.06, filter: "blur(12px)"}}, {{scale: 1, filter: "blur(0px)", duration: 0.4, ease: "power2.out"}}, {ini:.2f});']
    return []


def camera_tl(c, ini, dur):
    """Movimento de câmera dentro da cena (Ken Burns): sempre no invólucro, nunca na imagem."""
    cam = f"#{c['id']}-cam"
    if c["mov"] == "aproxima":    # aproximação lenta no rosto / no ponto forte
        return [f'tl.fromTo("{cam}", {{scale: 1.0}}, {{scale: 1.16, duration: {dur:.2f}, ease: "sine.inOut"}}, {ini:.2f});']
    if c["mov"] == "lento":       # o mais lento de todos: o momento da emoção
        return [f'tl.fromTo("{cam}", {{scale: 1.0}}, {{scale: 1.10, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});']
    if c["mov"] == "passeia":     # passeio pela manchete do jornal, da esquerda para a direita
        return [f'tl.fromTo("{cam}", {{x: 0, scale: 1.0}}, {{x: -620, scale: 1.05, duration: {dur:.2f}, ease: "sine.inOut"}}, {ini:.2f});']
    return []


def texto_tl(cid, ini):
    """Entrada em cascata (waterfall entry): selo, linha 1, linha 2, cada um um pouco depois."""
    return [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.35:.2f});',
            f'tl.from("#{cid}-t1", {{y: 50, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.5:.2f});',
            f'tl.from("#{cid}-t2", {{y: 50, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.68:.2f});',
            f'tl.from("#{cid}-rot", {{opacity: 0, duration: 0.6, ease: "none"}}, {ini + 0.9:.2f});']


def montar_html():
    if os.path.isdir(PROJETO):
        shutil.rmtree(PROJETO)
    pasta = os.path.join(PROJETO, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    for c in CENAS:
        preparar(c, os.path.join(pasta, f"{c['id']}.jpg"))
        shutil.copy(os.path.join(pasta, f"{c['id']}.jpg"), os.path.join(SAIDA, f"foto-{c['id']}.jpg"))

    cenas, tl, t = [], [], 0.0
    # Cena 1: gancho "250 chibatadas" (entrada em cascata)
    cenas.append(f"""
    <div id="s1" class="clip" data-start="0" data-duration="{T_GANCHO}" data-track-index="0">
      <div id="s1-seam" class="seam">
        <div class="barra"></div>
        <div class="gancho">
          <div id="g1" class="n250">250</div>
          <div id="g2" class="chib">CHIBATADAS</div>
          <div id="g3" class="sub">O castigo que acendeu uma das maiores revoltas da história do Brasil</div>
        </div>
      </div>
    </div>""")
    tl += ['tl.from("#g1", {y: 80, opacity: 0, duration: 0.6, ease: "expo.out"}, 0.15);',
           'tl.from("#g2", {y: 60, opacity: 0, duration: 0.5, ease: "power3.out"}, 0.45);',
           'tl.from("#g3", {y: 40, opacity: 0, duration: 0.5, ease: "power3.out"}, 0.8);',
           f'tl.fromTo("#g1", {{scale: 1}}, {{scale: 1.06, duration: {T_GANCHO - 0.6:.2f}, ease: "none"}}, 0.6);']
    t = T_GANCHO
    tl += saida_tl(SAIDAS[0], "s1", t)

    for i, c in enumerate(CENAS):
        ini, dur, cid = round(t, 2), c["dur"], c["id"]
        larga = " larga" if c["mov"] == "passeia" else ""
        cenas.append(f"""
    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div id="{cid}-seam" class="seam">
        <div class="janela"><div id="{cid}-cam" class="cam{larga}" style="transform-origin: {c['origem']};">
          <img src="./assets/{cid}.jpg" alt="{e(c['rotulo'])}" /></div></div>
        <div class="preto-leve"></div>
        <div class="barra"></div>
        <div id="{cid}-rot" class="rotulo">{e(c['rotulo'])}</div>
        <div class="texto">
          <div id="{cid}-selo" class="selo">{e(c['selo'])}</div>
          <div id="{cid}-t1" class="t1">{e(c['t1'])}</div>
          <div id="{cid}-t2" class="t2">{e(c['t2'])}</div>
        </div>
      </div>
    </div>""")
        tl += entrada_tl(SAIDAS[i], cid, ini)
        tl += camera_tl(c, ini, dur)
        tl += texto_tl(cid, ini)
        t += dur
        tl += saida_tl(SAIDAS[i + 1], cid, t)

    # Tela final: BAIXE O APP
    ini = round(t, 2)
    cenas.append(f"""
    <div id="s7" class="clip" data-start="{ini}" data-duration="{T_FINAL}" data-track-index="0">
      <div id="s7-seam" class="seam">
        <div class="barra"></div>
        <div class="caixa-app">
          <div id="a1" class="a1">BAIXE</div>
          <div id="a2" class="a2">O APP</div>
          <div id="a3" class="a3">Histórias como a de João Cândido estão todos os dias no Áfricas Play</div>
          <div class="lojas">
            <div id="lg" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
            <div id="la" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
          </div>
        </div>
        <div id="site" class="site">app.<b>africas</b>.com.br</div>
        <img class="logo" src="./assets/logo.png" alt="Áfricas Play" />
      </div>
    </div>""")
    tl += entrada_tl(SAIDAS[-1], "s7", ini)
    tl += ['tl.from("#a1", {x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}, %.2f);' % (ini + 0.3),
           'tl.from("#a2", {x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}, %.2f);' % (ini + 0.45),
           'tl.from("#a3", {opacity: 0, duration: 0.4}, %.2f);' % (ini + 0.65),
           'tl.from("#lg", {y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}, %.2f);' % (ini + 0.85),
           'tl.from("#la", {y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}, %.2f);' % (ini + 1.0),
           'tl.from("#site", {y: 40, opacity: 0, duration: 0.45, ease: "power2.out"}, %.2f);' % (ini + 1.15)]
    total = round(t + T_FINAL, 2)

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="efeitos" data-start="0" data-duration="{total}" data-width="{L}" data-height="{A}">
  {''.join(cenas)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total - 0.01});
    window.__timelines.efeitos = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(PROJETO, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    log(f"Projeto montado: {total}s")
    return total


def normalizar_volume(entrada, saida):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", entrada, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    filtro = ("loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:"
              "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**d)
    rodar(["ffmpeg", "-y", "-v", "error", "-i", entrada, "-c:v", "copy", "-af", filtro, "-ar", "48000",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", saida])


def duracao(arq, tipo):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", tipo, "-show_entries", "stream=duration",
                        "-of", "csv=p=0", arq], capture_output=True, text=True)
    return float(r.stdout.strip().split("\n")[0])


def main():
    os.makedirs(SAIDA, exist_ok=True)
    conferir_fotos()
    total = montar_html()
    hf = ["npx", "-y", "hyperframes@latest"]
    subprocess.run(hf + ["lint"], cwd=PROJETO)
    mudo = os.path.join(SAIDA, "mudo.mp4")
    rodar(hf + ["render", "--output", mudo, "--fps", str(FPS), "--quality", "high"], cwd=PROJETO)
    bruto = os.path.join(SAIDA, "bruto.mp4")
    rodar(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", MUSICA, "-filter_complex",
           f"[1:a]atrim=0:{total},volume=0.55,afade=t=in:d=0.6,afade=t=out:st={total - 2.0}:d=2.0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-t", str(total), bruto])
    final = os.path.join(SAIDA, "teste-efeitos-joao-candido.mp4")
    normalizar_volume(bruto, final)
    for a in (mudo, bruto):
        os.remove(a)
    dv, da = duracao(final, "v:0"), duracao(final, "a:0")
    rel = (f"Teste de efeitos (HyperFrames + skills cut-the-curve e Ken Burns)\n"
           f"Duração: imagem {dv:.2f}s, som {da:.2f}s (diferença {abs(dv - da):.2f}s)\n"
           f"Foto × nome: ok\nTransições: {', '.join(SAIDAS)}\n")
    with open(os.path.join(SAIDA, "relatorio.txt"), "w", encoding="utf-8") as f:
        f.write(rel)
    log(rel)
    if abs(dv - da) > 0.3:
        raise SystemExit("Imagem e som com durações diferentes")


if __name__ == "__main__":
    main()
