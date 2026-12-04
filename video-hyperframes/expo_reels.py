# Reels/Short da campanha da Expo África Brasil no padrão do manual de vídeo (HyperFrames, Ken Burns,
# cut-the-curve, textos em cascata, tela final BAIXE O APP). Pedido de Washington em 01/12/2026, depois que
# o Reels de slides ficou abaixo do padrão. Uso: python video-hyperframes/expo_reels.py 2026-12-02
# Gera campanhas/expo/<dia>/reels.mp4 (o workflow guarda no galho midia). NÃO PUBLICA NADA.

import html, json, os, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from PIL import Image, ImageFilter, ImageEnhance  # noqa: E402
import redes as R  # noqa: E402

L, A, FPS = 1080, 1920, 30
DIA = sys.argv[1] if len(sys.argv) > 1 else "2026-12-02"
CAMPANHA = sys.argv[2] if len(sys.argv) > 2 else "expo"   # ex.: expo-dia2 (04/12/2026)
YOUTUBE = "--youtube" in sys.argv   # tela final do Short: sem "Comente APP" (link não é clicável)
PASTA = os.path.join(RAIZ, "campanhas", CAMPANHA, DIA)
CFG = json.load(open(os.path.join(PASTA, "video.json"), encoding="utf-8"))
SAIDA = os.path.join(RAIZ, "ensaio", "expo-reels")
PROJETO = os.path.join(RAIZ, "ensaio", "expo-reels-projeto")
MUSICA = os.path.join(RAIZ, "musicas", CFG.get("musica", "afrobeat-2.mp3"))
FOTO_A = 1250
CENAS = CFG["cenas"]
T_GANCHO, T_FINAL = 3.4, 4.2
SAIDAS = CFG.get("saidas", ["zoom"] + ["curva-esq", "foco", "curva-esq", "zoom-inverso", "curva-cima"][:len(CENAS)])


def log(t):
    print(t, flush=True)


def rodar(cmd, **kw):
    log("$ " + " ".join(cmd))
    return subprocess.run(cmd, check=True, **kw)


def e(t):
    return html.escape(t, quote=True)


def conferir_fotos():
    erros = []
    for c in CENAS:
        if not os.path.exists(os.path.join(PASTA, c["card"])):
            erros.append(f"card não encontrado: {c['card']}")
        if c["chave"] not in c["card"]:
            erros.append(f"{c['card']} não corresponde a {c['t1']}")
    if erros:
        raise SystemExit("CONFERÊNCIA FOTO × NOME FALHOU:\n" + "\n".join(erros))
    log("Conferência foto × nome: ok (cards oficiais da Expo, com o nome da pessoa no arquivo)")


