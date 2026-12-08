# Calendário Afro — robô GENÉRICO do vídeo VERTICAL (9:16: Reels, TikTok, Facebook e YouTube Shorts).
# Feito em 08/12/2026 a partir do piloto aprovado (piloto_calendario.py, João Cândido). NÃO PUBLICA NADA.
# Monta qualquer episódio a partir da pasta dele:
#   calendario/AAAA-MM/DD-nome/roteiro.json   -> "curto" (vertical) e "completo" (deitado); "aprovado": true
#   calendario/AAAA-MM/DD-nome/decupagem.json -> cenas de cada formato + conferência foto × nome ("conferida": true)
#   calendario/AAAA-MM/DD-nome/imagens/       -> só fotos em domínio público (robô calendario-imagens.yml)
# Só monta episódio com roteiro aprovado por Washington E decupagem conferida (trava no código).
# Saem DOIS arquivos (regra fixa de 03/12/2026, campanhas/PADRAO-VISUAL.md):
#   ...-vertical-reels.mp4  -> Instagram e Facebook: tela final padrão do Radar com "Comente APP";
#   ...-vertical-shorts.mp4 -> YouTube Shorts: tela final "[assunto] no APP Áfricas Play".
# Tudo o mais segue o manual (seções 5.1 a 5.3): Ken Burns, cut-the-curve, legenda de até 3 palavras com a falada
# em amarelo, palavra-chave só por trás da pessoa, trilha baixa e -14 LUFS. Pessoa sem foto em domínio público
# entra em ARTE DA CASA, só com o nome (cena "arte").
# Uso: python video-hyperframes/calendario_episodio.py calendario/2026-12/15-andre-reboucas [--sem-trava]

import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageFilter  # noqa: E402

import piloto_calendario as P  # noqa: E402  (voz, legenda, recorte da pessoa e tratamento do piloto aprovado)

RAIZ = P.RAIZ
L, A, FPS = 1080, 1920, 30
E, T, R, e, log, rodar = P.E, P.T, P.R, P.e, P.log, P.rodar
T_FINAL = 4.0   # tela final padrão (sem narração; a última frase do roteiro já convida para o app)


# ---------------- Episódio ----------------
class Episodio:
    def __init__(self, pasta, formato):
        self.pasta = os.path.join(RAIZ, pasta) if not os.path.isabs(pasta) else pasta
        self.nome = os.path.basename(self.pasta.rstrip("/"))                  # 15-andre-reboucas
        mes = os.path.basename(os.path.dirname(self.pasta.rstrip("/")))       # 2026-12
        self.slug = self.nome.split("-", 1)[1]                                 # andre-reboucas
        self.data = f"{mes}-{self.nome.split('-', 1)[0]}"                      # 2026-12-15
        self.id = f"{self.data}-{self.slug}"                                   # pasta no galho midia
        self.destino = f"aprovados/calendario-afro/{self.id}"
        self.formato = formato                                                 # "curto" ou "completo"
        self.roteiro = json.load(open(os.path.join(self.pasta, "roteiro.json"), encoding="utf-8"))
        self.decup = json.load(open(os.path.join(self.pasta, "decupagem.json"), encoding="utf-8"))
        self.fotos = os.path.join(self.pasta, "imagens")
        self.saida = os.path.join(RAIZ, "saida-calendario", self.id)
        self.voz = os.path.join(RAIZ, self.destino, "voz")                    # guardada no galho midia

    def frases(self, versao=None):
        r = self.roteiro[versao or self.formato]
        return {f"{b['id']}_{i}": fr for b in r["blocos"] for i, fr in enumerate(b["frases"])}

    def cenas(self, chave):
        return [dict(c) for c in self.decup[chave]]

    def assunto(self):
        return self.decup.get("assunto") or self.roteiro.get("personagem", "")


def trava(ep, sem_trava=False):
    """Só monta o que Washington aprovou (roteiro) e o que passou na conferência foto × nome (decupagem)."""
    if sem_trava:
        log("ATENÇÃO: trava de aprovação desligada (só para teste; não vai para o YouTube)")
        return
    if ep.roteiro.get("aprovado") is not True:
        raise SystemExit(f"PARADO: roteiro de {ep.nome} ainda não foi aprovado por Washington.")
    if ep.decup.get("conferida") is not True:
        raise SystemExit(f"PARADO: decupagem de {ep.nome} sem conferência foto × nome.")


