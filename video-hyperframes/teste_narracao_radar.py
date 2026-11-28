# Teste do Radar com narração e legenda (passo 2, pedido por Washington em 28/11/2026). NÃO PUBLICA NADA.
# - Locutor masculino aprovado (VoxCPM2, voz copiada de vozes-padrao/masculina.wav) lê só a manchete curta.
# - O vídeo mantém a duração atual (~33 s): se a fala passar do tempo da tela, a fala é acelerada, nunca o vídeo.
# - Legenda: a palavra falada fica amarela na própria manchete (tempos medidos pelo faster-whisper em português).
# - A música abaixa quando o locutor fala; volume final em -14 LUFS.
import glob
import inspect
import json
import os
import random
import subprocess
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import redes as R  # noqa: E402
import video as V  # noqa: E402
import hyperframes_radar as H  # noqa: E402

SAIDA = os.path.join(RAIZ, "ensaio", "radar-narracao")
VOZ_MODELO = os.path.join(RAIZ, "vozes-padrao", "masculina.wav")
TEXTO_MODELO = ("As escolas de samba do Grupo Especial do Rio de Janeiro apresentam minidesfiles na Cidade do Samba, "
                "na Zona Portuária. A entrada é solidária: basta levar um quilo de alimento não perecível. "
                "É a festa do samba, patrimônio da cultura negra brasileira, aberta para todo mundo.")
NUMEROS = {3: "Três", 4: "Quatro", 5: "Cinco", 6: "Seis"}
relogio = {}


def log(t):
    print(t, flush=True)


def duracao(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                                capture_output=True, text=True, check=True).stdout.strip())


def gravar_vozes(falas):
    """Grava cada fala com a voz padrão do locutor. Para se o motor não puder copiar a voz."""
    import soundfile as sf
    from voxcpm import VoxCPM
    t0 = time.time()
    modelo = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
    relogio["carregar_voz"] = round(time.time() - t0)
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
        sys.exit("PARADO: o motor não tem como copiar a voz do modelo.")
    if "reference_wav_path" in codigo:
        ref["reference_wav_path"] = VOZ_MODELO
    arquivos = []
    t0 = time.time()
    for i, texto in enumerate(falas):
        wav = modelo.generate(text=texto, cfg_value=2.0, inference_timesteps=10, **ref)
        bruto = os.path.join(SAIDA, f"fala{i}-bruta.wav")
        sf.write(bruto, wav, taxa)
        limpo = os.path.join(SAIDA, f"fala{i}.wav")
        # tira silêncio do começo e do fim
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse", limpo], check=True)
        arquivos.append(limpo)
        log(f"Voz {i + 1}/{len(falas)}: {duracao(limpo):.1f}s  \"{texto}\"")
    relogio["gravar_falas"] = round(time.time() - t0)
    return arquivos


def caber(arq, maximo):
    """Se a fala passar do tempo da tela, acelera a fala (até 25%). Devolve o arquivo e a duração final."""
    d = duracao(arq)
    if d <= maximo:
        return arq, d
    fator = min(1.25, d / maximo)
    saida = arq.replace(".wav", "-ajustada.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", arq, "-af", f"atempo={fator:.3f}", saida], check=True)
    log(f"Fala acelerada {fator:.2f}x para caber: {os.path.basename(arq)}")
    return saida, duracao(saida)