def preparar(c, destino):
    """Manual 5.3: foto em pé/pequena = moldura nítida sobre a mesma foto ampliada e desfocada."""
    card = Image.open(os.path.join(PASTA, c["card"])).convert("RGB")
    pessoa = card.crop(tuple(c["recorte"])) if c.get("recorte") else card
    W, H = int(L * 1.3), int(FOTO_A * 1.3)
    esc = max(W / pessoa.width, H / pessoa.height)
    fundo = pessoa.resize((int(pessoa.width * esc) + 1, int(pessoa.height * esc) + 1), Image.LANCZOS)
    fundo = fundo.crop(((fundo.width - W) // 2, 0, (fundo.width - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(36))
    fundo = ImageEnhance.Brightness(fundo).enhance(0.55)
    alt = int(H * 0.92)
    nit = pessoa.resize((int(pessoa.width * alt / pessoa.height), alt), Image.LANCZOS)
    nit = nit.filter(ImageFilter.UnsharpMask(radius=1.4, percent=60, threshold=2))
    nit = ImageEnhance.Contrast(nit).enhance(1.06)
    fundo.paste(nit, ((W - nit.width) // 2, H - alt))
    fundo.save(destino, quality=93)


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
.final-txt { position: absolute; left: 110px; right: 110px; top: 560px; }
.final-txt .f1 { font-weight: 700; font-size: 74px; line-height: 1.2; }
.final-txt .f2 { font-weight: 800; font-size: 150px; line-height: 1; margin-top: 50px; }
.final-txt .f3 { font-weight: 800; font-size: 280px; line-height: .95; color: #ffcc00; }
.final-txt .f4 { font-weight: 700; font-size: 56px; margin-top: 40px; }
.final-logo { position: absolute; left: 110px; top: 300px; width: 420px; }
.lojas-final { position: absolute; left: 110px; top: 1480px; width: 860px; height: 150px; overflow: hidden; }
.lojaf { position: absolute; left: 0; top: 0; height: 132px; padding: 0 44px; border-radius: 22px; background: #000;
         border: 4px solid #c8c8c8; display: flex; flex-direction: column; justify-content: center; }
.lojaf .s1 { font-weight: 500; font-size: 28px; color: #c8c8c8; }
.lojaf .s2 { font-weight: 800; font-size: 50px; line-height: 1.1; }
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
    if CFG.get("gancho_foto"):
        shutil.copy(os.path.join(PASTA, CFG["gancho_foto"]), os.path.join(pasta, "gancho.jpg"))
    else:
        shutil.copy(os.path.join(pasta, f"{CENAS[0]['id']}.jpg"), os.path.join(pasta, "gancho.jpg"))

    g = CFG["gancho"]
    cenas, tl = [], []
    # Gancho com foto de fundo escurecida e zoom lento (manual 5.1), nunca tela preta vazia
    cenas.append(f"""
    <div id="s1" class="clip" data-start="0" data-duration="{T_GANCHO}" data-track-index="0">
      <div id="s1-seam" class="seam">
        <div class="janela" style="height:1920px"><div id="s1-cam" class="cam" style="height:1920px">
          <img src="./assets/gancho.jpg" alt="" style="object-fit:cover;filter:brightness(.34) blur(10px)" /></div></div>
        <div class="barra"></div>
        <div class="gancho" style="top:560px">
          <div id="g0" class="selo">{e(g['selo'])}</div>
          <div id="g1" class="chib" style="margin-top:34px">{e(g['l1'])}</div>
          <div id="g2" class="chib" style="color:#ffcc00">{e(g['l2'])}</div>
          <div id="g3" class="sub">{e(g['sub'])}</div>
        </div>
      </div>
    </div>""")
    tl += ['tl.from("#g0", {y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}, 0.1);',
           'tl.from("#g1", {y: 70, opacity: 0, duration: 0.55, ease: "expo.out"}, 0.3);',
           'tl.from("#g2", {y: 70, opacity: 0, duration: 0.55, ease: "expo.out"}, 0.5);',
           'tl.from("#g3", {y: 40, opacity: 0, duration: 0.5, ease: "power3.out"}, 0.85);',
           f'tl.fromTo("#s1-cam", {{scale: 1}}, {{scale: 1.12, duration: {T_GANCHO:.2f}, ease: "none"}}, 0);']
    t = T_GANCHO
    tl += saida_tl(SAIDAS[0], "s1", t)

    for i, c in enumerate(CENAS):
        ini, dur, cid = round(t, 2), c["dur"], c["id"]
        cenas.append(f"""
    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div id="{cid}-seam" class="seam">
        <div class="janela"><div id="{cid}-cam" class="cam" style="transform-origin: 50% 30%;">
          <img src="./assets/{cid}.jpg" alt="{e(c['t1'])}" /></div></div>
        <div class="preto-leve"></div>
        <div class="barra"></div>
        <div id="{cid}-rot" class="rotulo">{e(c.get('credito', 'Foto: Divulgação/Expo África Brasil'))}</div>
        <div class="texto">
          <div id="{cid}-selo" class="selo">{e(c['selo'])}</div>
          <div id="{cid}-t1" class="t1">{e(c['t1'])}</div>
          <div id="{cid}-t2" class="t2">{e(c['t2'])}</div>
        </div>
      </div>
    </div>""")
        tl += entrada_tl(SAIDAS[i], cid, ini)
        tl += camera_tl({"id": cid, "mov": "aproxima"}, ini, dur)
        tl += texto_tl(cid, ini)
        t += dur
        tl += saida_tl(SAIDAS[i + 1], cid, t)

    # Tela final no padrão do Radar (regra de 03/12/2026): logo à esquerda, "Comente APP" em amarelo e lojas
    if YOUTUBE:
        l1, l2, l3, l4 = "Tudo sobre a Expo está no", "", "APP", "Áfricas Play"
    else:
        l1, l2, l3, l4 = "Quer a programação completa?", "Comente", "APP", "Receba o link no direct."
    ini = round(t, 2)
    meio = ini + T_FINAL / 2
    cenas.append(f"""
    <div id="sf" class="clip" data-start="{ini}" data-duration="{T_FINAL}" data-track-index="0">
      <div id="sf-seam" class="seam">
        <div class="barra"></div>
        <img id="fl" class="final-logo" src="./assets/logo.png" alt="Áfricas Play" />
        <div class="final-txt">
          <div id="fa" class="f1">{l1}</div>
          <div id="fb" class="f2"{' style="display:none"' if YOUTUBE else ''}>{l2}</div>
          <div id="fc" class="f3"{' style="font-size:330px;margin-top:30px"' if YOUTUBE else ''}>{l3}</div>
          <div id="fd" class="f4"{' style="font-size:120px;font-weight:800;margin-top:20px;white-space:nowrap"' if YOUTUBE else ''}>{l4}</div>
        </div>
        <div class="lojas-final">
          <div id="loja-g" class="lojaf"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
          <div id="loja-a" class="lojaf"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
        </div>
      </div>
    </div>""")
    tl += entrada_tl(SAIDAS[len(CENAS)], "sf", ini)
    tl += [f'tl.from("#fl", {{y: -40, opacity: 0, duration: 0.4}}, {ini + 0.1:.2f});',
           f'tl.from("#fa", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.25:.2f});',
           f'tl.from("#fb", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.45:.2f});',
           f'tl.from("#fc", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.6:.2f});',
           f'tl.from("#fd", {{opacity: 0, duration: 0.4}}, {ini + 0.9:.2f});',
           f'tl.fromTo("#loja-g", {{x: 900}}, {{x: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.8:.2f});',
           f'tl.fromTo("#loja-a", {{x: 900}}, {{x: 900, duration: 0.01}}, {ini:.2f});',
           f'tl.to("#loja-g", {{x: -900, duration: 0.5, ease: "power3.in"}}, {meio + 0.2:.2f});',
           f'tl.to("#loja-a", {{x: 0, duration: 0.5, ease: "power3.out"}}, {meio + 0.45:.2f});']
    total = round(t + T_FINAL, 2)

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="expo" data-start="0" data-duration="{total}" data-width="{L}" data-height="{A}">
  {''.join(cenas)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total - 0.01});
    window.__timelines.expo = tl;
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
    final = os.path.join(SAIDA, "reels.mp4")
    normalizar_volume(bruto, final)
    for a in (mudo, bruto):
        os.remove(a)
    dv, da = duracao(final, "v:0"), duracao(final, "a:0")
    rel = (f"Reels da Expo (HyperFrames)\n"
           f"Duração: imagem {dv:.2f}s, som {da:.2f}s (diferença {abs(dv - da):.2f}s)\n"
           f"Foto × nome: ok\nTransições: {', '.join(SAIDAS)}\n")
    with open(os.path.join(SAIDA, "relatorio.txt"), "w", encoding="utf-8") as f:
        f.write(rel)
    log(rel)
    if abs(dv - da) > 0.3:
        raise SystemExit("Imagem e som com durações diferentes")
    nome = "short.mp4" if YOUTUBE else "reels.mp4"
    shutil.copy(final, os.path.join(PASTA, nome))
    log("Copiado para " + os.path.join(PASTA, nome))


if __name__ == "__main__":
    main()
