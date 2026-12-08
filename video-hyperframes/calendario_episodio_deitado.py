# Calendário Afro — robô GENÉRICO do vídeo DEITADO (16:9, canal do YouTube, de 3 a 4 minutos).
# Feito em 08/12/2026 a partir do piloto aprovado (piloto_calendario_deitado.py, João Cândido). NÃO PUBLICA NADA.
# Usa o roteiro "completo" e as cenas "deitado" da decupagem do episódio. Mesmas travas do vertical: só monta
# roteiro aprovado por Washington e decupagem com conferência foto × nome. Reaproveita as vozes do vertical
# (frase igual = mesma gravação) e grava só as frases que faltam.
# Visual do piloto (manual 5.3): foto na tela toda (cheia) ou moldura nítida sobre ela mesma desfocada; cartelas
# lateral e moldura intercaladas; arte da casa para pessoa sem foto em domínio público; tela final padrão.
# Uso: python video-hyperframes/calendario_episodio_deitado.py calendario/2026-12/15-andre-reboucas [--sem-trava]

import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import piloto_calendario as P  # noqa: E402
import piloto_calendario_deitado as D  # noqa: E402  (fotos, câmera e palavra-chave do piloto deitado aprovado)
import calendario_episodio as V  # noqa: E402  (episódio, travas, conferência, vozes, render e guarda)

L, A = D.L, D.A
E, R, e, log = P.E, P.R, P.e, P.log
T_FINAL = 5.0

CSS_FIM = """
.arteh { position: absolute; left: 150px; right: 700px; top: 250px; }
.arteh .an { font-weight: 800; font-size: 118px; line-height: 1.02; margin-top: 36px; }
.arteh .al { width: 200px; height: 12px; background: #ffcc00; margin-top: 40px; }
.arteh .as { font-weight: 700; font-size: 56px; line-height: 1.2; color: #ffcc00; margin-top: 30px; }
.arte-fundo { position: absolute; inset: 0;
              background: radial-gradient(circle at 82% 30%, rgba(255,204,0,.18) 0, rgba(255,204,0,0) 560px),
                          linear-gradient(160deg, #1b1916 0%, #0e0e0e 70%); }
.arte-logo { position: absolute; right: 150px; top: 90px; width: 340px; opacity: .9; }
.ghl1 { font-weight: 800; font-size: 150px; line-height: .98; color: #ffcc00; }
.ghl2 { font-weight: 800; font-size: 96px; line-height: 1.04; margin-top: 18px; }
.fimh-logo { position: absolute; left: 150px; top: 120px; width: 420px; }
.fimh-txt { position: absolute; left: 150px; right: 800px; top: 280px; }
.fimh-txt .f1 { font-weight: 700; font-size: 74px; line-height: 1.2; }
.fimh-txt .f3 { font-weight: 800; font-size: 300px; line-height: .95; color: #ffcc00; margin-top: 10px; }
.fimh-txt .f4 { font-weight: 800; font-size: 110px; line-height: 1; }
.fimh-lojas { position: absolute; right: 150px; top: 520px; width: 560px; height: 150px; overflow: hidden; }
.loja { position: absolute; left: 0; top: 0; height: 132px; padding: 0 44px; border-radius: 22px;
        background: #000; border: 4px solid #c8c8c8; display: flex; flex-direction: column; justify-content: center; }
.loja .s1 { font-weight: 500; font-size: 28px; color: #c8c8c8; }
.loja .s2 { font-weight: 800; font-size: 50px; line-height: 1.1; }
.fimh-site { position: absolute; right: 150px; top: 720px; font-weight: 800; font-size: 54px; }
.fimh-site b { color: #ffcc00; }
"""


