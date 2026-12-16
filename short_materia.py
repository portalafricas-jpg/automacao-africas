# Short de uma matéria só (passo 3, proposta aprovada por Washington em 29/11/2026).
# Só YouTube no começo, 3 por dia (9h, 15h e 21h), narrado pelo locutor masculino padrão, visual do HyperFrames.
# Regras: título da própria notícia; nada de data nem "hoje" dentro do vídeo nem no título/descrição do YouTube;
# link da matéria na descrição; sem voz pronta, o Short não sai; matéria com Short não entra no Radar das 19h.
#
# Teste (não publica nada):  python short_materia.py teste
import glob
import html
import json
import os
import random
import re
import shutil
import subprocess
import sys
import urllib.request

import redes as R
import video as V
import hyperframes_radar as H
import narracao as N

L, A, FPS = 1080, 1920, 30
PROJETO = os.path.join(R.PASTA, "ensaio", "short-materia-projeto")
SAIDA_TESTE = os.path.join(R.PASTA, "ensaio", "short-materia")
FIM_FALA = 0.8     # respiro depois de cada frase narrada
INICIO_FALA = 0.5  # a fala começa meio segundo depois da troca de cena


def log(t):
    print(t, flush=True)


def e(t):
    return html.escape(t, quote=True)


# ---------------- Roteiro (Claude) ----------------
INSTRUCAO = (
    "Você é editor do portal Áfricas (jornalismo negro) e escreve o roteiro narrado de um YouTube Short de 30 a 45 "
    "segundos sobre UMA matéria. Use só fatos que estão no texto; não invente nada. Português do Brasil, tom direto "
    "e popular. O texto será lido por um locutor, então: tudo por extenso, sem abreviações e sem siglas (São Paulo, "
    "não SP; Estados Unidos, não EUA); todo número diz o que conta (aos 75 anos, 10 mil pessoas), nunca número solto. "
    "O vídeo fica no ar por muito tempo: não use datas, dias da semana, anos recentes nem 'hoje', 'ontem', 'amanhã', "
    "'nesta semana', 'recentemente'. Nunca use 'escravo' (use 'escravizado'). Sem emoji.\n"
    "Campos:\n"
    "- abertura: o título da notícia, reescrito só para ser lido em voz alta (mesmo fato, por extenso), "
    "no máximo 14 palavras, sem ponto final.\n"
    "- frases: de 3 a 4 frases curtas que contam a notícia (o que, quem, onde, por que importa para a população "
    "negra), cada uma com 12 a 24 palavras; no total, de 60 a 85 palavras.\n"
    "- palavras_chave: uma palavra-chave forte por frase (uma palavra só, em maiúsculas, do próprio texto).")

FERRAMENTA = {"name": "roteiro_short", "description": "Roteiro narrado do Short",
              "input_schema": {"type": "object", "properties": {
                  "abertura": {"type": "string"},
                  "frases": {"type": "array", "items": {"type": "string"}},
                  "palavras_chave": {"type": "array", "items": {"type": "string"}}},
                  "required": ["abertura", "frases", "palavras_chave"]}}


CATEGORIAS = {"politica": "Política", "mundo": "Mundo", "cotidiano": "Cotidiano", "cultura": "Cultura",
              "ancestralidade": "Ancestralidade", "protagonista": "Protagonista"}


def registro(post):
    return V.ficha(post)


def categoria(post):
    cat = (post.get("categoria") or "").strip()
    if not cat or cat.lower() == "radar":
        cat = CATEGORIAS.get((registro(post).get("categoria") or "").lower(), "Notícia")
    return cat


def card_ou_print(post):
    """Card com texto ou print de rede social disputa espaço com a legenda: o Short prefere foto de verdade."""
    credito = (registro(post).get("credito_imagem") or post.get("credito") or "").lower()
    return any(t in credito for t in ("rede social", "redes sociais", "print", "instagram", "facebook", "card"))


