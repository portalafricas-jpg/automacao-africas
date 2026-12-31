# Narração livre (23/12/2026): gera a fala frase por frase, com a voz feminina aprovada (VoxCPM2, gratuito).
# Cada frase vem separada por "|" e sai com o tempo exato de início e fim, para os efeitos entrarem na fala.
import os, sys, json, subprocess
import numpy as np
import soundfile as sf

bruto = open("narracao-livre/texto.txt", encoding="utf-8").read().strip()
frases = [f.strip() for f in bruto.split("|") if f.strip()]
if not frases:
    sys.exit("PARADO: texto vazio.")
DESC_F = "Mulher brasileira adulta, voz clara e confiante de apresentadora de telejornal, sotaque do Brasil"
DESC_M = "Homem brasileiro adulto, voz grave e calorosa de locutor de rádio, sotaque do Brasil, ritmo firme"
descricao = DESC_M if os.environ.get("VOZ", "feminina") == "masculina" else DESC_F

from voxcpm import VoxCPM
modelo = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
taxa = getattr(getattr(modelo, "tts_model", None), "sample_rate", 48000)
os.makedirs("saida", exist_ok=True)
pausa = np.zeros(int(taxa * 0.35), dtype=np.float32)
trilho = [np.zeros(int(taxa * 0.8), dtype=np.float32)]
tempos, t = [], 0.8
for frase in frases:
    wav = np.asarray(modelo.generate(text=f"({descricao}){frase}", cfg_value=2.0, inference_timesteps=10)).reshape(-1).astype(np.float32)
    dur = len(wav) / taxa
    tempos.append({"texto": frase, "inicio": round(t, 3), "fim": round(t + dur, 3)})
    trilho += [wav, pausa]
    t += dur + 0.35
audio = np.concatenate(trilho)
sf.write("saida/narracao-feminina.wav", audio, taxa)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "saida/narracao-feminina.wav", "-b:a", "128k", "saida/narracao-feminina.mp3"], check=True)
json.dump(tempos, open("saida/tempos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("gerado:", len(frases), "frases")