def conferir_fotos(ep, cenas):
    """Conferência foto × nome: toda foto usada tem de estar na lista conferida da decupagem; cena que diz mostrar
    uma pessoa só passa se a foto foi conferida como sendo dessa pessoa. Em dúvida, a pessoa entra só com o nome."""
    lista, erros = ep.decup.get("fotos", {}), []
    frases = ep.frases()
    for c in cenas:
        for f in c["falas"]:
            if f not in frases:
                erros.append(f"{c['id']}: frase {f} não existe no roteiro {ep.formato}")
        arq = c.get("foto") or c.get("fundo")
        if not arq:
            continue
        info = lista.get(arq)
        if not os.path.exists(os.path.join(ep.fotos, arq)):
            erros.append(f"foto não encontrada: {arq}")
        elif not info or info.get("conferida") is not True:
            erros.append(f"{arq} não está na lista conferida da decupagem")
        elif c.get("pessoa") and info.get("mostra") != c["pessoa"]:
            erros.append(f"{arq} foi conferida como '{info.get('mostra')}', não como '{c['pessoa']}'")
    usadas = [f for c in cenas for f in c["falas"]]
    faltam = [f for f in frases if f not in usadas]
    if faltam:
        erros.append("frases do roteiro sem cena: " + ", ".join(faltam))
    if erros:
        raise SystemExit("CONFERÊNCIA FALHOU:\n" + "\n".join(erros))
    log("Conferência foto × nome e roteiro × cenas: ok")


def entradas_auto(cenas):
    """Transições do manual 5.1: zoom na abertura; cut-the-curve como padrão; corte com desfoque nas cenas marcadas
    como "virada" (no máximo um a cada 8 s); zoom inverso uma vez só, na cena marcada como "desfecho";
    as duas últimas entram de baixo para cima."""
    saida, usou_inverso = [], False
    for n, c in enumerate(cenas[1:], 1):
        if n == 1:
            t = "zoom"
        elif c.get("desfecho") and not usou_inverso:
            t, usou_inverso = "zoom-inverso", True
        elif c.get("virada"):
            t = "foco"
        elif n >= len(cenas) - 2:
            t = "curva-cima"
        else:
            t = "curva-esq"
        saida.append(t)
    return saida


# ---------------- Voz (reaproveita: frase igual = mesma gravação) ----------------
def preparar_vozes(ep, ids):
    """Liga o motor de voz do piloto às frases deste episódio. O deitado aproveita as frases já gravadas no vertical
    quando o texto é igual (copia o arquivo) e grava só as que faltam."""
    os.makedirs(ep.voz, exist_ok=True)
    textos = {k: v["fala"] for k, v in ep.frases().items()}
    outras = ep.frases("curto" if ep.formato == "completo" else "completo")
    for fid in ids:
        destino = os.path.join(ep.voz, f"{fid}.wav")
        if os.path.exists(destino):
            continue
        for oid, ofr in outras.items():
            if ofr["fala"] == textos[fid] and os.path.exists(os.path.join(ep.voz, f"{oid}.wav")):
                shutil.copy(os.path.join(ep.voz, f"{oid}.wav"), destino)
                log(f"Voz reaproveitada: {oid} -> {fid}")
                break
    P.VOZES = ep.voz
    P.falas_roteiro = lambda: textos
    P.legendas_roteiro = lambda: {k: v["legenda"] for k, v in ep.frases().items()}
    P.gravar_vozes(ids)


def preparar_piloto(ep, cenas):
    """Aponta as funções do piloto (linha do tempo, legenda, recorte) para este episódio."""
    os.makedirs(ep.saida, exist_ok=True)
    P.EP, P.FOTOS, P.SAIDA, P.CENAS = ep.pasta, ep.fotos, ep.saida, cenas
    P.JANELAS.clear()
    P.RECORTES.clear()


# ---------------- Fotos ----------------
def abrir(ep, arq, margem=0, corte=None):
    img = Image.open(os.path.join(ep.fotos, arq)).convert("RGB")
    if corte:   # (x0, y0, x1, y1) em fração da foto: tira pessoa branca ou borda do enquadramento
        img = img.crop((int(img.width * corte[0]), int(img.height * corte[1]),
                        int(img.width * corte[2]), int(img.height * corte[3])))
    if margem:
        mx, my = int(img.width * margem), int(img.height * margem)
        img = img.crop((mx, my, img.width - mx, img.height - my))
    if max(img.size) > 3000:   # acervo digitalizado em altíssima resolução: reduz antes de tratar (mais rápido)
        img.thumbnail((3000, 3000), Image.LANCZOS)
    return T.tratar(img, historica=True)


