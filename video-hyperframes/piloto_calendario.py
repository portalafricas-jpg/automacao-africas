# Piloto completo do Calendário Afro em Reels/Shorts (pedido por Washington em 29/11/2026). NÃO PUBLICA NADA.
# Episódio: João Cândido, o Almirante Negro. Junta tudo o que foi aprovado:
#   - narração com a voz do locutor de FM (vozes-padrao/calendario-fm.wav, motor gratuito VoxCPM2);
#   - só frases do roteiro aprovado (versão curta para Reels; nenhuma frase nova);
#   - zoom e transições do manual (seção 5.1), com o tempo de cada cena acompanhando a narração;
#   - legenda de até 3 palavras embaixo, com a palavra falada em amarelo (tempos medidos pelo faster-whisper);
#   - palavras-chave grandes passando devagar por trás da pessoa (recorte da pessoa com o MediaPipe);
#   - trilha bem baixinha e volume final em -14 LUFS.
# Ajustes de 29/11/2026 (pedidos por Washington na prévia do piloto):
#   - abertura com o retrato de 1910 ao fundo (escurecido, desfocado, zoom lento) e legenda só depois do "250 chibatadas";
#   - foto da Ilha das Cobras trocada (o cartão-postal tinha uma dobra no meio);
#   - palavra-chave só por trás da pessoa e só quando o recorte passa na conferência; sem versão amarela transparente;
#   - trilha mais calma (provisória: afrobeat-4, o mais suave, com volume menor e agudos cortados).
# As vozes ficam guardadas no galho midia (ensaio/piloto/voz): numa nova rodada, se já existirem, não são regravadas.

import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402

import redes as R  # noqa: E402
import tratamento_foto as T  # noqa: E402
import teste_efeitos_calendario as E  # noqa: E402  (transições e câmera aprovadas no teste de efeitos)

L, A, FPS = 1080, 1920, 30
EP = os.path.join(RAIZ, "calendario", "2026-12", "06-joao-candido")
FOTOS = os.path.join(EP, "imagens")
SAIDA = os.path.join(RAIZ, "ensaio", "piloto")
VOZES = os.path.join(SAIDA, "voz")
PROJETO = os.path.join(RAIZ, "ensaio", "piloto-projeto")
MUSICA = os.path.join(RAIZ, "musicas", "afrobeat-4.mp3")   # provisória até chegar uma trilha calma
VOZ_MODELO = os.path.join(RAIZ, "vozes-padrao", "calendario-fm.wav")
TEXTO_MODELO = ("Duzentas e cinquenta chibatadas. Esse foi o castigo que acendeu uma das maiores revoltas da "
                "história do Brasil. À frente dela estava um marinheiro negro: João Cândido. Fora da Marinha, "
                "sobreviveu vendendo peixe no Rio de Janeiro, sem o reconhecimento que merecia.")
FOTO_A, SOBRA = 1250, 1.5
GAP_FRASE, GAP_CENA, ENTRADA = 0.28, 0.25, 0.35
TAXA = 48000
JANELAS = []             # (início, fim, frase) de cada frase narrada
SELFIE = "/tmp/selfie.tflite"
RECORTES = {}            # nota da conferência de cada recorte
SELFIE_URL = ("https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/"
              "float16/latest/selfie_segmenter.tflite")