def tempos_palavras(arquivos_noticias, manchetes):
    """Tempo de cada palavra da manchete (faster-whisper, português forçado)."""
    from faster_whisper import WhisperModel
    t0 = time.time()
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    saida = []
    for arq, texto in zip(arquivos_noticias, manchetes):
        alvo = texto.split()
        segs, _ = modelo.transcribe(arq, language="pt", word_timestamps=True, beam_size=1,
                                    initial_prompt=texto)
        ouvidas = [(w.start, w.end) for s in segs for w in (s.words or [])]
        if len(ouvidas) == len(alvo):
            saida.append(ouvidas)
        else:   # contagem diferente: espalha as palavras pelo tempo da fala, proporcional ao tamanho
            ini = ouvidas[0][0] if ouvidas else 0.0
            fim = ouvidas[-1][1] if ouvidas else duracao(arq)
            total_letras = sum(len(p) for p in alvo) or 1
            t, lista = ini, []
            for p in alvo:
                d = (fim - ini) * len(p) / total_letras
                lista.append((t, t + d))
                t += d
            saida.append(lista)
            log(f"Legenda: tempos estimados (ouvi {len(ouvidas)} palavras, manchete tem {len(alvo)}): {texto}")
    relogio["legenda"] = round(time.time() - t0)
    return saida


def montar_trilha_voz(itens, total):
    """Junta as falas numa trilha só, cada uma no seu momento (itens: lista de (arquivo, início em s))."""
    entradas, filtros = [], []
    for n, (arq, ini) in enumerate(itens):
        entradas += ["-i", arq]
        ms = int(ini * 1000)
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
    filtros.append("".join(f"[v{n}]" for n in range(len(itens))) +
                   f"amix=inputs={len(itens)}:duration=longest:normalize=0,apad,atrim=0:{total}[saida]")
    trilha = os.path.join(SAIDA, "trilha-voz.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + entradas + ["-filter_complex", ";".join(filtros),
                    "-map", "[saida]", trilha], check=True)
    return trilha


def main():
    os.makedirs(SAIDA, exist_ok=True)
    inicio = time.time()
    posts = R.ler_json(R.ARQ_POSTS, [])
    escolhidas, fotos = [], []
    for p in V.escolher(posts, 1, 9, R.agora_sp()):
        if len(escolhidas) == 5:
            break
        foto = V.foto_do_post(p)
        if foto is not None:
            escolhidas.append(p)
            fotos.append(R.melhorar_foto(foto))
    if len(escolhidas) < 3:
        sys.exit("Poucas matérias com foto hoje.")
    curtas = V.manchetes_curtas([p["titulo"] for p in escolhidas])
    escolhidas = [dict(p, curta=c) for p, c in zip(escolhidas, curtas)]
    n = len(escolhidas)
    falas = ([f"{NUMEROS.get(n, str(n))} notícias pretas que você precisa saber."] +
             [c.rstrip(".") + "." for c in curtas] +
             ["Comente APP e receba os links no direct."])
    arquivos = gravar_vozes(falas)

    # tempos na tela (iguais ao Radar atual) e encaixe das falas
    itens = []
    a, d = caber(arquivos[0], H.T_GANCHO - 0.6)
    itens.append((a, 0.3))
    noticias = []
    for i in range(n):
        a, d = caber(arquivos[1 + i], H.T_MATERIA - H.VOZ_ATRASO - 0.3)
        itens.append((a, H.T_GANCHO + i * H.T_MATERIA + H.VOZ_ATRASO))
        noticias.append(a)
    a, d = caber(arquivos[-1], H.T_FINAL - 0.7)
    itens.append((a, H.T_GANCHO + n * H.T_MATERIA + 0.5))
    total = H.T_GANCHO + n * H.T_MATERIA + H.T_FINAL

    karaoke = tempos_palavras(noticias, [p["curta"] for p in escolhidas])
    trilha = montar_trilha_voz(itens, total)
    musica = random.choice(sorted(glob.glob(os.path.join(RAIZ, "musicas", "afrobeat-*.mp3"))))
    t0 = time.time()
    saida = os.path.join(SAIDA, "radar-narrado.mp4")
    H.gerar(escolhidas, fotos, musica, saida, karaoke=karaoke, voz=trilha)
    relogio["video"] = round(time.time() - t0)
    relogio["total"] = round(time.time() - inicio)
    rel = {"materias": [p["curta"] for p in escolhidas], "falas": falas, "tempo_em_segundos": relogio,
           "duracao_video": round(duracao(saida), 1)}
    json.dump(rel, open(os.path.join(SAIDA, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(json.dumps(rel, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
