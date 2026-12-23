# Narração livre (23/12/2026): gera a fala de um texto com a voz feminina aprovada (VoxCPM2, gratuito).
# Só gera o áudio; não publica nada.
import os, sys, subprocess, traceback
import soundfile as sf

texto = open("narracao-livre/texto.txt", encoding="utf-8").read().strip()
if not texto:
    sys.exit("PARADO: texto vazio.")
descricao = "Mulher brasileira adulta, voz clara e confiante de apresentadora de telejornal, sotaque do Brasil"

from voxcpm import VoxCPM
modelo = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
taxa = getattr(getattr(modelo, "tts_model", None), "sample_rate", 48000)
os.makedirs("saida", exist_ok=True)
wav = modelo.generate(text=f"({descricao}){texto}", cfg_value=2.0, inference_timesteps=10)
sf.write("saida/narracao-feminina.wav", wav, taxa)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "saida/narracao-feminina.wav", "-b:a", "128k", "saida/narracao-feminina.mp3"], check=True)
print("gerado: saida/narracao-feminina.mp3")