# Cenas na ordem do vídeo. Fotos e legendas (rótulos) vêm da decupagem conferida do episódio.
# "pessoa": a foto mostra João Cândido (o nome tem de estar no arquivo, conferência foto × nome).
# "recorte": recortar a pessoa para a palavra-chave passar por trás dela.
CENAS = [
    {"id": "c01", "tipo": "gancho", "fundo": "20_Jo_o_C_ndido_1910.jpg", "pessoa": True, "origem": "50% 30%",
     "sem_legenda": ["b1_0"], "falas": ["b1_0", "b1_1"]},
    {"id": "c02", "foto": "20_Jo_o_C_ndido_1910.jpg", "pessoa": True, "recorte": True, "mov": "aproxima",
     "origem": "50% 30%", "rotulo": "João Cândido · 1910", "selo": "CALENDÁRIO AFRO", "kw": "MARINHEIRO",
     "falas": ["b1_2"]},
    {"id": "c03", "foto": "22_E_Minas_Geraes_1910.jpg", "mov": "passeia", "origem": "50% 50%",
     "rotulo": "Encouraçado Minas Geraes · 1910", "kw": "CHIBATA", "falas": ["b3_0"]},
    {"id": "c04", "foto": "07_Jornal_Correio_da_Manh_em_24_de_novembro_de_1910.jpg", "mov": "passeia",
     "origem": "50% 25%", "rotulo": "Correio da Manhã · 24 de novembro de 1910", "kw": "REVOLTA",
     "falas": ["b3_1"]},
    {"id": "c05", "foto": "23_Brazilian_battleship_Minas_Geraes_firing_a_broadside.jpg", "mov": "aproxima",
     "origem": "40% 45%", "rotulo": "Canhões do Minas Geraes em teste · 1909", "kw": "CAPITAL",
     "falas": ["b3_2"]},
    {"id": "c06", "foto": "01_Joao_Candido.jpg", "pessoa": True, "recorte": True, "mov": "aproxima",
     "origem": "40% 25%", "rotulo": "João Cândido (ao centro) no Minas Geraes · 1910", "kw": "LÍDER",
     "falas": ["b3_3"]},
    {"id": "c07", "foto": "05_Jo_o_C_ndido_lendo_o_manifesto_da_Revolta_da_Chibata.jpg", "pessoa": True,
     "recorte": True, "mov": "aproxima", "origem": "68% 35%",
     "rotulo": "João Cândido (à direita) lê o manifesto · 1910", "kw": "DIGNIDADE", "falas": ["b4_0", "b4_1"]},
    {"id": "c08", "foto": "06_Jo_o_C_ndido_entrega_o_comando_do_Minas_Geraes_ao_capit_o_Pe.jpg", "pessoa": True,
     "recorte": True, "mov": "aproxima", "origem": "72% 40%",
     "rotulo": "João Cândido (batendo continência) entrega o comando · 1910", "kw": "CINCO DIAS",
     "falas": ["b4_3"]},
    {"id": "c09", "foto": "17_Revolta_Naval_-_entrada_para_o_Batalh_o_Naval_danificada_dur.jpg", "mov": "aproxima",
     "origem": "50% 52%", "rotulo": "Batalhão Naval, Ilha das Cobras · dezembro de 1910", "kw": "PRISÃO", "margem": 0.05,
     "falas": ["b5_0", "b5_1", "b5_2"]},
    {"id": "c10", "foto": "11_Jo_o_C_ndido_1963.jpg", "pessoa": True, "recorte": True, "mov": "lento",
     "origem": "45% 25%", "rotulo": "João Cândido · 1963 · Arquivo Nacional", "kw": "MEMÓRIA",
     "falas": ["b6_1"]},
    {"id": "c11", "foto": "20_Jo_o_C_ndido_1910.jpg", "pessoa": True, "recorte": True, "mov": "aproxima",
     "origem": "50% 30%", "rotulo": "João Cândido, o Almirante Negro", "selo": "O ALMIRANTE NEGRO",
     "kw": "SÍMBOLO", "falas": ["b7_1"]},
    {"id": "c12", "tipo": "final", "falas": ["b8_0"]},
]
# Transição de entrada de cada cena a partir da segunda (manual 5.1: corte com desfoque só nas viradas,
# zoom inverso uma vez só, no desfecho)
ENTRADAS = ["zoom", "curva-esq", "curva-esq", "foco", "curva-esq", "curva-esq", "curva-esq", "foco",
            "zoom-inverso", "curva-cima", "curva-cima"]


def log(t):
    print(t, flush=True)


def rodar(cmd, **kw):
    log("$ " + " ".join(cmd))
    return subprocess.run(cmd, check=True, **kw)


def e(t):
    return html.escape(t, quote=True)