def texto_da_materia(post):
    """Texto completo: ficha do robô do portal; senão o RSS do site; senão a página; por último a linha fina."""
    corpo = R.limpar_html(registro(post).get("corpo_html") or "")
    if len(corpo) > 300:
        return corpo
    try:
        for it in R.ler_rss_site():
            if it["link"] == post["link"] and it.get("texto"):
                return it["texto"]
    except Exception as erro:
        log(f"Short: RSS do site não leu ({erro}).")
    try:   # a matéria já saiu do RSS: lê os parágrafos da própria página
        pagina = R.baixar(post["link"]).decode("utf-8", errors="replace")
        miolo = re.search(r"<article\b.*?</article>", pagina, re.S | re.I)
        paragrafos = re.findall(r"<p\b[^>]*>(.*?)</p>", miolo.group(0) if miolo else pagina, re.S | re.I)
        texto = "\n\n".join(t for t in (R.limpar_html(p) for p in paragrafos) if len(t) > 60)
        if len(texto) > 300:
            log(f"Short: texto lido da página da matéria ({len(texto)} caracteres).")
            return texto
    except Exception as erro:
        log(f"Short: página da matéria não leu ({erro}).")
    log("Short: uso só a linha fina.")
    return post.get("resumo") or registro(post).get("linha_fina") or ""