def tela_final(ini, dur, assunto):
    """Tela final padrão do Radar adaptada para 16:9: fundo #0e0e0e, faixa amarela, logo, APP gigante e lojas."""
    meio = ini + dur / 2
    html_f = f"""
    <div id="c-final" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div class="barra"></div>
      <img id="fl" class="fimh-logo" src="./assets/logo.png" alt="Áfricas Play" />
      <div class="fimh-txt"><div id="fa" class="f1">{e(assunto)} e muito mais no</div>
        <div id="fc" class="f3">APP</div><div id="fd" class="f4">Áfricas Play</div></div>
      <div class="fimh-lojas">
        <div id="loja-g" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
        <div id="loja-a" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
      </div>
      <div id="site" class="fimh-site">app.<b>africas</b>.com.br</div>
    </div>"""
    tl = [f'tl.fromTo("#c-final", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, {ini:.2f});',
          f'tl.from("#fl", {{y: -40, opacity: 0, duration: 0.4}}, {ini + 0.1:.2f});',
          f'tl.from("#fa", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.25:.2f});',
          f'tl.from("#fc", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.5:.2f});',
          f'tl.from("#fd", {{opacity: 0, duration: 0.4}}, {ini + 0.8:.2f});',
          f'tl.from("#site", {{opacity: 0, duration: 0.4}}, {ini + 1.0:.2f});',
          f'tl.fromTo("#loja-g", {{x: 600}}, {{x: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.8:.2f});',
          f'tl.fromTo("#loja-a", {{x: 600}}, {{x: 600, duration: 0.01}}, {ini:.2f});',
          f'tl.to("#loja-g", {{x: -600, duration: 0.5, ease: "power3.in"}}, {meio + 0.2:.2f});',
          f'tl.to("#loja-a", {{x: 0, duration: 0.5, ease: "power3.out"}}, {meio + 0.45:.2f});']
    return html_f, tl


def preparar(ep, c, pasta):
    """Fotos de cada cena: as do piloto deitado (gancho, cartela, cheia, moldura); arte com fundo opcional."""
    if c["tipo"] == "arte":
        if c.get("fundo"):
            img = D.abrir(c["fundo"], c.get("margem", 0))
            D.fundo_desfocado(img, c.get("origem", "50% 40%"), os.path.join(pasta, f"{c['id']}-bg.jpg"), 0.25)
        return
    if c["tipo"] == "gancho" and not c.get("fundo"):
        return
    D.preparar(c, pasta)