def falas_roteiro():
    with open(os.path.join(EP, "roteiro.json"), encoding="utf-8") as f:
        r = json.load(f)
    return {f"{b['id']}_{i}": fr["fala"] for b in r["blocos"] for i, fr in enumerate(b["frases"])}


# ---------------- Conferência foto × nome ----------------
def conferir_fotos():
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


# ---------------- Voz ----------------
def gravar_vozes(ids):
    os.makedirs(VOZES, exist_ok=True)
    faltam = [i for i in ids if not os.path.exists(os.path.join(VOZES, f"{i}.wav"))]
    if not faltam:
        log("Vozes já gravadas: usando as do galho midia")
        return
    import inspect
    import soundfile as sf
    from voxcpm import VoxCPM
    textos = falas_roteiro()
    modelo = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
    taxa = getattr(getattr(modelo, "tts_model", None), "sample_rate", 48000)
    codigo = ""
    for alvo in (modelo.generate, getattr(modelo, "_generate", None),
                 getattr(getattr(modelo, "tts_model", None), "generate", None)):
        if alvo:
            try:
                codigo += inspect.getsource(alvo)
            except Exception:
                pass
    if "prompt_wav_path" in codigo and "prompt_text" in codigo:
        ref = {"prompt_wav_path": VOZ_MODELO, "prompt_text": TEXTO_MODELO}
    elif "reference_wav_path" in codigo:
        ref = {"reference_wav_path": VOZ_MODELO}
    else:
        raise SystemExit("PARADO: o motor não tem como copiar a voz do locutor de FM.")
    if "reference_wav_path" in codigo:
        ref["reference_wav_path"] = VOZ_MODELO
    for n, i in enumerate(faltam, 1):
        t0 = time.time()
        wav = modelo.generate(text=textos[i], cfg_value=2.0, inference_timesteps=10, **ref)
        bruto = os.path.join(VOZES, f"{i}-bruto.wav")
        sf.write(bruto, wav, taxa)
        rodar(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af",
               "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
               "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
               "-ar", str(TAXA), "-ac", "1", os.path.join(VOZES, f"{i}.wav")])
        os.remove(bruto)
        log(f"Voz {n}/{len(faltam)} ({time.time() - t0:.0f}s): {textos[i]}")


def ler_wav(caminho):
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", caminho, "-f", "f32le", "-ac", "1", "-ar", str(TAXA), "-"],
                           capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32)


# ---------------- Linha do tempo (a narração manda) ----------------
def linha_do_tempo():
    t, faixas = 0.0, []
    for c in CENAS:
        c["ini"] = round(t, 3)
        t += ENTRADA if c is CENAS[0] else GAP_CENA
        for k, fid in enumerate(c["falas"]):
            if k:
                t += GAP_FRASE
            audio = ler_wav(os.path.join(VOZES, f"{fid}.wav"))
            faixas.append((t, audio))
            JANELAS.append((t, t + len(audio) / TAXA, fid))
            t += len(audio) / TAXA
        t += GAP_CENA + (1.4 if c.get("tipo") == "final" else 0)
        c["dur"] = round(t - c["ini"], 3)
    total = round(t, 2)
    narr = np.zeros(int(total * TAXA) + TAXA, np.float32)
    for ini, audio in faixas:
        p = int(ini * TAXA)
        narr[p:p + len(audio)] += audio
    caminho = os.path.join(SAIDA, "narracao.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(TAXA), "-ac", "1", "-i", "-",
                    "-t", str(total), caminho], input=narr.tobytes(), check=True)
    log(f"Narração montada: {total}s")
    return total, caminho


# ---------------- Legenda (3 palavras, a falada em amarelo) ----------------
def legendas_roteiro():
    with open(os.path.join(EP, "roteiro.json"), encoding="utf-8") as f:
        r = json.load(f)
    return {f"{b['id']}_{i}": fr["legenda"] for b in r["blocos"] for i, fr in enumerate(b["frases"])}