def roteiro(post):
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        raise RuntimeError("Chave ANTHROPIC_API_KEY não encontrada no cofre.")
    pedido = (f"Título: {post['titulo']}\nLinha fina: {resumo(post)}\nCategoria: {categoria(post)}"
              f"\n\nTexto da matéria:\n{texto_da_materia(post)[:7000]}")
    corpo = json.dumps({"model": R.MODELO, "max_tokens": 1200, "system": INSTRUCAO,
                        "messages": [{"role": "user", "content": pedido}],
                        "tools": [FERRAMENTA], "tool_choice": {"type": "tool", "name": "roteiro_short"}}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
        "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        resposta = json.loads(r.read().decode("utf-8"))
    for bloco in resposta.get("content", []):
        if bloco.get("type") == "tool_use":
            d = bloco["input"]
            frases = [V.por_extenso(f.strip()) for f in d.get("frases", []) if f.strip()][:4]
            chaves = [re.sub(r"[^\wÀ-ÿ]", "", c).upper() for c in d.get("palavras_chave", [])]
            chaves = (chaves + [""] * len(frases))[:len(frases)]
            if len(frases) < 3:
                raise RuntimeError("O Claude devolveu menos de 3 frases.")
            return V.por_extenso(d["abertura"].strip().rstrip(".")), frases, chaves
    raise RuntimeError("O Claude não devolveu o roteiro.")


# ---------------- Escolha da matéria ----------------
def escolher(posts, agora_sp, excluir=(), dias=1):
    """A mais forte do dia (mesma régua do Radar: breaking, alta, parceiro, nota 7) que tenha foto legível."""
    for p in V.escolher(posts, dias, 12, agora_sp, excluir):
        if card_ou_print(p):
            log(f"Short: pulei (card ou print de rede social): {p['titulo'][:60]}")
            continue
        foto = V.foto_do_post(p)
        if foto is not None:
            return p, R.melhorar_foto(foto)
    return None, None


# ---------------- Vídeo (HyperFrames) ----------------
CSS_SHORT = """
.foto-cheia { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
.camera { position: absolute; inset: 0; overflow: hidden; }
.fume { position: absolute; inset: 0;
        background: linear-gradient(180deg, rgba(14,14,14,.35) 0px, rgba(14,14,14,0) 260px, rgba(14,14,14,0) 900px,
                                    rgba(14,14,14,.75) 1250px, rgba(14,14,14,.95) 1560px, #0e0e0e 1920px); }
.abre { position: absolute; left: 90px; right: 140px; top: 1040px; }
.abre .tit { font-weight: 800; font-size: 82px; line-height: 1.1; margin-top: 26px; }
.abre .tit .lin { display: block; }
.fundo-chave { position: absolute; left: 0; right: 0; top: 280px; text-align: center; white-space: nowrap;
               font-weight: 800; font-size: 210px; letter-spacing: 6px; color: rgba(255,255,255,.13); }
.legenda { position: absolute; left: 90px; right: 150px; top: 1290px; height: 230px; }
.grupo { position: absolute; left: 0; top: 0; font-weight: 800; font-size: 92px; line-height: 1.1;
         text-transform: uppercase; opacity: 0; }
.topo-selo { position: absolute; left: 90px; top: 1180px; }
.rodape { position: absolute; left: 90px; right: 150px; top: 1560px; }
.rodape img { width: 300px; }
.final-txt { position: absolute; left: 110px; right: 110px; top: 560px; }
.final-txt .f1 { font-weight: 700; font-size: 74px; line-height: 1.2; }
.final-txt .f3 { font-weight: 800; font-size: 330px; line-height: .95; color: #ffcc00; margin-top: 30px; }
.final-txt .f2 { font-weight: 800; font-size: 120px; line-height: 1; margin-top: 20px; white-space: nowrap; }
.final-txt .f4 { font-weight: 700; font-size: 56px; margin-top: 40px; }
.final-logo { position: absolute; left: 110px; top: 300px; width: 420px; }
.lojas-final { position: absolute; left: 110px; top: 1480px; width: 860px; height: 150px; overflow: hidden; }
"""


def grupos_equilibrados(n, maximo=3):
    """Divide a frase em grupos de 2 ou 3 palavras, sem sobrar palavra sozinha (ex.: 7 = 3 + 2 + 2)."""
    if n <= maximo:
        return [list(range(n))]
    qtd = -(-n // maximo)
    tamanhos = [n // qtd + (1 if i < n % qtd else 0) for i in range(qtd)]
    grupos, ini = [], 0
    for t in tamanhos:
        grupos.append(list(range(ini, ini + t)))
        ini += t
    return grupos


def palavras_html(texto, pre):
    return [f'<span id="{pre}_{k}">{e(p)}</span>' for k, p in enumerate(texto.split())]


def montar_html(post, foto, abertura, frases, chaves, tempos, duracoes, karaoke):
    """tempos/duracoes: início e duração de cada cena (abertura, frases..., final)."""
    if os.path.isdir(PROJETO):
        shutil.rmtree(PROJETO)
    pasta = os.path.join(PROJETO, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    R.cobrir(foto, L, A).save(os.path.join(pasta, "foto.jpg"), quality=92)   # rosto no centro
    cat = categoria(post).upper()
    cenas, tl = [], []
    n = len(frases)
    total = round(tempos[-1] + duracoes[-1], 2)

    # Cena 0: abertura com o título da própria notícia (zoom-through e aproximação lenta no rosto)
    t0, d0 = tempos[0], duracoes[0]
    lins, k = [], 0
    for x in H.linhas_manchete(abertura, 20):
        sp = []
        for pal in x.split():
            sp.append(f'<span id="a_{k}">{e(pal)}</span>')
            k += 1
        lins.append(f'<span class="lin" id="al{len(lins)}">{" ".join(sp)}</span>')
    cenas.append(f"""
    <div id="cam0" class="clip camera" data-start="{t0}" data-duration="{d0}" data-track-index="1" style="z-index:1">
      <img class="foto-cheia" src="./assets/foto.jpg" alt="{e(post['titulo'])}" /></div>
    <div id="c0" class="clip" data-start="{t0}" data-duration="{d0}" data-track-index="0" style="z-index:2">
      <div class="fume"></div><div class="barra"></div>
      <img class="logo" src="./assets/logo.png" alt="Áfricas Play" />
      <div class="abre"><span id="s0" class="selo">{e(cat)}</span><div class="tit">{''.join(lins)}</div></div>
    </div>""")
    tl += [f'tl.fromTo("#cam0", {{scale: 1.35, opacity: 0}}, {{scale: 1.0, opacity: 1, duration: 0.7, ease: "power3.out"}}, {t0});',
           f'tl.fromTo("#cam0 img", {{scale: 1.0}}, {{scale: 1.16, duration: {d0}, ease: "none"}}, {t0});',
           f'tl.from("#s0", {{x: -60, opacity: 0, duration: 0.4, ease: "power3.out"}}, {t0 + 0.35});']
    tl += [f'tl.from("#al{j}", {{y: 50, opacity: 0, duration: 0.45, ease: "power3.out"}}, {round(t0 + 0.5 + 0.12 * j, 2)});'
           for j in range(len(lins))]
    for k2, (a, b) in enumerate(karaoke[0][:k]):
        tl.append(f'tl.set("#a_{k2}", {{color: "#ffcc00"}}, {round(t0 + INICIO_FALA + a, 3)});')
        tl.append(f'tl.set("#a_{k2}", {{color: "#ffffff"}}, {round(t0 + INICIO_FALA + max(b, a + 0.15), 3)});')

    # Cenas das frases: Ken Burns no invólucro, cut-the-curve na entrada, legenda de até 3 palavras
    movimentos = ["rosto", "passeio", "rosto", "emocao"]
    for i, frase in enumerate(frases, 1):
        ti, di = tempos[i], duracoes[i]
        mov = "emocao" if i == n else movimentos[(i - 1) % 3]
        palavras = frase.split()
        grupos = grupos_equilibrados(len(palavras))
        gh = []
        for g_i, g in enumerate(grupos):
            gh.append(f'<div class="grupo" id="g{i}_{g_i}">' +
                      " ".join(f'<span id="w{i}_{w}">{e(palavras[w])}</span>' for w in g) + "</div>")
        cenas.append(f"""
    <div id="cam{i}" class="clip camera" data-start="{ti}" data-duration="{di}" data-track-index="1" style="z-index:1">
      <img class="foto-cheia" src="./assets/foto.jpg" alt="{e(post['titulo'])}" /></div>
    <div id="c{i}" class="clip" data-start="{ti}" data-duration="{di}" data-track-index="0" style="z-index:2">
      <div class="fume"></div><div class="barra"></div>
      <div id="fk{i}" class="fundo-chave">{e(chaves[i - 1])}</div>
      <div class="topo-selo"><span class="selo">{e(cat)}</span></div>
      <div class="legenda">{''.join(gh)}</div>
      <div class="rodape"><img src="./assets/logo.png" alt="Áfricas Play" /></div>
    </div>""")
        # cut-the-curve: desliza 12% da tela e corta no meio do movimento
        tl.append(f'tl.fromTo(["#cam{i}", "#c{i}"], {{x: 130}}, {{x: 0, duration: 0.35, ease: "power3.out"}}, {ti});')
        if mov == "rosto":
            tl.append(f'tl.fromTo("#cam{i} img", {{scale: 1.0}}, {{scale: 1.16, duration: {di}, ease: "none"}}, {ti});')
        elif mov == "passeio":
            tl.append(f'tl.fromTo("#cam{i} img", {{scale: 1.18, x: -70}}, {{scale: 1.18, x: 70, duration: {di}, ease: "none"}}, {ti});')
        else:
            tl.append(f'tl.fromTo("#cam{i} img", {{scale: 1.0}}, {{scale: 1.10, duration: {di}, ease: "none"}}, {ti});')
        tl.append(f'tl.fromTo("#fk{i}", {{x: 160, opacity: 0}}, {{x: -160, opacity: 1, duration: {di}, ease: "none"}}, {ti});')
        tempos_p = karaoke[i][:len(palavras)]
        for g_i, g in enumerate(grupos):
            ini_g = round(ti + INICIO_FALA + tempos_p[g[0]][0], 3) if g[0] < len(tempos_p) else ti + 0.5
            fim_g = (round(ti + INICIO_FALA + tempos_p[grupos[g_i + 1][0]][0], 3)
                     if g_i + 1 < len(grupos) and grupos[g_i + 1][0] < len(tempos_p) else round(ti + di - 0.05, 3))
            tl.append(f'tl.set("#g{i}_{g_i}", {{opacity: 1}}, {ini_g});')
            tl.append(f'tl.set("#g{i}_{g_i}", {{opacity: 0}}, {fim_g});')
            for w in g:
                if w < len(tempos_p):
                    a, b = tempos_p[w]
                    tl.append(f'tl.set("#w{i}_{w}", {{color: "#ffcc00"}}, {round(ti + INICIO_FALA + a, 3)});')
                    tl.append(f'tl.set("#w{i}_{w}", {{color: "#ffffff"}}, {round(ti + INICIO_FALA + max(b, a + 0.15), 3)});')

    # Tela final: BAIXE O APP e o link da matéria na descrição
    tf, df = tempos[-1], duracoes[-1]
    meio = tf + df / 2
    cenas.append(f"""
    <div id="c-final" class="clip" data-start="{tf}" data-duration="{df}" data-track-index="0">
      <div class="barra"></div>
      <img id="fl" class="final-logo" src="./assets/logo.png" alt="Áfricas Play" />
      <div class="final-txt">
        <div id="fa" class="f1">A matéria completa está no</div>
        <div id="fc" class="f3">APP</div>
        <div id="fb" class="f2">Áfricas Play</div>
      </div>
      <div class="lojas-final">
        <div id="loja-g" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
        <div id="loja-a" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
      </div>
    </div>""")
    tl += [f'tl.fromTo("#c-final", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, {tf});',
           f'tl.from("#fl", {{y: -40, opacity: 0, duration: 0.4}}, {tf + 0.1});',
           f'tl.from("#fa", {{y: 40, opacity: 0, duration: 0.45, ease: "power3.out"}}, {tf + 0.25});',
           f'tl.from("#fc", {{scale: 0.6, opacity: 0, duration: 0.45, ease: "back.out(1.7)", transformOrigin: "left center"}}, {tf + 0.45});',
           f'tl.from("#fb", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {tf + 0.7});',
           f'tl.fromTo("#loja-g", {{x: 900}}, {{x: 0, duration: 0.5, ease: "power3.out"}}, {tf + 0.8});',
           f'tl.fromTo("#loja-a", {{x: 900}}, {{x: 900, duration: 0.01}}, {tf});',
           f'tl.to("#loja-g", {{x: -900, duration: 0.5, ease: "power3.in"}}, {meio + 0.2});',
           f'tl.to("#loja-a", {{x: 0, duration: 0.5, ease: "power3.out"}}, {meio + 0.45});']

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{H.CSS}{CSS_SHORT}</style>
</head>
<body>
<div id="root" data-composition-id="short" data-start="0" data-duration="{total}" data-width="{L}" data-height="{A}">
  {''.join(cenas)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total - 0.01});
    window.__timelines.short = tl;
  }});
