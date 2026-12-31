# Narração do Radar (aprovada por Washington em 29/11/2026): locutor masculino padrão lê a manchete curta,
# palavra falada em amarelo, música abaixando na fala, mesma duração do vídeo.
# A gravação da voz roda num processo separado com limite de tempo: se passar do limite, o Radar sai sem narração.
#
# Uso interno:  python narracao.py gravar falas.json pasta_saida   (grava fala0.wav, fala1.wav...)
import inspect
import json
import os
import subprocess
import sys
import time

PASTA = os.path.dirname(os.path.abspath(__file__))
VOZ_MODELO = os.path.join(PASTA, "vozes-padrao", "masculina.wav")
VOZ_FEMININA = os.path.join(PASTA, "vozes-padrao", "feminina.wav")
VOZES = {"masculina": VOZ_MODELO, "feminina": VOZ_FEMININA}
TEXTO_MODELO = ("As escolas de samba do Grupo Especial do Rio de Janeiro apresentam minidesfiles na Cidade do Samba, "
                "na Zona Portuária. A entrada é solidária: basta levar um quilo de alimento não perecível. "
                "É a festa do samba, patrimônio da cultura negra brasileira, aberta para todo mundo.")
LIMITE_VOZ = 25 * 60          # segundos; passou disso, o Radar sai sem narração
NUMEROS = {3: "Três", 4: "Quatro", 5: "Cinco", 6: "Seis"}


def log(t):
    print(t, flush=True)


def disponivel():
    """A narração só roda se o robô instalou o motor de voz nesta rodada."""
    try:
        import importlib.util
        return all(importlib.util.find_spec(m) for m in ("voxcpm", "faster_whisper", "soundfile"))
    except Exception:
        return False


def duracao(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                                capture_output=True, text=True, check=True).stdout.strip())


def _gravar(falas, pasta, falas_voz=None):
    """Roda dentro do processo separado: grava cada fala com a voz copiada do modelo."""
    import soundfile as sf
    from voxcpm import VoxCPM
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
        ref_base = {"prompt_text": TEXTO_MODELO}
        chave_voz = "prompt_wav_path"
    elif "reference_wav_path" in codigo:
        ref_base = {}
        chave_voz = "reference_wav_path"
    else:
        sys.exit("PARADO: o motor não tem como copiar a voz do modelo.")
    for i, texto in enumerate(falas):
        # cada fala pode trazer a voz: "masculina" (padrão) ou "feminina" (cultura e política)
        voz = falas_voz[i] if falas_voz else "masculina"
        ref = dict(ref_base, **{chave_voz: VOZES.get(voz, VOZ_MODELO)})
        wav = modelo.generate(text=texto, cfg_value=2.0, inference_timesteps=10, **ref)
        bruto = os.path.join(pasta, f"fala{i}-bruta.wav")
        sf.write(bruto, wav, taxa)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        os.path.join(pasta, f"fala{i}.wav")], check=True)
        log(f"Voz {i + 1}/{len(falas)}: \"{texto}\"")


def avisar(motivo):
    """E-mail para a conta do Gmail (Secret GMAIL_CONTA) quando o Radar sai sem narração."""
    import smtplib
    import ssl
    from email.message import EmailMessage
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    conta = os.environ.get("GMAIL_CONTA", "")
    if not senha or not conta:
        return
    try:
        msg = EmailMessage()
        msg["From"] = f"Robô de vídeo · Áfricas Play <{conta}>"
        msg["To"] = conta
        msg["Subject"] = "Radar saiu sem narração"
        msg.set_content(f"O Radar foi publicado no horário, com música e sem a narração.\nMotivo: {motivo}\n\n"
                        "Nada precisa ser feito agora; o próximo Radar tenta narrar de novo.\n\nRobô de vídeo do Áfricas Play")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60) as smtp:
            smtp.login(conta, senha)
            smtp.send_message(msg)
    except Exception as e:
        log(f"Narração: aviso por e-mail não foi enviado ({e})")