def legendas(narracao):
    """A legenda usa o TEXTO do roteiro aprovado (nunca o que a transcrição entendeu);
    a transcrição só dá o tempo de cada palavra, frase por frase, pela posição dentro da frase."""
    import legendas as LG
    ouvidas = LG.transcrever(narracao, modelo="medium")
    textos = legendas_roteiro()
    pular = {f for c in CENAS for f in c.get("sem_legenda", [])}   # já está escrito grande na tela
    palavras = []
    for ini, fim, fid in JANELAS:
        if fid in pular:
            continue
        alvo = textos[fid].split()
        dentro = [p for p in ouvidas if ini - 0.15 <= (p["inicio"] + p["fim"]) / 2 <= fim + 0.15]
        if not dentro:   # sem transcrição na frase: tempo dividido pelo tamanho de cada palavra
            dentro = [{"inicio": ini, "fim": fim, "palavra": textos[fid]}]
        # posição (0 a 1) de cada palavra ouvida, pelo número de letras
        tam = [max(1, len(p["palavra"])) for p in dentro]
        soma, acum, pos_ouv = sum(tam), 0, []
        for k, p in enumerate(dentro):
            pos_ouv.append((acum, acum + tam[k], p))
            acum += tam[k]
        tam_a = [max(1, len(w)) for w in alvo]
        soma_a, acum_a = sum(tam_a), 0
        for k, w in enumerate(alvo):
            a0, a1 = acum_a / soma_a, (acum_a + tam_a[k]) / soma_a
            acum_a += tam_a[k]

            def tempo(frac):
                x = frac * soma
                for o0, o1, p in pos_ouv:
                    if x <= o1:
                        return p["inicio"] + (p["fim"] - p["inicio"]) * ((x - o0) / max(1, o1 - o0))
                return dentro[-1]["fim"]
            palavras.append({"inicio": round(tempo(a0), 3), "fim": round(tempo(a1), 3), "palavra": w})
    blocos, atual = [], []
    for p in palavras:
        atual.append(p)
        if len(atual) == 3 or re.search(r"[.,:;!?]$", p["palavra"]):
            blocos.append(atual)
            atual = []
    if atual:
        blocos.append(atual)
    json.dump({"ouvidas": ouvidas, "legenda": palavras}, open(os.path.join(SAIDA, "palavras.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
    return blocos


# ---------------- Fotos ----------------
def baixar_selfie():
    if not os.path.exists(SELFIE):
        urllib.request.urlretrieve(SELFIE_URL, SELFIE)


def recorte_pessoa(caminho_foto, destino):
    """PNG só com a(s) pessoa(s), para a palavra-chave passar por trás. Se falhar, a cena segue sem recorte."""
    try:
        import mediapipe as mp
        baixar_selfie()
        opts = mp.tasks.vision.ImageSegmenterOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=SELFIE),
            running_mode=mp.tasks.vision.RunningMode.IMAGE, output_confidence_masks=True)
        seg = mp.tasks.vision.ImageSegmenter.create_from_options(opts)
        img = Image.open(caminho_foto).convert("RGB")
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.asarray(img)))
        bruta = np.squeeze(np.asarray(r.confidence_masks[0].numpy_view(), dtype=np.float32))
        # Conferência do recorte: só passa se achou a pessoa com contorno firme. Recorte fraco deixa partes do
        # corpo de fora e a palavra-chave apareceria por cima da pessoa (pedido de Washington em 29/11/2026).
        firme = float((bruta > 0.8).mean())
        duvida = float(((bruta > 0.2) & (bruta <= 0.8)).mean())
        nota = {"pessoa": round(firme, 3), "duvida": round(duvida, 3),
                "razao": round(duvida / firme, 3) if firme else None}
        RECORTES[os.path.basename(destino)] = nota
        if not (0.05 <= firme <= 0.65) or duvida > 0.25 * firme:
            log(f"Recorte reprovado {nota}: cena sem palavra-chave")
            return False
        m = (np.clip((bruta - 0.35) / 0.4, 0, 1) * 255).astype(np.uint8)
        mascara = Image.fromarray(m).resize(img.size).filter(ImageFilter.GaussianBlur(2))
        # prévia do recorte para conferência (pessoa clara, fundo escuro)
        prev = Image.composite(img, img.point(lambda v: v // 4), mascara)
        prev.thumbnail((540, 625))
        prev.save(os.path.join(SAIDA, "recorte-" + os.path.basename(destino).replace("-pessoa.png", ".jpg")))
        rgba = img.copy()
        rgba.putalpha(mascara)
        rgba.save(destino)
        return True
    except Exception as ex:
        log(f"Recorte da pessoa falhou ({ex}); a palavra-chave entra sem passar por trás")
        return False


def preparar_fundo(c, pasta):
    """Foto de fundo da abertura: tela cheia, escurecida e desfocada (a foto é pequena; o desfoque esconde o granulado)."""
    img = T.tratar(Image.open(os.path.join(FOTOS, c["fundo"])).convert("RGB"), historica=True)
    final = E.recorte_foco(img, int(L * 1.15), int(A * 1.15), c["origem"])
    final = final.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.38))
    final.save(os.path.join(pasta, f"{c['id']}-fundo.jpg"), quality=90)