</script>
</body>
</html>
"""
    with open(os.path.join(PROJETO, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    return total


def fazer(post, foto, pasta, limite_voz=N.LIMITE_VOZ):
    """Monta o Short narrado. Devolve (caminho do vídeo, dados) ou (None, motivo). Sem voz, não sai."""
    abertura, frases, chaves = roteiro(post)
    falas = [abertura + "."] + frases + ["A matéria completa está no aplicativo Áfricas Play."]
    log("Short: roteiro\n  " + "\n  ".join(falas))
    t_voz = __import__("time").time()
    arquivos = N.gravar(falas, os.path.join(pasta, "voz"), limite=limite_voz)
    if not arquivos:
        return None, "a voz não ficou pronta"
    duracoes_fala = [N.duracao(a) for a in arquivos]
    duracoes = [round(max(3.6, INICIO_FALA + duracoes_fala[0] + FIM_FALA), 2)]
    duracoes += [round(INICIO_FALA + d + FIM_FALA, 2) for d in duracoes_fala[1:-1]]
    duracoes.append(round(max(4.0, INICIO_FALA + duracoes_fala[-1] + 1.2), 2))
    tempos, t = [], 0.0
    for d in duracoes:
        tempos.append(round(t, 2))
        t += d
    total = round(t, 2)
    karaoke = N.tempos_palavras(arquivos[:-1], [abertura] + frases)
    voz = N.trilha([(a, ti + INICIO_FALA) for a, ti in zip(arquivos, tempos)], total, os.path.join(pasta, "trilha.wav"))
    montar_html(post, foto, abertura, frases, chaves, tempos, duracoes, karaoke)
    saida = os.path.join(pasta, "short.mp4")
    mudo, bruto = saida + ".mudo.mp4", saida + ".bruto.mp4"
    subprocess.run(H.HF + ["render", "--output", mudo, "--fps", str(FPS), "--quality", "high"], cwd=PROJETO,
                   check=True, timeout=900)
    musica = random.choice(sorted(glob.glob(os.path.join(R.PASTA, "musicas", "afrobeat-*.mp3"))))
    filtro = (f"[1:a]atrim=0:{total},afade=t=in:d=0.5,afade=t=out:st={total - 1.8}:d=1.8,volume=0.55[m];"
              f"[2:a]apad,atrim=0:{total},asplit=2[v1][v2];"
              f"[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[md];"
              f"[md][v2]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", musica, "-i", voz, "-filter_complex", filtro,
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-t", str(total), bruto],
                   check=True)
    H.volume_14(bruto, saida)
    for f in (mudo, bruto):
        try:
            os.remove(f)
        except OSError:
            pass
    return saida, {"falas": falas, "palavras_chave": chaves, "duracao": total, "musica": os.path.basename(musica),
                   "minutos_de_voz": round((__import__("time").time() - t_voz) / 60, 1)}


DATAS = re.compile(r"\s*\(\d{1,2}/\d{1,2}(/\d{2,4})?\)|,?\s*\b(nesta|neste|na última|no último|nesta última|neste último)\s+"
                   r"(segunda|terça|quarta|quinta|sexta|sábado|domingo)(-feira)?\b|\b(hoje|ontem|amanhã)\b,?", re.I)


def sem_data(texto):
    """O vídeo fica no ar: tira datas e 'nesta sexta-feira' da descrição do YouTube (regra de 24/11/2026)."""
    t = re.sub(r"\s+([,.])", r"\1", re.sub(r"\s{2,}", " ", DATAS.sub("", texto or ""))).strip()
    t = re.sub(r"(^|[.!?]\s+)([a-záéíóúâêôãõç])", lambda m: m.group(1) + m.group(2).upper(), t)
    return re.sub(r"(\w),\s+aos\b", r"\1 aos", t)


def resumo(post):
    return sem_data(post.get("resumo") or registro(post).get("linha_fina") or "")


def titulo_youtube(post):
    t = post["titulo"].strip()
    return (t if len(t) <= 90 else t[:87].rsplit(" ", 1)[0] + "...") + " #Shorts"


def descricao_youtube(post):
    """Sem data (o vídeo fica no ar). Link da matéria logo no começo (pedido em 29/11/2026)."""
    import youtube as Y
    return (f"{resumo(post)}\n\n📰 Leia a matéria completa: {post['link']}\n\n"
            f"{Y.bloco_links()}\n\n#ÁfricasPlay #NotíciasPretas #Shorts")


def teste():
    """Monta um Short com a matéria mais forte das últimas 48 horas. NÃO PUBLICA."""
    os.makedirs(SAIDA_TESTE, exist_ok=True)
    posts = R.ler_json(R.ARQ_POSTS, [])
    post, foto = escolher(posts, R.agora_sp(), dias=2)
    if not post:
        sys.exit("Nenhuma matéria com foto legível.")
    log(f"Short de teste: {post['titulo']}")
    foto.save(os.path.join(SAIDA_TESTE, "foto-usada.jpg"), quality=90)
    caminho, dados = fazer(post, foto, SAIDA_TESTE, limite_voz=45 * 60)   # mesmo limite do robô
    if not caminho:
        sys.exit(f"Short não saiu: {dados}")
    rel = dict(dados, materia=post["titulo"], link=post["link"], foto_original=post.get("foto"),
               titulo_youtube=titulo_youtube(post), descricao_youtube=descricao_youtube(post))
    json.dump(rel, open(os.path.join(SAIDA_TESTE, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False, indent=1))


# ---------------- Robô próprio (short-materia.yml), opção A aprovada em 29/11/2026 ----------------
HORARIOS = [9 * 60, 15 * 60, 21 * 60]      # 9h, 15h e 21h (horário de São Paulo)
ANTECEDENCIA = 75                          # o robô é acionado 1 hora antes e pode começar até 75 min antes
LIMITE_VOZ_ROBO = 45 * 60                  # até 45 minutos para a voz; passou disso, o Short não sai
ARQ_ESTADO = os.path.join(R.PASTA_ESTADO, "shorts-materia.json")


def ligado():
    try:
        return bool(json.load(open(os.path.join(R.PASTA, "video-config.json"))).get("short_materia"))
    except Exception:
        return False


def links_ja_usados(estado, posts, hoje):
    """Matérias que já tiveram Short (sempre) e as que já saíram num Radar do dia."""
    usados = {x["link"] for x in estado.get("feitos", [])}
    for p in posts:
        if p.get("prioridade") == "reels" and p.get("publicado_em") and \
                R.dia_de_trabalho(V.data_sp(p["publicado_em"])) == hoje:
            usados |= {m["link"] for m in p.get("links", [])}
    return usados


def links_do_dia(hoje):
    """Para o Radar das 19h não repetir a matéria que já ganhou Short (decisão de 29/11/2026)."""
    estado = R.ler_json(ARQ_ESTADO, {})
    return {x["link"] for x in estado.get("feitos", []) if x.get("dia") == hoje}


def rodar():
    if not ligado():
        log("Short de matéria única: desligado (video-config.json).")
        return
    agora = R.agora_sp()
    hoje = R.dia_de_trabalho(agora)
    minuto = agora.hour * 60 + agora.minute
    alvo = next((h for h in HORARIOS if 0 <= h - minuto <= ANTECEDENCIA), None)
    estado = R.ler_json(ARQ_ESTADO, {})
    chave = f"{hoje} {alvo}"
    if alvo is None or chave in estado.get("horarios_feitos", []):
        log("Short de matéria única: não é hora (ou o deste horário já saiu).")
        return
    posts = R.ler_json(R.ARQ_POSTS, [])
    post, foto = escolher(posts, agora, links_ja_usados(estado, posts, hoje))
    if not post:
        log("Short de matéria única: nenhuma matéria nova com foto legível; fica para o próximo horário.")
        return
    log(f"Short de matéria única ({alvo // 60}h): {post['titulo']}")
    pasta = os.path.join(R.PASTA, "ensaio", "short-materia-robo")
    os.makedirs(pasta, exist_ok=True)
    caminho, dados = fazer(post, foto, pasta, limite_voz=LIMITE_VOZ_ROBO)
    if not caminho:
        log(f"Short de matéria única não saiu: {dados}.")   # sem voz, não sai (decisão de 29/11/2026)
        return
    falta = alvo * 60 - (R.agora_sp().hour * 3600 + R.agora_sp().minute * 60 + R.agora_sp().second)
    if 0 < falta <= ANTECEDENCIA * 60:
        log(f"Short pronto; esperando {falta // 60} min para publicar no horário.")
        __import__("time").sleep(falta)
    import youtube as Y
    video_id, privacidade = Y.enviar_video(caminho, titulo_youtube(post), descricao_youtube(post),
                                           tags=["Áfricas Play", "notícias pretas", post.get("categoria", "notícia")])
    log(f"SHORT PUBLICADO NO YOUTUBE ({privacidade}): https://youtube.com/shorts/{video_id}")
    try:   # todo Short de matéria entra na playlist Radar (falha aqui não atrapalha a publicação)
        if privacidade != "ja_enviado":
            Y.adicionar_na_playlist(video_id, "Radar")
            log("Short colocado na playlist Radar do YouTube.")
    except Exception as erro:
        log(f"Playlist Radar falhou: {erro}")
    estado.setdefault("feitos", []).append({"dia": hoje, "horario": alvo, "titulo": post["titulo"],
                                           "link": post["link"], "yt_video": video_id})
    estado["feitos"] = estado["feitos"][-300:]
    estado["horarios_feitos"] = (estado.get("horarios_feitos", []) + [chave])[-30:]
    R.salvar_json(ARQ_ESTADO, estado)
    if privacidade != "ja_enviado":   # o mesmo Short vai para a mesa do TikTok (16/12/2026)
        import tiktok
        tiktok.na_fila(caminho, tiktok.legenda(titulo_youtube(post), post.get("resumo", "")),
                       "Short de matéria", f"short-{video_id}")


def _fim():
    try:
        import fotos
        fotos.guardar()
    except Exception as erro:
        log(f"Fotos: {erro}")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "teste":
    teste()
    _fim()
elif __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "publicar":
    rodar()
    _fim()