def fundo_escuro(ep, c, pasta, escuro=0.38, desfoque=7):
    img = abrir(ep, c["fundo"], c.get("margem", 0), c.get("corte"))
    final = E.recorte_foco(img, int(L * 1.15), int(A * 1.15), c.get("origem", "50% 35%"))
    final = final.filter(ImageFilter.GaussianBlur(desfoque)).point(lambda v: int(v * escuro))
    final.save(os.path.join(pasta, f"{c['id']}-fundo.jpg"), quality=90)


def preparar_foto(ep, c, pasta):
    img = abrir(ep, c["foto"], c.get("margem", 0), c.get("corte"))
    SOBRA, FOTO_A = P.SOBRA, P.FOTO_A
    if c.get("moldura") or img.width / img.height < 0.62:
        # foto em pé ou pequena: moldura nítida sobre a mesma foto ampliada e desfocada (manual 5.3)
        c["moldura"] = True
        h = 1120
        w = int(min(960, h * img.width / img.height))
        h = int(w * img.height / img.width) if w == 960 else h
        c["mw"], c["mh"] = w, h
        img.resize((int(w * SOBRA), int(h * SOBRA)), Image.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3)).save(
            os.path.join(pasta, f"{c['id']}.jpg"), quality=92)
        fb = E.recorte_foco(img, int(L * 1.1), int(FOTO_A * 1.1), "50% 40%")
        fb.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.4)).save(
            os.path.join(pasta, f"{c['id']}-bg.jpg"), quality=88)
    else:
        larg = 1700 if c["mov"] == "passeia" else L
        final = E.recorte_foco(img, int(larg * SOBRA), int(FOTO_A * SOBRA), c.get("origem", "50% 35%"))
        final.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3)).save(
            os.path.join(pasta, f"{c['id']}.jpg"), quality=92)
    foto = os.path.join(pasta, f"{c['id']}.jpg")
    shutil.copy(foto, os.path.join(ep.saida, f"foto-{c['id']}.jpg"))
    c["tem_recorte"] = bool(c.get("recorte") and c.get("kw")) and P.recorte_pessoa(
        foto, os.path.join(pasta, f"{c['id']}-pessoa.png"))


# ---------------- HTML ----------------
CSS_EP = """
.kw { position: absolute; left: 0; top: 150px; white-space: nowrap; font-weight: 800; font-size: 250px;
      letter-spacing: 4px; color: rgba(255,255,255,.88); line-height: 1; }
.fundo { position: absolute; inset: 0; overflow: hidden; }
.fundo img { position: absolute; left: -81px; top: -144px; width: 1242px; height: 2208px; display: block; }
.cam .pessoa { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.leg { position: absolute; left: 60px; right: 60px; top: 1400px; text-align: center; font-weight: 800;
       font-size: 92px; line-height: 1.08; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,.85); }
.leg span { display: inline-block; margin: 0 12px; }
.selo-cena { position: absolute; left: 90px; top: 1210px; }
.gl1 { font-weight: 800; font-size: 150px; line-height: .98; color: #ffcc00; }
.gl2 { font-weight: 800; font-size: 96px; line-height: 1.04; margin-top: 18px; }
.bgm { position: absolute; left: 0; top: 0; width: 1080px; height: 1250px; overflow: hidden; }
.bgm img { position: absolute; left: -54px; top: -62px; width: 1188px; height: 1375px; }
.moldura { position: absolute; overflow: hidden; border-radius: 14px; box-shadow: 0 24px 70px rgba(0,0,0,.65); }
.moldura > div { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.moldura img { width: 100%; height: 100%; display: block; }
.arte { position: absolute; left: 90px; right: 90px; top: 430px; }
.arte .an { font-weight: 800; font-size: 128px; line-height: 1.02; margin-top: 40px; }
.arte .as { font-weight: 700; font-size: 58px; line-height: 1.2; color: #ffcc00; margin-top: 34px; }
.arte .al { width: 220px; height: 12px; background: #ffcc00; margin-top: 46px; }
.arte-fundo { position: absolute; inset: 0;
              background: radial-gradient(circle at 78% 18%, rgba(255,204,0,.16) 0, rgba(255,204,0,0) 520px),
                          linear-gradient(160deg, #1b1916 0%, #0e0e0e 70%); }
.cart { position: absolute; left: 90px; right: 90px; top: 520px; }
.cart .c1 { font-weight: 800; font-size: 210px; line-height: .98; color: #ffcc00; margin-top: 30px; }
.cart .c2 { font-weight: 800; font-size: 80px; line-height: 1.1; margin-top: 26px; }
.final-txt { position: absolute; left: 110px; right: 110px; top: 560px; }
.final-txt .f1 { font-weight: 700; font-size: 74px; line-height: 1.2; }
.final-txt .f2 { font-weight: 800; font-size: 150px; line-height: 1; margin-top: 50px; }
.final-txt .f3 { font-weight: 800; font-size: 280px; line-height: .95; color: #ffcc00; }
.final-txt .f4 { font-weight: 700; font-size: 56px; margin-top: 40px; }
.final-logo { position: absolute; left: 110px; top: 300px; width: 420px; }
.lojas-final { position: absolute; left: 110px; top: 1480px; width: 860px; height: 150px; overflow: hidden; }
.loja { position: absolute; left: 0; top: 0; height: 132px; padding: 0 44px; border-radius: 22px;
        background: #000; border: 4px solid #c8c8c8; display: flex; flex-direction: column; justify-content: center; }
.loja .s1 { font-weight: 500; font-size: 28px; color: #c8c8c8; }
.loja .s2 { font-weight: 800; font-size: 50px; line-height: 1.1; }
"""


