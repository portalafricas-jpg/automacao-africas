"""Traz um vídeo bruto de assessoria do R2 e deixa em video-ferramentas/entrada/ (720 px), para as ferramentas de vídeo."""
import os, subprocess, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as CF
chave, nome = sys.argv[1], sys.argv[2]
d = CF._dados()
dados = CF.api("GET", f"/accounts/{d['conta']}/r2/buckets/{CF.NOME_R2}/objects/{urllib.parse.quote(chave, safe='/')}", cru=True)
os.makedirs("video-ferramentas/entrada", exist_ok=True)
open("/tmp/bruto.mp4", "wb").write(dados)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/bruto.mp4", "-vf", "scale=720:-2", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-c:a", "aac", "-b:a", "160k", f"video-ferramentas/entrada/{nome}.mp4"], check=True)
print("pronto", nome)
