# Piloto do Calendário Afro em vídeo DEITADO (16:9) para o canal do YouTube (pedido por Washington em 29/11/2026).
# NÃO PUBLICA NADA. Mesmo conteúdo do vertical aprovado, com o ROTEIRO COMPLETO e a mesma voz do locutor de FM.
# Diferenças do vertical:
#   - a foto ocupa a tela toda (sem a faixa escura embaixo); só um degradê leve atrás da legenda;
#   - foto pequena ou em pé entra numa moldura nítida sobre a mesma foto desfocada ao fundo (não estoura a imagem);
#   - cartelas com o número ou a frase forte de cada virada da história, para segurar quem assiste;
#   - o resto segue o manual (seção 5.1): Ken Burns, cut-the-curve, legenda de até 3 palavras com a falada em amarelo,
#     palavra-chave só por trás da pessoa e só quando o recorte passa na conferência, trilha baixa e -14 LUFS.
# Reaproveita as vozes já gravadas do vertical (galho midia, ensaio/piloto/voz); grava só as frases que faltam.

import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageFilter  # noqa: E402

import piloto_calendario as P  # noqa: E402  (voz, linha do tempo, legenda e recorte do vertical aprovado)

L, A, FPS = 1920, 1080, 30
SOBRA = 1.3
RAIZ = P.RAIZ
SAIDA = os.path.join(RAIZ, "ensaio", "piloto-deitado")
PROJETO = os.path.join(RAIZ, "ensaio", "piloto-deitado-projeto")
P.SAIDA = SAIDA            # narração, palavras e prévias de recorte do deitado vão para a pasta dele
FOTOS, e, log, rodar = P.FOTOS, P.e, P.log, P.rodar

F = {
    "20": "20_Jo_o_C_ndido_1910.jpg", "01": "01_Joao_Candido.jpg", "02": "02_Jo_o_Candido.png",
    "05": "05_Jo_o_C_ndido_lendo_o_manifesto_da_Revolta_da_Chibata.jpg",
    "06": "06_Jo_o_C_ndido_entrega_o_comando_do_Minas_Geraes_ao_capit_o_Pe.jpg",
    "07": "07_Jornal_Correio_da_Manh_em_24_de_novembro_de_1910.jpg",
    "09": "09_Jo_o_C_ndido_em_viagem_a_Porto_Alegre_a_fim_de_receber_pens_.jpg",
    "10": "10_Jo_o_C_ndido_1963_.jpg", "11": "11_Jo_o_C_ndido_1963.jpg",
    "17": "17_Revolta_Naval_-_entrada_para_o_Batalh_o_Naval_danificada_dur.jpg",
    "22": "22_E_Minas_Geraes_1910.jpg", "23": "23_Brazilian_battleship_Minas_Geraes_firing_a_broadside.jpg",
    "25": "25_Minas_Geraes_launch.jpg",
}