def preparar(c, pasta):
    img = Image.open(os.path.join(FOTOS, c["foto"])).convert("RGB")
    if c.get("margem"):   # cartão de acervo com borda branca: corta a borda antes de tratar
        mx, my = int(img.width * c["margem"]), int(img.height * c["margem"])
        img = img.crop((mx, my, img.width - mx, img.height - my))
    img = T.tratar(img, historica=True)
    if c["mov"] == "passeia":
        final = E.recorte_foco(img, int(1700 * SOBRA), int(FOTO_A * SOBRA), c["origem"])
    else:
        final = E.recorte_foco(img, int(L * SOBRA), int(FOTO_A * SOBRA), c["origem"])
    final = final.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3))
    foto = os.path.join(pasta, f"{c['id']}.jpg")
    final.save(foto, quality=92)
    shutil.copy(foto, os.path.join(SAIDA, f"foto-{c['id']}.jpg"))
    c["tem_recorte"] = bool(c.get("recorte")) and recorte_pessoa(foto, os.path.join(pasta, f"{c['id']}-pessoa.png"))


# ---------------- HTML ----------------
CSS_EXTRA = """
.kw { position: absolute; left: 0; top: 150px; white-space: nowrap; font-weight: 800; font-size: 250px;
      letter-spacing: 4px; color: rgba(255,255,255,.88); line-height: 1; }
.fundo { position: absolute; inset: 0; overflow: hidden; }
.fundo img { position: absolute; left: -81px; top: -144px; width: 1242px; height: 2208px; display: block; }
.cam .pessoa { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
.leg { position: absolute; left: 60px; right: 60px; top: 1400px; text-align: center; font-weight: 800;
       font-size: 92px; line-height: 1.08; color: #fff; text-shadow: 0 4px 18px rgba(0,0,0,.85); }
.leg span { display: inline-block; margin: 0 12px; }
.selo-cena { position: absolute; left: 90px; top: 1210px; }
"""


