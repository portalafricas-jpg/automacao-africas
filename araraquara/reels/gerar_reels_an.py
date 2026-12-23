import json
V1 = json.load(open('voz/vozes/tempos.json'))   # falas 1..3 (primeira rodada)
V2 = json.load(open('voz2/vozes/tempos.json'))  # abertura e chamada
falas = [
    (0.3, V2[0]),   # abertura pelo assunto
    (6.0, V1[1]),
    (12.3, V1[2]),
    (18.0, V1[3]),
    (23.5, V2[1]),  # chamada Comente APP
]
groups = []   # (gstart, gend, [(word, ws, we)])
for t0, f in falas:
    words = f['texto'].split(' ')
    times = f['palavras']
    assert len(words) == len(times), (f['texto'], len(words), len(times))
    items = [(w, round(t0 + s, 2), round(t0 + e, 2)) for w, (s, e) in zip(words, times)]
    for i in range(0, len(items), 3):
        chunk = items[i:i+3]
        groups.append((chunk[0][1], chunk[-1][2], chunk))

cap_html, cap_js = [], []
for gi, (gs, ge, chunk) in enumerate(groups):
    spans = ' '.join(f'<span class="pal" id="p{gi}_{wi}">{w}</span>' for wi, (w, _, _) in enumerate(chunk))
    cap_html.append(f'<div class="cap" id="c{gi}">{spans}</div>')
    cap_js.append(f'tl.set("#c{gi}", {{opacity:1}}, {gs});')
    cap_js.append(f'tl.set("#c{gi}", {{opacity:0}}, {ge});')
    for wi, (w, ws, we) in enumerate(chunk):
        cap_js.append(f'tl.set("#p{gi}_{wi}", {{color:"#ffcc00"}}, {ws});')
        cap_js.append(f'tl.set("#p{gi}_{wi}", {{color:"#ffffff"}}, {we});')

html = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
  @font-face {{ font-family: "PoppinsAN"; src: url("./assets/poppins-bold.ttf") format("truetype"); font-weight: 700; }}
  html, body {{ margin: 0; padding: 0; background: #0e0e0e; }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0e0e0e;
          font-family: "PoppinsAN", sans-serif; color: #fff; }}
  .clip {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
  .faixa {{ position: absolute; left: 0; top: 0; width: 1080px; height: 14px; background: #ffcc00; }}
  .selo {{ display: inline-block; background: #ffcc00; color: #0e0e0e; font-weight: 700; font-size: 40px; padding: 14px 26px; letter-spacing: 2px; }}
  .abertura {{ position: absolute; left: 70px; right: 70px; top: 300px; font-weight: 700; font-size: 100px; line-height: 1.06; }}
  .kw {{ position: absolute; left: 0; right: 0; top: 330px; text-align: center; font-weight: 700; font-size: 150px; line-height: 1; color: #ffcc00; white-space: nowrap; text-shadow: 0 8px 30px rgba(0,0,0,.55); }}
  .topo {{ position: absolute; left: 0; top: 0; width: 1080px; height: 720px; background: linear-gradient(to bottom, rgba(14,14,14,.85), rgba(14,14,14,0)); }}
  .base {{ position: absolute; left: 0; top: 1280px; width: 1080px; height: 640px; background: linear-gradient(to bottom, rgba(14,14,14,0), rgba(14,14,14,.9) 60%); }}
  .logo {{ position: absolute; left: 60px; top: 60px; width: 300px; height: auto; }}
  .cap {{ position: absolute; left: 0; right: 0; top: 1440px; text-align: center; font-weight: 700; font-size: 74px; line-height: 1.15; opacity: 0; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,.6); }}
  .pal {{ color: #ffffff; }}
  .siga {{ position: absolute; left: 0; right: 0; top: 1800px; text-align: center; font-weight: 700; font-size: 40px; color: #e8e8e8; }}
  .rodape-barra {{ position: absolute; left: 0; bottom: 0; height: 12px; width: 0; background: #ffcc00; }}
  #final {{ background: #0e0e0e; }}
  .logo-fin {{ position: absolute; left: 390px; top: 260px; width: 300px; height: 300px; }}
  .fin-q {{ position: absolute; left: 0; right: 0; top: 660px; text-align: center; font-weight: 700; font-size: 62px; }}
  .fin-c {{ position: absolute; left: 0; right: 0; top: 780px; text-align: center; font-weight: 700; font-size: 130px; }}
  .fin-app {{ position: absolute; left: 0; right: 0; top: 900px; text-align: center; font-weight: 700; font-size: 330px; line-height: .95; color: #ffcc00; }}
  .fin-d {{ position: absolute; left: 0; right: 0; top: 1270px; text-align: center; font-weight: 700; font-size: 56px; }}
  .loja {{ position: absolute; top: 1420px; width: 430px; height: 120px; border: 3px solid #c8c8c8; background: #000; border-radius: 18px; text-align: center; box-sizing: border-box; padding-top: 16px; }}
  .loja .s1 {{ display: block; font-size: 24px; color: #c8c8c8; letter-spacing: 2px; }}
  .loja .s2 {{ display: block; font-size: 46px; font-weight: 700; color: #fff; margin-top: 4px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="reels-an" data-start="0" data-duration="26.4" data-width="1080" data-height="1920">

  <video id="vid" class="clip" src="./assets/clip3.mp4" data-start="0" data-duration="23.4" muted playsinline style="object-fit:cover;"></video>
  <div id="cena" class="clip" data-start="0" data-duration="23.4" data-track-index="2">
    <div class="topo"></div>
    <div class="base"></div>
    <img class="logo" src="./assets/logo-news.png" alt="" />
    <div id="selo-base" style="position:absolute;left:70px;top:1340px;"><span class="selo">POLÍCIA · ARARAQARA</span></div>
    <div id="kw1" class="kw" style="opacity:0;">TRÁFICO</div>
    <div id="kw2" class="kw" style="opacity:0;">FLAGRANTE</div>
    {''.join(cap_html)}
    <div class="siga">Siga @araraquara_news</div>
    <div id="barra" class="rodape-barra"></div>
  </div>

  <div id="final" class="clip" data-start="23.4" data-duration="3" data-track-index="3" style="opacity:0;">
    <div class="faixa"></div>
    <img class="logo-fin" src="./assets/logo-an.png" alt="" />
    <div id="f1" class="fin-q">Quer ler a matéria completa?</div>
    <div id="f2" class="fin-c">Comente</div>
    <div id="f3" class="fin-app">APP</div>
    <div id="f4" class="fin-d">Receba o link no direct.</div>
    <div id="l1" class="loja" style="left:75px;"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
    <div id="l2" class="loja" style="left:575px;"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
  </div>
</div>

<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});

    tl.fromTo("#vid", {{ scale: 1.0 }}, {{ scale: 1.06, duration: 23.4, ease: "none" }}, 0);

    // Abertura curta sobre o vídeo (1,6 s)
    tl.from("#selo-base", {{ y: 30, opacity: 0, duration: 0.3, ease: "power3.out" }}, 0);
    tl.to("#selo-base", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, 4.4);

    // Palavras-chave
    tl.fromTo("#kw1", {{ opacity: 0, scale: 1.35 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, 12.3);
    tl.to("#kw1", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, 14.8);
    tl.fromTo("#kw2", {{ opacity: 0, scale: 1.35 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)" }}, 18.6);
    tl.to("#kw2", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, 21.6);

    // Legenda: até 3 palavras, palavra falada em amarelo
    {chr(10).join('    ' + j for j in cap_js)}

    tl.fromTo("#barra", {{ width: 0 }}, {{ width: 1080, duration: 23.4, ease: "none" }}, 0);
    tl.to("#cena", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, 23.4);

    // Tela final (3 s)
    tl.to("#final", {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 23.4);
    tl.from("#f1", {{ y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }}, 23.6);
    tl.from("#f2", {{ y: 60, opacity: 0, duration: 0.45, ease: "expo.out" }}, 23.9);
    tl.from("#f3", {{ scale: 0.7, opacity: 0, duration: 0.5, ease: "back.out(1.5)" }}, 24.1);
    tl.from("#f4", {{ y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }}, 24.5);
    tl.from("#l1", {{ y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }}, 24.8);
    tl.from("#l2", {{ y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }}, 25.0);

    tl.to({{}}, {{ duration: 0.01 }}, 26.39);
    window.__timelines["reels-an"] = tl;
  }});
</script>
</body>
</html>
'''
open('proj3/index.html', 'w', encoding='utf-8').write(html)
print('grupos', len(groups), 'palavras', sum(len(g[2]) for g in groups))