# tipo: gancho | cheia (foto na tela toda) | moldura (foto nítida sobre ela mesma desfocada) | cartela | final
# "pessoa": a foto mostra João Cândido (conferência foto × nome pelo nome do arquivo).
CENAS = [
    {"id": "c01", "tipo": "gancho", "fundo": F["20"], "pessoa": True, "origem": "50% 30%",
     "sem_legenda": ["b1_0"], "falas": ["b1_0", "b1_1"]},
    {"id": "c02", "tipo": "moldura", "foto": F["20"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido · 1910", "selo": "CALENDÁRIO AFRO", "kw": "MARINHEIRO", "falas": ["b1_2"]},
    {"id": "c03", "tipo": "cartela", "fundo": F["02"], "pessoa": True, "origem": "50% 35%",
     "estilo": "moldura", "selo": "NASCIMENTO", "t1": "1880", "t2": "Encruzilhada do Sul · Rio Grande do Sul", "falas": ["b2_0"]},
    {"id": "c04", "tipo": "moldura", "foto": F["25"], "mov": "aproxima",
     "rotulo": "Encouraçado Minas Geraes logo após o lançamento · 1908", "falas": ["b2_1"]},
    {"id": "c05", "tipo": "cartela", "fundo": F["01"], "pessoa": True, "origem": "45% 40%",
     "selo": "NA MARINHA", "t1": "A abolição", "t2": "não tinha chegado aos navios", "falas": ["b2_2"]},
    {"id": "c06", "tipo": "cheia", "foto": F["22"], "mov": "aproxima", "origem": "50% 50%",
     "rotulo": "Encouraçado Minas Geraes · 1910", "falas": ["b3_0"]},
    {"id": "c07", "tipo": "cheia", "foto": F["07"], "mov": "passeia", "origem": "50% 30%",
     "rotulo": "Correio da Manhã · 24 de novembro de 1910", "falas": ["b3_1"]},
    {"id": "c08", "tipo": "cheia", "foto": F["23"], "mov": "aproxima", "origem": "40% 45%",
     "rotulo": "Canhões do Minas Geraes em teste · 1909", "falas": ["b3_2"]},
    {"id": "c09", "tipo": "moldura", "foto": F["01"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido (ao centro) no Minas Geraes · 1910", "kw": "LÍDER", "falas": ["b3_3"]},
    {"id": "c10", "tipo": "moldura", "foto": F["05"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido (à direita) lê o manifesto · 1910", "kw": "DIGNIDADE", "falas": ["b4_0", "b4_1"]},
    {"id": "c11", "tipo": "cartela", "fundo": F["07"], "origem": "50% 30%",
     "selo": "CORREIO DA MANHÃ · 1910", "t1": "“A chibata avilta.”", "t2": "João Cândido", "escura": True,
     "falas": ["b4_2"]},
    {"id": "c12", "tipo": "moldura", "foto": F["06"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido (batendo continência) entrega o comando · 1910", "kw": "CINCO DIAS",
     "falas": ["b4_3"]},
    {"id": "c13", "tipo": "cheia", "foto": F["17"], "mov": "aproxima", "origem": "50% 50%", "margem": 0.05,
     "rotulo": "Batalhão Naval, Ilha das Cobras · dezembro de 1910", "falas": ["b5_0", "b5_1"]},
    {"id": "c14", "tipo": "cartela", "fundo": F["17"], "origem": "50% 50%", "margem": 0.05,
     "estilo": "moldura", "selo": "ILHA DAS COBRAS", "t1": "18 presos na cela", "t2": "Só 2 saíram vivos", "falas": ["b5_2", "b5_3"]},
    {"id": "c15", "tipo": "moldura", "foto": F["02"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido durante o julgamento · 1912", "kw": "ABSOLVIDO", "falas": ["b5_4"]},
    # foto com um rapaz branco ao lado: corta para ficar só João Cândido (regra: foco na pessoa negra)
    {"id": "c16", "tipo": "moldura", "foto": F["10"], "corte": (0, 0, 0.55, 1), "pessoa": True, "recorte": True,
     "mov": "aproxima", "rotulo": "João Cândido · 1963 · Fundo Correio da Manhã", "kw": "TRABALHO",
     "falas": ["b6_0"]},
    {"id": "c17", "tipo": "moldura", "foto": F["11"], "pessoa": True, "recorte": True, "mov": "lento",
     "rotulo": "João Cândido · 1963 · Fundo Correio da Manhã", "kw": "MEMÓRIA", "falas": ["b6_1"]},
    {"id": "c18", "tipo": "cartela", "fundo": F["09"], "pessoa": True, "origem": "50% 35%",
     "selo": "LEI FEDERAL", "t1": "2008", "t2": "Anistia, quase cem anos depois", "falas": ["b7_0"]},
    {"id": "c19", "tipo": "moldura", "foto": F["20"], "pessoa": True, "recorte": True, "mov": "aproxima",
     "rotulo": "João Cândido, o Almirante Negro", "selo": "O ALMIRANTE NEGRO", "kw": "SÍMBOLO",
     "falas": ["b7_1"]},
    {"id": "c20", "tipo": "final", "falas": ["b8_0"]},
]
# Entrada de cada cena a partir da segunda: corte com desfoque só nas viradas (novembro de 1910 e "a promessa
# durou pouco"); zoom inverso uma vez só, na morte dele.
ENTRADAS = ["zoom", "curva-esq", "curva-esq", "curva-esq", "foco", "curva-esq", "curva-esq", "curva-esq",
            "curva-esq", "curva-esq", "curva-esq", "foco", "curva-esq", "curva-esq", "curva-esq", "zoom-inverso",
            "curva-cima", "curva-cima", "curva-cima"]
P.CENAS = CENAS            # a linha do tempo e a legenda do vertical passam a usar estas cenas


def conferir_fotos():
    import re
    erros = []
    for c in CENAS:
        arq = c.get("foto") or c.get("fundo")
        if not arq:
            continue
        if not os.path.exists(os.path.join(FOTOS, arq)):
            erros.append(f"foto não encontrada: {arq}")
        if c.get("pessoa") and not re.search(r"Jo_{0,2}a?_{0,2}o_C_{0,2}a?_{0,2}n?_{0,2}dido|Joao_Candido", arq):
            erros.append(f"{arq} não tem o nome de João Cândido")
    if erros:
        raise SystemExit("CONFERÊNCIA FOTO × NOME FALHOU:\n" + "\n".join(erros))
    log("Conferência foto × nome: ok")


# ---------------- Fotos ----------------
def abrir(arq, margem=0, corte=None):
    img = Image.open(os.path.join(FOTOS, arq)).convert("RGB")
    if corte:   # (x0, y0, x1, y1) em fração da foto
        img = img.crop((int(img.width * corte[0]), int(img.height * corte[1]),
                        int(img.width * corte[2]), int(img.height * corte[3])))
    if margem:
        mx, my = int(img.width * margem), int(img.height * margem)
        img = img.crop((mx, my, img.width - mx, img.height - my))
    return P.T.tratar(img, historica=True)


def fundo_desfocado(img, origem, destino, escuro=0.36):
    f = P.E.recorte_foco(img, int(L * 1.12), int(A * 1.12), origem)
    f.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * escuro)).save(destino, quality=88)


def preparar(c, pasta):
    cid = c["id"]
    if c["tipo"] in ("gancho", "cartela"):
        img = abrir(c["fundo"], c.get("margem", 0))
        fundo_desfocado(img, c.get("origem", "50% 40%"), os.path.join(pasta, f"{cid}-bg.jpg"),
                        0.30 if c.get("escura") else 0.22)
        if c.get("estilo") == "moldura":
            # Moldura com texto ao lado (aprovada por Washington em 29/11/2026, intercalada com a lateral):
            # a mesma foto desfocada ao fundo e, à direita, a foto inteira nítida numa moldura.
            h = int(min(740, max(560, img.height * 1.9)))   # para acima da legenda
            w = int(h * img.width / img.height)
            if w > 900:
                w, h = 900, int(900 * img.height / img.width)
            c["mw"], c["mh"] = w, h
            c["mx"], c["my"] = L - w - 170, 80 + (740 - h) // 2
            img.resize((int(w * SOBRA), int(h * SOBRA)), Image.LANCZOS).filter(
                ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3)).save(
                os.path.join(pasta, f"{cid}-painel.jpg"), quality=92)
        elif not c.get("escura"):
            # Lateral (pedido de Washington em 29/11/2026): a foto nítida ocupa a direita, com a parte
            # principal à mostra; o texto vai no lado esquerdo, escurecido. A imagem é o nosso forte.
            # painel de 900 a 1150 px (até 60% da tela), recortado na parte principal da foto
            w = int(max(900, min(1150, A * img.width / img.height)))
            c["pw"] = w
            painel = P.E.recorte_foco(img, int(w * SOBRA), int(A * SOBRA), c.get("origem", "50% 40%"))
            painel.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3)).save(
                os.path.join(pasta, f"{cid}-painel.jpg"), quality=92)
        return
    img = abrir(c["foto"], c.get("margem", 0), c.get("corte"))
    if c["tipo"] == "cheia":
        w = int((2600 if c["mov"] == "passeia" else L) * SOBRA)
        c["w"], c["h"] = (2600 if c["mov"] == "passeia" else L), A
        final = P.E.recorte_foco(img, w, int(A * SOBRA), c["origem"])
    else:   # moldura: a foto inteira, sem corte, numa altura que não estoura a imagem
        h = int(min(800, max(560, img.height * 1.9)))
        w = int(h * img.width / img.height)
        if w > 1500:
            w, h = 1500, int(1500 * img.height / img.width)
        c["w"], c["h"] = w, h
        c["x"], c["y"] = (L - w) // 2, 70 + (800 - h) // 2
        final = img.resize((int(w * SOBRA), int(h * SOBRA)), Image.LANCZOS)
        fundo_desfocado(img, "50% 40%", os.path.join(pasta, f"{cid}-bg.jpg"))
    final = final.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3))
    foto = os.path.join(pasta, f"{cid}.jpg")
    final.save(foto, quality=92)
    c["tem_recorte"] = bool(c.get("recorte")) and P.recorte_pessoa(foto, os.path.join(pasta, f"{cid}-pessoa.png"))


# ---------------- HTML ----------------
CSS_H = """
#root { width: 1920px; height: 1080px; }
.barra { width: 1920px; height: 10px; }
.bg { position: absolute; left: -96px; top: -54px; width: 2112px; height: 1188px; display: block; }
.camh { position: absolute; left: 0; top: 0; }
.camh > img { width: 100%; height: 100%; display: block; }
.camh .pessoa { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.card { position: absolute; overflow: hidden; border-radius: 14px; box-shadow: 0 24px 70px rgba(0,0,0,.65); }
.kwh { position: absolute; left: 0; white-space: nowrap; font-weight: 800; color: rgba(255,255,255,.88);
       line-height: 1; letter-spacing: 3px; }
.degrade { position: absolute; inset: 0; pointer-events: none;
           background: linear-gradient(180deg, rgba(0,0,0,.45) 0px, rgba(0,0,0,0) 170px, rgba(0,0,0,0) 640px,
                                       rgba(0,0,0,.78) 1080px); }
.rot { position: absolute; left: 70px; top: 40px; font-weight: 500; font-size: 28px; color: #e6e6e6;
       text-shadow: 0 2px 10px rgba(0,0,0,.8); }
.seloh { position: absolute; left: 70px; top: 92px; }
.legh { position: absolute; left: 120px; right: 120px; top: 905px; text-align: center; font-weight: 800;
        font-size: 74px; line-height: 1.08; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,.9); }
.legh span { display: inline-block; margin: 0 12px; }
.cart { position: absolute; left: 150px; right: 150px; top: 250px; }
.cart .ct1 { font-weight: 800; font-size: 170px; line-height: 1; color: #ffcc00; margin-top: 34px; }
.cart .ct2 { font-weight: 800; font-size: 76px; line-height: 1.1; margin-top: 22px; }
.gh { position: absolute; left: 150px; top: 230px; }
.gh .n { font-weight: 800; font-size: 330px; line-height: .9; color: #ffcc00; }
.gh .c { font-weight: 800; font-size: 130px; line-height: 1; letter-spacing: 2px; }
.fim { position: absolute; left: 150px; top: 170px; }
.fim .f1 { font-weight: 800; font-size: 150px; line-height: 1; }
.fim .f2 { font-weight: 800; font-size: 150px; line-height: 1; color: #ffcc00; }
.fim .lojas { margin-top: 56px; }
.fim .siteh { font-weight: 800; font-size: 60px; margin-top: 48px; }
.fim .siteh b { color: #ffcc00; }
.logoh { position: absolute; right: 150px; top: 330px; width: 460px; }
.lado { position: absolute; right: 0; top: 0; height: 1080px; overflow: hidden; }
.lado img { width: 100%; height: 100%; display: block; transform-origin: 60% 40%; }
.lado-fade { -webkit-mask-image: linear-gradient(90deg, transparent 0, #000 22%);
             mask-image: linear-gradient(90deg, transparent 0, #000 22%); }
.lado-sombra { position: absolute; inset: 0;
               background: linear-gradient(90deg, rgba(10,10,10,.92) 0px, rgba(10,10,10,.82) 640px,
                                           rgba(10,10,10,0) 980px); }
.lateral .cart, .lateral.gh { right: auto; width: 760px; }
.lateral .cart .ct1 { font-size: 132px; line-height: 1.02; }
.lateral .cart .ct2 { font-size: 64px; }
.lateral.gh .c { font-size: 112px; }
"""


def kw_html(c, w, h):
    if not c.get("tem_recorte"):
        return "", []
    fs = int(h * (0.24 if c["tipo"] == "cheia" else 0.2))
    largura = int(len(c["kw"]) * fs * 0.72)
    cid, ini, dur = c["id"], c["ini"], c["dur"]
    html_kw = (f'<div id="{cid}-kw" class="kwh" style="top: {int(h * 0.1)}px; font-size: {fs}px;">'
               f'{e(c["kw"])}</div>')
    tl = [f'tl.fromTo("#{cid}-kw", {{x: {int(w * 0.85)}, opacity: 0}}, {{x: {-largura}, opacity: 1, '
          f'duration: {dur:.2f}, ease: "none"}}, {ini:.2f});',
          f'tl.to("#{cid}-kw", {{opacity: 0, duration: 0.3, ease: "none"}}, {ini + dur - 0.3:.2f});']
    return html_kw, tl


def camera(c, alvo):
    ini, dur = c["ini"], c["dur"]
    if c["mov"] == "passeia":
        return [f'tl.fromTo("{alvo}", {{x: 0, scale: 1.0}}, {{x: {L - c["w"]}, scale: 1.04, duration: {dur:.2f}, '
                f'ease: "sine.inOut"}}, {ini:.2f});']
    fim = 1.10 if c["mov"] == "lento" else 1.16
    if c["tipo"] == "moldura":
        fim = 1.05 if c["mov"] == "lento" else 1.09
    ease = "none" if c["mov"] == "lento" else "sine.inOut"
    return [f'tl.fromTo("{alvo}", {{scale: 1.0}}, {{scale: {fim}, duration: {dur:.2f}, ease: "{ease}"}}, {ini:.2f});']


def montar_html(total, blocos):
    if os.path.isdir(PROJETO):
        shutil.rmtree(PROJETO)
    pasta = os.path.join(PROJETO, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(P.R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(P.R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    for c in CENAS:
        if c["tipo"] != "final":
            preparar(c, pasta)

    cenas, tl = [], []
    for n, c in enumerate(CENAS):
        cid, ini, dur, tipo = c["id"], c["ini"], c["dur"], c["tipo"]
        fim = round(ini + dur, 3)
        abre = f'\n    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">'
        bg = f'<img id="{cid}-bg" class="bg" src="./assets/{cid}-bg.jpg" alt="" />'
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
        if tipo in ("gancho", "cartela"):
            tl += [f'tl.fromTo("#{cid}-bg", {{scale: 1.0}}, {{scale: 1.08, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});']
        if tipo == "gancho":
            cenas.append(abre + f"""<div id="{cid}-seam" class="seam">{bg}<div class="barra"></div>
        <div class="gh{' lateral' if c.get('pw') else ''}"><div id="g1" class="n">250</div><div id="g2" class="c">CHIBATADAS</div></div>
      </div></div>""")
            tl += [f'tl.from("#{cid}-bg", {{opacity: 0, duration: 0.8, ease: "none"}}, 0);',
                   'tl.from("#g1", {y: 80, opacity: 0, duration: 0.6, ease: "expo.out"}, 0.1);',
                   'tl.from("#g2", {y: 60, opacity: 0, duration: 0.5, ease: "power3.out"}, 0.4);',
                   f'tl.fromTo("#g1", {{scale: 1}}, {{scale: 1.06, duration: {dur - 0.5:.2f}, ease: "none"}}, 0.5);']
        elif tipo == "cartela":
            cenas.append(abre + f"""<div id="{cid}-seam" class="seam{' lateral' if c.get('pw') or c.get('mw') else ''}">{bg}<div class="degrade"></div><div class="barra"></div>
        <div class="cart"><div id="{cid}-selo" class="selo">{e(c['selo'])}</div>
          <div id="{cid}-t1" class="ct1">{e(c['t1'])}</div><div id="{cid}-t2" class="ct2">{e(c['t2'])}</div></div>
      </div></div>""")
            tl += [f'tl.from("#{cid}-selo", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#{cid}-t1", {{y: 60, opacity: 0, duration: 0.55, ease: "expo.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#{cid}-t2", {{y: 50, opacity: 0, duration: 0.5, ease: "power3.out"}}, {ini + 0.7:.2f});']
        elif tipo == "final":
            cenas.append(abre + f"""<div id="{cid}-seam" class="seam"><div class="barra"></div>
        <div class="fim"><div id="a1" class="f1">BAIXE</div><div id="a2" class="f2">O APP</div>
          <div class="lojas">
            <div id="lg" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
            <div id="la" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
          </div>
          <div id="site" class="siteh">app.<b>africas</b>.com.br</div></div>
        <img id="lo" class="logoh" src="./assets/logo.png" alt="Áfricas Play" />
      </div></div>""")
            tl += [f'tl.from("#a1", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#a2", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#lg", {{y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.7:.2f});',
                   f'tl.from("#la", {{y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.85:.2f});',
                   f'tl.from("#site", {{y: 40, opacity: 0, duration: 0.45, ease: "power2.out"}}, {ini + 1.0:.2f});',
                   f'tl.from("#lo", {{opacity: 0, scale: 0.9, duration: 0.6, ease: "power2.out"}}, {ini + 0.6:.2f});']
        else:
            w, h = c["w"], c["h"]
            kw, tl_kw = kw_html(c, w, h)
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
            cenas.append(abre + f"""<div id="{cid}-seam" class="seam">{corpo}<div class="degrade"></div>
        <div class="barra"></div><div id="{cid}-rot" class="rot">{e(c['rotulo'])}</div>{selo}</div></div>""")
            tl += camera(c, f"#{cid}-cam") + tl_kw
            tl.append(f'tl.from("#{cid}-rot", {{opacity: 0, duration: 0.6, ease: "none"}}, {ini + 0.5:.2f});')
            if selo:
                tl.append(f'tl.from("#{cid}-selo", {{y: 30, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});')
        if n:
            tl += P.E.entrada_tl(ENTRADAS[n - 1], cid, ini)
        if n + 1 < len(CENAS):
            tl += P.E.saida_tl(ENTRADAS[n], cid, fim)

    for k, b in enumerate(blocos):   # legenda: até 3 palavras, a falada em amarelo
        ini = max(0.0, b[0]["inicio"] - 0.05)
        prox = blocos[k + 1][0]["inicio"] - 0.05 if k + 1 < len(blocos) else total
        dur = round(max(0.3, min(prox, b[-1]["fim"] + 0.6) - ini), 3)
        spans = "".join(f'<span id="w{k}_{j}">{e(p["palavra"])}</span>' for j, p in enumerate(b))
        cenas.append(f'\n    <div id="l{k}" class="clip" data-start="{ini:.3f}" data-duration="{dur}" '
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
<style>{P.E.CSS}{CSS_H}</style>
</head>
<body>
<div id="root" data-composition-id="deitado" data-start="0" data-duration="{total}" data-width="{L}" data-height="{A}">
  {''.join(cenas)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total - 0.01});
    window.__timelines.deitado = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(PROJETO, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)


def main():
    os.makedirs(SAIDA, exist_ok=True)
    conferir_fotos()
    ids = [f for c in CENAS for f in c["falas"]]
    P.gravar_vozes(ids)
    total, narracao = P.linha_do_tempo()
    blocos = P.legendas(narracao)
    montar_html(total, blocos)
    hf = ["npx", "-y", "hyperframes@latest"]
    subprocess.run(hf + ["lint"], cwd=PROJETO)
    mudo = os.path.join(SAIDA, "mudo.mp4")
    rodar(hf + ["render", "--output", mudo, "--fps", str(FPS), "--quality", "high"], cwd=PROJETO)
    bruto = os.path.join(SAIDA, "bruto.mp4")
    rodar(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", narracao, "-stream_loop", "-1", "-i", P.MUSICA,
           "-filter_complex",
           f"[2:a]atrim=0:{total},lowpass=f=3200,volume=0.14,afade=t=in:d=1.5,afade=t=out:st={total - 2.5}:d=2.5[m];"
           "[1:a]asplit=2[v][vk];"
           "[m][vk]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[md];"
           "[v][md]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-t", str(total), bruto])
    final = os.path.join(SAIDA, "piloto-joao-candido-youtube.mp4")
    P.E.normalizar_volume(bruto, final)
    for a in (mudo, bruto):
        os.remove(a)
    dv, da = P.E.duracao(final, "v:0"), P.E.duracao(final, "a:0")
    rel = {"episodio": "João Cândido (piloto deitado, YouTube)", "duracao_imagem": round(dv, 2),
           "duracao_som": round(da, 2), "falas": ids, "foto_x_nome": "ok",
           "recorte_pessoa": {c["id"]: c.get("tem_recorte", False) for c in CENAS if c.get("recorte")},
           "conferencia_recorte": P.RECORTES}
    json.dump(rel, open(os.path.join(SAIDA, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False))
    if abs(dv - da) > 0.3:
        raise SystemExit("Imagem e som com durações diferentes")


if __name__ == "__main__":
    main()
