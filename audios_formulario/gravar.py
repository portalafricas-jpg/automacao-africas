"""Grava os áudios explicativos do formulário das assessorias com a voz do Radar (narracao.py) e converte para MP3.
Uso: python audios_formulario/gravar.py   (lê audios_formulario/textos.json e grava audios_formulario/N.mp3)"""
import json, os, subprocess, sys
PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(PASTA))
import narracao

textos = json.load(open(os.path.join(PASTA, "textos.json"), encoding="utf-8"))
chaves = sorted(textos, key=int)
arquivos = narracao.gravar([textos[k] for k in chaves], os.path.join(PASTA, "tmp"), limite=60 * 60)
if not arquivos:
    sys.exit("A voz não foi gravada.")
for k, wav in zip(chaves, arquivos):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5", "-ac", "1", "-b:a", "96k",
                    os.path.join(PASTA, f"{k}.mp3")], check=True)
    print("gravado", k)