def tela_final(ini, dur, variante, assunto):
    """Tela final padrão do Radar (regra fixa de 03/12/2026). variante: reels (Comente APP) ou shorts."""
    if variante == "shorts":   # link na descrição do Shorts não é clicável: a chamada leva para o app
        l1, l2, l3, l4 = f"{assunto} e muito mais no", "", "APP", "Áfricas Play"
    else:
        l1, l2, l3, l4 = "Quer conhecer mais histórias como esta?", "Comente", "APP", "Receba os links no direct."
    yt = variante == "shorts"
    meio = ini + dur / 2
    html_f = f"""
    <div id="c-final" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div class="barra"></div>
      <img id="fl" class="final-logo" src="./assets/logo.png" alt="Áfricas Play" />
      <div class="final-txt">
        <div id="fa" class="f1">{e(l1)}</div>
        <div id="fb" class="f2"{' style="display:none"' if yt else ''}>{l2}</div>
        <div id="fc" class="f3"{' style="font-size:330px;margin-top:30px"' if yt else ''}>{l3}</div>
        <div id="fd" class="f4"{' style="font-size:120px;font-weight:800;margin-top:20px;white-space:nowrap"' if yt else ''}>{l4}</div>
      </div>
      <div class="lojas-final">
        <div id="loja-g" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
        <div id="loja-a" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
      </div>
    </div>"""
    tl = [f'tl.fromTo("#c-final", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, {ini:.2f});',
          f'tl.from("#fl", {{y: -40, opacity: 0, duration: 0.4}}, {ini + 0.1:.2f});',
          f'tl.from("#fa", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.25:.2f});',
          f'tl.from("#fb", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.45:.2f});',
          f'tl.from("#fc", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.6:.2f});',
          f'tl.from("#fd", {{opacity: 0, duration: 0.4}}, {ini + 0.9:.2f});',
          f'tl.fromTo("#loja-g", {{x: 900}}, {{x: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.8:.2f});',
          f'tl.fromTo("#loja-a", {{x: 900}}, {{x: 900, duration: 0.01}}, {ini:.2f});',
          f'tl.to("#loja-g", {{x: -900, duration: 0.5, ease: "power3.in"}}, {meio + 0.2:.2f});',
          f'tl.to("#loja-a", {{x: 0, duration: 0.5, ease: "power3.out"}}, {meio + 0.45:.2f});']
    return html_f, tl


def linha_do_tempo(cenas):
    """Narração manda no tempo das cenas (função do piloto); a tela final entra depois, sem narração."""
    total, narracao = P.linha_do_tempo()
    return total, narracao