def gravar(falas, pasta, limite=LIMITE_VOZ, vozes=None):
    """Grava as falas num processo separado. Devolve a lista de arquivos ou None se falhar ou passar do limite."""
    os.makedirs(pasta, exist_ok=True)
    arq = os.path.join(pasta, "falas.json")
    json.dump({"falas": falas, "vozes": vozes} if vozes else falas, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
    t0 = time.time()
    try:
        subprocess.run([sys.executable, os.path.abspath(__file__), "gravar", arq, pasta], check=True, timeout=limite)
    except subprocess.TimeoutExpired:
        log(f"Narração: a voz passou de {limite // 60} minutos; o Radar sai sem narração.")
        avisar(f"a gravação da voz passou de {limite // 60} minutos no GitHub")
        return None
    except Exception as e:
        log(f"Narração: a gravação falhou ({e}); o Radar sai sem narração.")
        avisar(f"a gravação da voz falhou ({str(e)[:150]})")
        return None
    arquivos = [os.path.join(pasta, f"fala{i}.wav") for i in range(len(falas))]
    if not all(os.path.exists(a) for a in arquivos):
        return None
    log(f"Narração: voz gravada em {round(time.time() - t0)} s.")
    return arquivos


def caber(arq, maximo):
    """Se a fala passar do tempo da tela, acelera a fala (até 25%), nunca o vídeo."""
    d = duracao(arq)
    if d <= maximo:
        return arq
    fator = min(1.25, d / maximo)
    saida = arq.replace(".wav", "-ajustada.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", arq, "-af", f"atempo={fator:.3f}", saida], check=True)
    log(f"Narração: fala acelerada {fator:.2f}x para caber.")
    return saida


def tempos_palavras(arquivos, manchetes):
    """Tempo de cada palavra da manchete (faster-whisper, português)."""
    from faster_whisper import WhisperModel
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    saida = []
    for arq, texto in zip(arquivos, manchetes):
        alvo = texto.split()
        segs, _ = modelo.transcribe(arq, language="pt", word_timestamps=True, beam_size=1, initial_prompt=texto)
        ouvidas = [(w.start, w.end) for s in segs for w in (s.words or [])]
        if len(ouvidas) == len(alvo):
            saida.append(ouvidas)
            continue
        ini = ouvidas[0][0] if ouvidas else 0.0
        fim = ouvidas[-1][1] if ouvidas else duracao(arq)
        letras = sum(len(p) for p in alvo) or 1
        t, lista = ini, []
        for p in alvo:
            d = (fim - ini) * len(p) / letras
            lista.append((t, t + d))
            t += d
        saida.append(lista)
    return saida


def trilha(itens, total, saida):
    """Junta as falas numa trilha só, cada uma no seu momento (itens: lista de (arquivo, início em s))."""
    entradas, filtros = [], []
    for n, (arq, ini) in enumerate(itens):
        entradas += ["-i", arq]
        ms = int(ini * 1000)
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
    filtros.append("".join(f"[v{n}]" for n in range(len(itens))) +
                   f"amix=inputs={len(itens)}:duration=longest:normalize=0,apad,atrim=0:{total}[saida]")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + entradas + ["-filter_complex", ";".join(filtros),
                    "-map", "[saida]", saida], check=True)
    return saida


def preparar(escolhidas, pasta, t_gancho, t_materia, t_final, atraso):
    """Grava e encaixa a narração do Radar. Devolve (karaoke, trilha_instagram, trilha_youtube) ou None."""
    n = len(escolhidas)
    curtas = [p.get("curta") or p["titulo"] for p in escolhidas]
    falas = ([f"{NUMEROS.get(n, str(n))} notícias pretas que você precisa saber."] +
             [c.rstrip(".") + "." for c in curtas] + ["Comente APP e receba os links no direct."])
    arquivos = gravar(falas, pasta)
    if not arquivos:
        return None
    try:
        itens = [(caber(arquivos[0], t_gancho - 0.6), 0.3)]
        noticias = []
        for i in range(n):
            a = caber(arquivos[1 + i], t_materia - atraso - 0.3)
            itens.append((a, t_gancho + i * t_materia + atraso))
            noticias.append(a)
        final = (caber(arquivos[-1], t_final - 0.7), t_gancho + n * t_materia + 0.5)
        total = t_gancho + n * t_materia + t_final
        karaoke = tempos_palavras(noticias, curtas)
        tr_ig = trilha(itens + [final], total, os.path.join(pasta, "trilha-instagram.wav"))
        tr_yt = trilha(itens, total, os.path.join(pasta, "trilha-youtube.wav"))   # no YouTube não há direct
        return karaoke, tr_ig, tr_yt
    except Exception as e:
        log(f"Narração: erro ao encaixar ({e}); o Radar sai sem narração.")
        return None


if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "gravar":
    _dados = json.load(open(sys.argv[2], encoding="utf-8"))
    if isinstance(_dados, dict):
        _gravar(_dados["falas"], sys.argv[3], _dados.get("vozes"))
    else:
        _gravar(_dados, sys.argv[3])
