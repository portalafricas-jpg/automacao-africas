# Narração do teste de 15 segundos (mesmo motor e mesma voz feminina do teste de vozes). Só gera áudio.
import sys, traceback
import soundfile as sf

TEXTO = ("Olha que coisa: um helicóptero da Polícia Militar sobrevoou Araraquara. "
         "A operação mirou os rolezinhos de motociclistas, com manobra perigosa e escapamento adulterado. "
         "Comente APP e o link chega no seu direct.")
DESCRICAO = "Mulher brasileira adulta, voz clara e confiante de apresentadora de telejornal, sotaque do Brasil"

from voxcpm import VoxCPM
modelo = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
taxa = getattr(getattr(modelo, "tts_model", None), "sample_rate", 48000)
wav = modelo.generate(text=f"({DESCRICAO}){TEXTO}", cfg_value=2.0, inference_timesteps=10)
sf.write("saida/narracao_15s.wav", wav, taxa)
print("gerado: narracao_15s")