def montar_html(ep, cenas, entradas, total, blocos, projeto):
    if os.path.isdir(projeto):
        shutil.rmtree(projeto)
    pasta = os.path.join(projeto, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    D.FOTOS = ep.fotos
    D.abrir = lambda arq, margem=0, corte=None: V.abrir(ep, arq, margem, corte)   # mesma redução e tratamento
    for c in cenas:
        c.setdefault("tipo", "cheia")
        preparar(ep, c, pasta)

    html_c, tl = [], []
    for n, c in enumerate(cenas):
        cid, ini, dur, tipo = c["id"], c["ini"], c["dur"], c["tipo"]
        fim = round(ini + dur, 3)
        abre = f'\n    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">'
        tem_bg = os.path.exists(os.path.join(pasta, f"{cid}-bg.jpg"))
        bg = (f'<img id="{cid}-bg" class="bg" src="./assets/{cid}-bg.jpg" alt="" />' if tem_bg
              else '<div class="arte-fundo"></div>')
        if c.get("mw"):   # cartela em moldura: foto inteira nítida à direita, texto à esquerda
            bg += (f'<div class="card" style="left: {c["mx"]}px; top: {c["my"]}px; width: {c["mw"]}px; '
                   f'height: {c["mh"]}px;"><img id="{cid}-painel" src="./assets/{cid}-painel.jpg" alt="" '
                   f'style="width: 100%; height: 100%; display: block;" /></div>')
            tl.append(f'tl.fromTo("#{cid}-painel", {{scale: 1.0}}, {{scale: 1.06, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
        if c.get("pw"):   # gancho e cartela laterais: foto nítida à direita, texto no lado escurecido
            pw = c["pw"]
            fade = "lado-fade" if pw < L else ""
            bg += (f'<div class="lado {fade}" style="width: {pw}px;"><img id="{cid}-painel" '
                   f'src="./assets/{cid}-painel.jpg" alt="" /></div><div class="lado-sombra"></div>')
            tl.append(f'tl.fromTo("#{cid}-painel", {{scale: 1.0}}, {{scale: 1.07, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
        if tipo in ("gancho", "cartela", "arte") and tem_bg:
            tl.append(f'tl.fromTo("#{cid}-bg", {{scale: 1.0}}, {{scale: 1.08, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
        if tipo == "gancho":
            l1, l2 = ((c.get("texto") or []) + ["", ""])[:2]
            lat = " lateral" if c.get("pw") else ""
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{bg}<div class="barra"></div>
        <div class="gh{lat}"><div id="{cid}-g1" class="ghl1">{e(l1)}</div><div id="{cid}-g2" class="ghl2">{e(l2)}</div></div>
      </div></div>""")
            if tem_bg:
                tl.append(f'tl.from("#{cid}-bg", {{opacity: 0, duration: 0.8, ease: "none"}}, {ini:.2f});')
            tl += [f'tl.from("#{cid}-g1", {{y: 80, opacity: 0, duration: 0.6, ease: "expo.out"}}, {ini + 0.1:.2f});',
                   f'tl.from("#{cid}-g2", {{y: 60, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.4:.2f});',
                   f'tl.fromTo("#{cid}-g1", {{scale: 1}}, {{scale: 1.06, duration: {max(0.5, dur - 0.5):.2f}, ease: "none"}}, {ini + 0.5:.2f});']
        elif tipo == "arte":   # arte da casa: pessoa sem foto em domínio público entra só com o nome
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{bg}<div class="barra"></div>
        <div class="arteh"><div id="{cid}-selo" class="selo">{e(c.get('selo', 'CALENDÁRIO AFRO'))}</div>
          <div id="{cid}-n" class="an">{e(c['nome'])}</div><div id="{cid}-l" class="al"></div>
          <div id="{cid}-s" class="as">{e(c.get('sub', ''))}</div></div>
        <img class="arte-logo" src="./assets/logo.png" alt="Áfricas Play" /></div></div>""")
            tl += [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#{cid}-n", {{y: 70, opacity: 0, duration: 0.6, ease: "expo.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#{cid}-l", {{scaleX: 0, transformOrigin: "0 50%", duration: 0.5, ease: "power3.out"}}, {ini + 0.8:.2f});',
                   f'tl.from("#{cid}-s", {{y: 40, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.95:.2f});',
                   f'tl.fromTo("#{cid}-n", {{scale: 1}}, {{scale: 1.04, transformOrigin: "0 50%", duration: {dur:.2f}, ease: "none"}}, {ini:.2f});']
        elif tipo == "cartela":
            lat = " lateral" if c.get("pw") or c.get("mw") else ""
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam{lat}">{bg}<div class="degrade"></div><div class="barra"></div>
        <div class="cart"><div id="{cid}-selo" class="selo">{e(c.get('selo', ''))}</div>
          <div id="{cid}-t1" class="ct1">{e(c['t1'])}</div><div id="{cid}-t2" class="ct2">{e(c.get('t2', ''))}</div></div>
      </div></div>""")
            tl += [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#{cid}-t1", {{y: 60, opacity: 0, duration: 0.55, ease: "expo.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#{cid}-t2", {{y: 50, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.7:.2f});']
        else:   # cheia ou moldura
            w, h = c["w"], c["h"]
            kw, tl_kw = D.kw_html(c, w, h) if c.get("kw") else ("", [])
            pessoa = f'<img class="pessoa" src="./assets/{cid}-pessoa.png" alt="" />' if c.get("tem_recorte") else ""
            cam = (f'<div id="{cid}-cam" class="camh" style="width: {w}px; height: {h}px; '
                   f'transform-origin: {c.get("origem", "50% 35%")};"><img src="./assets/{cid}.jpg" '
                   f'alt="{e(c["rotulo"])}" />{kw}{pessoa}</div>')
            if tipo == "moldura":
                corpo = (f'{bg}<div class="card" style="left: {c["x"]}px; top: {c["y"]}px; width: {w}px; '
                         f'height: {h}px;">{cam}</div>')
                tl.append(f'tl.fromTo("#{cid}-bg", {{scale: 1.0}}, {{scale: 1.06, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
            else:
                corpo = cam
            selo = f'<div id="{cid}-selo" class="selo seloh">{e(c["selo"])}</div>' if c.get("selo") else ""
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{corpo}<div class="degrade"></div>
        <div class="barra"></div><div id="{cid}-rot" class="rot">{e(c['rotulo'])}</div>{selo}</div></div>""")
            tl += D.camera(c, f"#{cid}-cam") + tl_kw
            tl.append(f'tl.from("#{cid}-rot", {{opacity: 0, duration: 0.6, ease: "none"}}, {ini + 0.5:.2f});')
            if selo:
                tl.append(f'tl.from("#{cid}-selo", {{y: 30, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});')
        if n:
            tl += E.entrada_tl(entradas[n - 1], cid, ini)
        if n + 1 < len(cenas):
            tl += E.saida_tl(entradas[n], cid, fim)

    html_f, tl_f = tela_final(total, T_FINAL, ep.assunto())
    html_c.append(html_f)
    tl += tl_f
    total_v = round(total + T_FINAL, 2)
    for k, b in enumerate(blocos):   # legenda: até 3 palavras, a falada em amarelo
        ini = max(0.0, b[0]["inicio"] - 0.05)
        prox = blocos[k + 1][0]["inicio"] - 0.05 if k + 1 < len(blocos) else total
        dur = round(max(0.3, min(prox, b[-1]["fim"] + 0.6) - ini), 3)
        spans = "".join(f'<span id="w{k}_{j}">{e(p["palavra"])}</span>' for j, p in enumerate(b))
        html_c.append(f'\n    <div id="l{k}" class="clip" data-start="{ini:.3f}" data-duration="{dur}" '
                      f'data-track-index="1" style="background: transparent;"><div class="legh">{spans}</div></div>')
        for j, p in enumerate(b):
            tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffcc00"}}, {p["inicio"]:.3f});')
            if j + 1 < len(b):
                tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffffff"}}, {b[j + 1]["inicio"]:.3f});')
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{E.CSS}{D.CSS_H}{CSS_FIM}</style>
</head>
<body>
<div id="root" data-composition-id="deitado" data-start="0" data-duration="{total_v}" data-width="{L}" data-height="{A}">
  {''.join(html_c)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total_v - 0.01});
    window.__timelines.deitado = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(projeto, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    return total_v


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ep = V.Episodio(args[0], "completo")
    V.trava(ep, "--sem-trava" in sys.argv)
    cenas = ep.cenas("deitado")
    V.conferir_fotos(ep, cenas)
    entradas = V.entradas_auto(cenas)
    V.preparar_piloto(ep, cenas)
    ids = [f for c in cenas for f in c["falas"]]
    V.preparar_vozes(ep, ids)
    total, narracao = P.linha_do_tempo()
    blocos = P.legendas(narracao)
    projeto = os.path.join(V.RAIZ, "saida-calendario", f"projeto-{ep.id}-deitado")
    total_v = montar_html(ep, cenas, entradas, total, blocos, projeto)
    final = os.path.join(ep.saida, f"{ep.slug}-deitado-youtube.mp4")
    dv, da = V.renderizar(projeto, narracao, total_v, final)
    telas = V.previa_fotos(final, ep.saida, "deitado")
    rel = {"episodio": ep.id, "formato": "deitado", "arquivo": os.path.basename(final), "duracao_imagem": round(dv, 2),
           "duracao_som": round(da, 2), "foto_x_nome": "ok", "recorte_pessoa": P.RECORTES}
    caminho_rel = os.path.join(ep.saida, "relatorio-deitado.json")
    json.dump(rel, open(caminho_rel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False))
    V.guardar(ep, [final] + telas + [caminho_rel], f"Calendário Afro: deitado de {ep.id} (YouTube)")


if __name__ == "__main__":
    main()