def montar_html(ep, cenas, entradas, total, blocos, variante, projeto):
    if os.path.isdir(projeto):
        shutil.rmtree(projeto)
    pasta = os.path.join(projeto, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    for c in cenas:
        if c.get("tipo") in ("gancho", "arte", "cartela") and c.get("fundo"):
            fundo_escuro(ep, c, pasta, 0.30 if c.get("tipo") != "gancho" else 0.38)
        elif c.get("foto"):
            preparar_foto(ep, c, pasta)

    html_c, tl = [], []
    for n, c in enumerate(cenas):
        cid, ini, dur, tipo = c["id"], c["ini"], c["dur"], c.get("tipo", "foto")
        fim = round(ini + dur, 3)
        abre = f'\n    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">'
        fundo = (f'<div class="fundo"><img id="{cid}-fundo" src="./assets/{cid}-fundo.jpg" alt="" /></div>'
                 if c.get("fundo") else '<div class="arte-fundo"></div>')
        if c.get("fundo"):
            tl.append(f'tl.fromTo("#{cid}-fundo", {{scale: 1.0}}, {{scale: 1.12, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
        if tipo == "gancho":
            l1, l2 = (c.get("texto") or ["", ""]) + [""] * (2 - len(c.get("texto") or []))
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{fundo}<div class="barra"></div>
        <div class="gancho" style="top: 560px;"><div id="{cid}-g1" class="gl1">{e(l1)}</div>
        <div id="{cid}-g2" class="gl2">{e(l2)}</div></div></div></div>""")
            tl += [f'tl.from("#{cid}-fundo", {{opacity: 0, duration: 0.8, ease: "none"}}, {ini:.2f});' if c.get("fundo") else "",
                   f'tl.from("#{cid}-g1", {{y: 80, opacity: 0, duration: 0.6, ease: "expo.out"}}, {ini + 0.1:.2f});',
                   f'tl.from("#{cid}-g2", {{y: 60, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.4:.2f});',
                   f'tl.fromTo("#{cid}-g1", {{scale: 1}}, {{scale: 1.06, duration: {max(0.5, dur - 0.5):.2f}, ease: "none"}}, {ini + 0.5:.2f});']
        elif tipo == "arte":   # arte da casa: pessoa sem foto em domínio público entra só com o nome
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{fundo}<div class="barra"></div>
        <div class="arte"><div id="{cid}-selo" class="selo">{e(c.get('selo', 'CALENDÁRIO AFRO'))}</div>
          <div id="{cid}-n" class="an">{e(c['nome'])}</div><div id="{cid}-l" class="al"></div>
          <div id="{cid}-s" class="as">{e(c.get('sub', ''))}</div></div>
        <img class="logo" src="./assets/logo.png" alt="Áfricas Play" style="top: 1700px;" /></div></div>""")
            tl += [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#{cid}-n", {{y: 70, opacity: 0, duration: 0.6, ease: "expo.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#{cid}-l", {{scaleX: 0, transformOrigin: "0 50%", duration: 0.5, ease: "power3.out"}}, {ini + 0.8:.2f});',
                   f'tl.from("#{cid}-s", {{y: 40, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.95:.2f});',
                   f'tl.fromTo("#{cid}-n", {{scale: 1}}, {{scale: 1.05, transformOrigin: "0 50%", duration: {dur:.2f}, ease: "none"}}, {ini:.2f});']
        elif tipo == "cartela":   # número ou frase forte (no máximo uma toda escura por vídeo)
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{fundo}<div class="barra"></div>
        <div class="cart"><div id="{cid}-selo" class="selo">{e(c.get('selo', ''))}</div>
          <div id="{cid}-t1" class="c1">{e(c['t1'])}</div><div id="{cid}-t2" class="c2">{e(c.get('t2', ''))}</div></div>
      </div></div>""")
            tl += [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#{cid}-t1", {{y: 60, opacity: 0, duration: 0.55, ease: "expo.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#{cid}-t2", {{y: 50, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.7:.2f});']
        else:   # foto
            kw = f'<div id="{cid}-kw" class="kw">{e(c["kw"])}</div>' if c.get("tem_recorte") else ""
            pessoa = f'<img class="pessoa" src="./assets/{cid}-pessoa.png" alt="" />' if c.get("tem_recorte") else ""
            selo = f'<div id="{cid}-selo" class="selo selo-cena">{e(c["selo"])}</div>' if c.get("selo") else ""
            if c.get("moldura"):
                x, y = (L - c["mw"]) // 2, 60 + (1120 - c["mh"]) // 2
                corpo = (f'<div class="bgm"><img id="{cid}-bg" src="./assets/{cid}-bg.jpg" alt="" /></div>'
                         f'<div class="moldura" style="left: {x}px; top: {y}px; width: {c["mw"]}px; height: {c["mh"]}px;">'
                         f'<div id="{cid}-cam" class="cam" style="width: 100%; height: 100%; transform-origin: '
                         f'{c.get("origem", "50% 35%")};"><img src="./assets/{cid}.jpg" alt="{e(c["rotulo"])}" />'
                         f'{kw}{pessoa}</div></div>')
                tl.append(f'tl.fromTo("#{cid}-bg", {{scale: 1.0}}, {{scale: 1.06, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});')
                fimz = 1.05 if c["mov"] == "lento" else 1.09
                tl.append(f'tl.fromTo("#{cid}-cam", {{scale: 1.0}}, {{scale: {fimz}, duration: {dur:.2f}, '
                          f'ease: "{"none" if c["mov"] == "lento" else "sine.inOut"}"}}, {ini:.2f});')
            else:
                larga = " larga" if c["mov"] == "passeia" else ""
                corpo = (f'<div class="janela"><div id="{cid}-cam" class="cam{larga}" style="transform-origin: '
                         f'{c.get("origem", "50% 35%")};"><img src="./assets/{cid}.jpg" alt="{e(c["rotulo"])}" />'
                         f'{kw}{pessoa}</div></div>')
                tl += E.camera_tl(c, ini, dur)
            html_c.append(abre + f"""<div id="{cid}-seam" class="seam">{corpo}<div class="preto-leve"></div>
        <div class="barra"></div><div id="{cid}-rot" class="rotulo">{e(c['rotulo'])}</div>{selo}</div></div>""")
            if c.get("tem_recorte"):
                tl += [f'tl.fromTo("#{cid}-kw", {{x: 900, opacity: 0}}, {{x: -1300, opacity: 1, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});',
                       f'tl.to("#{cid}-kw", {{opacity: 0, duration: 0.3, ease: "none"}}, {fim - 0.3:.2f});']
            tl.append(f'tl.from("#{cid}-rot", {{opacity: 0, duration: 0.6, ease: "none"}}, {ini + 0.5:.2f});')
            if selo:
                tl.append(f'tl.from("#{cid}-selo", {{y: 30, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});')
        if n:
            tl += E.entrada_tl(entradas[n - 1], cid, ini)
        if n + 1 < len(cenas):
            tl += E.saida_tl(entradas[n], cid, fim)
    # tela final padrão, depois da última cena narrada
    html_f, tl_f = tela_final(total, T_FINAL, variante, ep.assunto())
    html_c.append(html_f)
    tl += tl_f
    total_v = round(total + T_FINAL, 2)
    for k, b in enumerate(blocos):   # legenda: até 3 palavras, a falada em amarelo
        ini = max(0.0, b[0]["inicio"] - 0.05)
        prox = blocos[k + 1][0]["inicio"] - 0.05 if k + 1 < len(blocos) else total
        dur = round(max(0.3, min(prox, b[-1]["fim"] + 0.6) - ini), 3)
        spans = "".join(f'<span id="w{k}_{j}">{e(p["palavra"])}</span>' for j, p in enumerate(b))
        html_c.append(f'\n    <div id="l{k}" class="clip" data-start="{ini:.3f}" data-duration="{dur}" '
                      f'data-track-index="1" style="background: transparent;"><div class="leg">{spans}</div></div>')
        for j, p in enumerate(b):
            tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffcc00"}}, {p["inicio"]:.3f});')
            if j + 1 < len(b):
                tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffffff"}}, {b[j + 1]["inicio"]:.3f});')
    tl = [x for x in tl if x]
    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{E.CSS}{CSS_EP}</style>
</head>
<body>
<div id="root" data-composition-id="episodio" data-start="0" data-duration="{total_v}" data-width="{L}" data-height="{A}">
  {''.join(html_c)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total_v - 0.01});
    window.__timelines.episodio = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(projeto, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    return total_v


def renderizar(projeto, narracao, total_v, final, largura=L):
    hf = ["npx", "-y", "hyperframes@latest"]
    subprocess.run(hf + ["lint"], cwd=projeto)
    mudo = final + ".mudo.mp4"
    rodar(hf + ["render", "--output", mudo, "--fps", str(FPS), "--quality", "high"], cwd=projeto)
    bruto = final + ".bruto.mp4"
    rodar(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", narracao, "-stream_loop", "-1", "-i", P.MUSICA,
           "-filter_complex",
           f"[1:a]apad,atrim=0:{total_v}[nar];"
           f"[2:a]atrim=0:{total_v},lowpass=f=3200,volume=0.14,afade=t=in:d=1.5,afade=t=out:st={total_v - 2.5}:d=2.5[m];"
           "[nar]asplit=2[v][vk];"
           "[m][vk]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[md];"
           "[v][md]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-t", str(total_v), bruto])
    E.normalizar_volume(bruto, final)
    for a in (mudo, bruto):
        os.remove(a)
    dv, da = E.duracao(final, "v:0"), E.duracao(final, "a:0")
    if abs(dv - da) > 0.3:
        raise SystemExit(f"Imagem e som com durações diferentes em {final}")
    return dv, da


def previa_fotos(final, saida, prefixo, n=6):
    """Prévia em foto (manual 5.2): telas principais para aprovação rápida antes do vídeo."""
    dur = E.duracao(final, "v:0")
    caminhos = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        c = os.path.join(saida, f"{prefixo}-tela-{i + 1}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", final, "-frames:v", "1",
                        "-vf", "scale=iw/2:-2", "-q:v", "4", c], check=True)
        caminhos.append(c)
    return caminhos


def guardar(ep, arquivos, msg):
    """Copia para a pasta do aprovado e guarda no galho midia (vídeo nunca vai para o main)."""
    rel = []
    os.makedirs(os.path.join(RAIZ, ep.destino), exist_ok=True)
    for a in arquivos:
        if os.path.abspath(a).startswith(os.path.join(RAIZ, ep.destino)):
            dst = a
        else:
            dst = os.path.join(RAIZ, ep.destino, os.path.basename(a))
            shutil.copy(a, dst)
        rel.append(os.path.relpath(dst, RAIZ))
    rel += [os.path.relpath(os.path.join(ep.voz, f), RAIZ) for f in sorted(os.listdir(ep.voz)) if f.endswith(".wav")]
    if os.environ.get("GITHUB_ACTIONS"):
        rodar(["bash", os.path.join(RAIZ, "guardar_midia.sh"), msg] + sorted(set(rel)), cwd=RAIZ)
    else:
        log("Fora do GitHub: nada foi guardado no galho midia")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sem_trava = "--sem-trava" in sys.argv
    ep = Episodio(args[0], "curto")
    trava(ep, sem_trava)
    cenas = ep.cenas("vertical")
    conferir_fotos(ep, cenas)
    entradas = entradas_auto(cenas)
    preparar_piloto(ep, cenas)
    ids = [f for c in cenas for f in c["falas"]]
    preparar_vozes(ep, ids)
    total, narracao = linha_do_tempo(cenas)
    blocos = P.legendas(narracao)
    saidas, rel = [], {"episodio": ep.id, "formato": "vertical", "foto_x_nome": "ok"}
    for variante in ("reels", "shorts"):
        projeto = os.path.join(RAIZ, "saida-calendario", f"projeto-{ep.id}-{variante}")
        total_v = montar_html(ep, [dict(c) for c in cenas], entradas, total, blocos, variante, projeto)
        final = os.path.join(ep.saida, f"{ep.slug}-vertical-{variante}.mp4")
        dv, da = renderizar(projeto, narracao, total_v, final)
        rel[variante] = {"arquivo": os.path.basename(final), "duracao_imagem": round(dv, 2), "duracao_som": round(da, 2)}
        saidas.append(final)
    saidas += previa_fotos(saidas[0], ep.saida, "vertical")
    rel["recorte_pessoa"] = P.RECORTES
    caminho_rel = os.path.join(ep.saida, "relatorio-vertical.json")
    json.dump(rel, open(caminho_rel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False))
    guardar(ep, saidas + [caminho_rel], f"Calendário Afro: vertical de {ep.id} (Reels e Shorts)")


if __name__ == "__main__":
    main()