def montar_html(total, blocos):
    if os.path.isdir(PROJETO):
        shutil.rmtree(PROJETO)
    pasta = os.path.join(PROJETO, "assets")
    os.makedirs(pasta)
    for tipo in ("extra", "forte", "media"):
        shutil.copy(R.caminho_fonte(tipo), os.path.join(pasta, f"poppins-{tipo}.ttf"))
    shutil.copy(R.ARQ_LOGO, os.path.join(pasta, "logo.png"))
    for c in CENAS:
        if "foto" in c:
            preparar(c, pasta)
        elif "fundo" in c:
            preparar_fundo(c, pasta)

    cenas, tl = [], []
    for n, c in enumerate(CENAS):
        cid, ini, dur = c["id"], c["ini"], c["dur"]
        fim = round(ini + dur, 3)
        if c.get("tipo") == "gancho":
            cenas.append(f"""
    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div id="{cid}-seam" class="seam">
        <div class="fundo"><img id="{cid}-fundo" src="./assets/{cid}-fundo.jpg" alt="João Cândido · 1910" /></div>
        <div class="barra"></div>
        <div class="gancho" style="top: 520px;">
          <div id="g1" class="n250">250</div>
          <div id="g2" class="chib">CHIBATADAS</div>
        </div>
      </div>
    </div>""")
            tl += [f'tl.fromTo("#{cid}-fundo", {{scale: 1.0}}, {{scale: 1.12, duration: {dur:.2f}, ease: "none"}}, 0);',
                   f'tl.from("#{cid}-fundo", {{opacity: 0, duration: 0.8, ease: "none"}}, 0);',
                   'tl.from("#g1", {y: 80, opacity: 0, duration: 0.6, ease: "expo.out"}, 0.1);',
                   'tl.from("#g2", {y: 60, opacity: 0, duration: 0.5, ease: "power3.out"}, 0.4);',
                   f'tl.fromTo("#g1", {{scale: 1}}, {{scale: 1.08, duration: {dur - 0.5:.2f}, ease: "none"}}, 0.5);']
        elif c.get("tipo") == "final":
            cenas.append(f"""
    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div id="{cid}-seam" class="seam"><div class="barra"></div>
        <div class="caixa-app" style="top: 330px;">
          <div id="a1" class="a1">BAIXE</div>
          <div id="a2" class="a2">O APP</div>
          <div class="lojas">
            <div id="lg" class="loja"><span class="s1">DISPONÍVEL NO</span><span class="s2">Google Play</span></div>
            <div id="la" class="loja"><span class="s1">BAIXAR NA</span><span class="s2">App Store</span></div>
          </div>
        </div>
        <div id="site" class="site" style="top: 1060px;">app.<b>africas</b>.com.br</div>
        <img class="logo" src="./assets/logo.png" alt="Áfricas Play" style="top: 1700px;" />
      </div>
    </div>""")
            tl += [f'tl.from("#a1", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.3:.2f});',
                   f'tl.from("#a2", {{x: -80, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.45:.2f});',
                   f'tl.from("#lg", {{y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.7:.2f});',
                   f'tl.from("#la", {{y: 40, opacity: 0, duration: 0.4, ease: "power3.out"}}, {ini + 0.85:.2f});',
                   f'tl.from("#site", {{y: 40, opacity: 0, duration: 0.45, ease: "power2.out"}}, {ini + 1.0:.2f});']
        else:
            larga = " larga" if c["mov"] == "passeia" else ""
            # palavra-chave só por trás da pessoa, e só se o recorte passou na conferência
            kw = (f'<div id="{cid}-kw" class="kw">{e(c["kw"])}</div>' if c.get("tem_recorte") else "")
            pessoa = (f'<img class="pessoa" src="./assets/{cid}-pessoa.png" alt="" />' if c.get("tem_recorte") else "")
            selo = (f'<div id="{cid}-selo" class="selo selo-cena">{e(c["selo"])}</div>' if c.get("selo") else "")
            cenas.append(f"""
    <div id="{cid}" class="clip" data-start="{ini}" data-duration="{dur}" data-track-index="0">
      <div id="{cid}-seam" class="seam">
        <div class="janela"><div id="{cid}-cam" class="cam{larga}" style="transform-origin: {c['origem']};">
          <img src="./assets/{cid}.jpg" alt="{e(c['rotulo'])}" />
          {kw}
          {pessoa}
        </div></div>
        <div class="preto-leve"></div>
        <div class="barra"></div>
        <div id="{cid}-rot" class="rotulo">{e(c['rotulo'])}</div>
        {selo}
      </div>
    </div>""")
            tl += E.camera_tl(c, ini, dur)
            # palavra-chave atravessando devagar, da direita para a esquerda, durante a cena toda
            if c.get("tem_recorte"):
                tl += [f'tl.fromTo("#{cid}-kw", {{x: 900, opacity: 0}}, {{x: -1300, opacity: 1, duration: {dur:.2f}, ease: "none"}}, {ini:.2f});',
                       f'tl.to("#{cid}-kw", {{opacity: 0, duration: 0.3, ease: "none"}}, {fim - 0.3:.2f});']
            tl.append(f'tl.from("#{cid}-rot", {{opacity: 0, duration: 0.6, ease: "none"}}, {ini + 0.5:.2f});')
            if c.get("selo"):
                tl.append(f'tl.from("#{cid}-selo", {{y: 30, opacity: 0, duration: 0.45, ease: "power3.out"}}, {ini + 0.3:.2f});')
        if n:
            tl += E.entrada_tl(ENTRADAS[n - 1], cid, ini)
        if n + 1 < len(CENAS):
            tl += E.saida_tl(ENTRADAS[n], cid, fim)

    # Legenda: até 3 palavras por vez, a palavra falada fica amarela
    for k, b in enumerate(blocos):
        ini = max(0.0, b[0]["inicio"] - 0.05)
        prox = blocos[k + 1][0]["inicio"] - 0.05 if k + 1 < len(blocos) else total
        fim = min(prox, b[-1]["fim"] + 0.6)
        dur = round(max(0.3, fim - ini), 3)
        spans = "".join(f'<span id="w{k}_{j}">{e(p["palavra"])}</span>' for j, p in enumerate(b))
        cenas.append(f'\n    <div id="l{k}" class="clip" data-start="{ini:.3f}" data-duration="{dur}" '
                     f'data-track-index="1" style="background: transparent;"><div class="leg">{spans}</div></div>')
        for j, p in enumerate(b):
            tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffcc00"}}, {p["inicio"]:.3f});')
            if j + 1 < len(b):
                tl.append(f'tl.set("#w{k}_{j}", {{color: "#ffffff"}}, {b[j + 1]["inicio"]:.3f});')

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{E.CSS}{CSS_EXTRA}</style>
</head>
<body>
<div id="root" data-composition-id="piloto" data-start="0" data-duration="{total}" data-width="{L}" data-height="{A}">
  {''.join(cenas)}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  document.fonts.ready.then(function () {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in tl)}
    tl.to({{}}, {{duration: 0.01}}, {total - 0.01});
    window.__timelines.piloto = tl;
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
    gravar_vozes(ids)
    total, narracao = linha_do_tempo()
    blocos = legendas(narracao)
    montar_html(total, blocos)
    hf = ["npx", "-y", "hyperframes@latest"]
    subprocess.run(hf + ["lint"], cwd=PROJETO)
    mudo = os.path.join(SAIDA, "mudo.mp4")
    rodar(hf + ["render", "--output", mudo, "--fps", str(FPS), "--quality", "high"], cwd=PROJETO)
    # trilha bem baixinha, que abaixa ainda mais quando o locutor fala
    bruto = os.path.join(SAIDA, "bruto.mp4")
    rodar(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", narracao, "-i", MUSICA, "-filter_complex",
           f"[2:a]atrim=0:{total},lowpass=f=3200,volume=0.14,afade=t=in:d=1.5,afade=t=out:st={total - 2.5}:d=2.5[m];"
           "[1:a]asplit=2[v][vk];"
           "[m][vk]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[md];"
           "[v][md]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-t", str(total), bruto])
    final = os.path.join(SAIDA, "piloto-joao-candido-reels.mp4")
    E.normalizar_volume(bruto, final)
    for a in (mudo, bruto):
        os.remove(a)
    dv, da = E.duracao(final, "v:0"), E.duracao(final, "a:0")
    rel = {"episodio": "João Cândido (piloto Reels)", "duracao_imagem": round(dv, 2), "duracao_som": round(da, 2),
           "falas": ids, "foto_x_nome": "ok",
           "recorte_pessoa": {c["id"]: c.get("tem_recorte", False) for c in CENAS if "foto" in c},
           "conferencia_recorte": RECORTES}
    json.dump(rel, open(os.path.join(SAIDA, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False))
    if abs(dv - da) > 0.3:
        raise SystemExit("Imagem e som com durações diferentes")


if __name__ == "__main__":
    main()
