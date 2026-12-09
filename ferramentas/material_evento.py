# Baixa o material de um evento de uma pasta pública do Google Drive e gera prévias leves:
# miniaturas das fotos, 6 quadros de cada vídeo, duração, orientação e transcrição das falas.
# Uso: python ferramentas/material_evento.py <id_pasta_drive> <saida_previas>
# Os originais ficam em /tmp/material (não vão para o repositório).
import json, os, re, subprocess, sys, glob

PASTA, SAIDA = sys.argv[1], sys.argv[2]
ORIG = "/tmp/material"
MIDIA = SAIDA.rstrip("/") + "-midia"
os.makedirs(ORIG, exist_ok=True); os.makedirs(SAIDA, exist_ok=True)
subprocess.run(["gdown", "--folder", "-O", ORIG,
                f"https://drive.google.com/drive/folders/{PASTA}"], check=True)

from PIL import Image, ImageOps  # noqa: E402

info = {"fotos": [], "videos": []}
arquivos = sorted(glob.glob(os.path.join(ORIG, "**", "*"), recursive=True))
for f in arquivos:
    n = os.path.basename(f); base = re.sub(r"[^A-Za-z0-9._-]+", "_", os.path.splitext(n)[0]).strip("_")  # sem espaços (09/12/2026)
    if n.lower().endswith((".jpg", ".jpeg", ".png")):
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        w, h = im.size
        os.makedirs(MIDIA, exist_ok=True)
        g = im.copy(); g.thumbnail((1600, 1600)); g.save(os.path.join(MIDIA, f"{base}.jpg"), quality=85)
        im.thumbnail((640, 640)); im.save(os.path.join(SAIDA, f"f_{base}.jpg"), quality=70)
        info["fotos"].append({"arquivo": n, "largura": w, "altura": h})
    elif n.lower().endswith((".mp4", ".mov")):
        p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                                       "-show_format", f], capture_output=True, text=True).stdout)
        v = next(s for s in p["streams"] if s["codec_type"] == "video")
        rot = 0
        for sd in v.get("side_data_list", []):
            rot = abs(int(sd.get("rotation", 0)))
        rot = rot or abs(int(v.get("tags", {}).get("rotate", 0)))
        w, h = int(v["width"]), int(v["height"])
        if rot in (90, 270):
            w, h = h, w
        dur = float(p["format"]["duration"])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf",
                        f"fps=6/{max(dur,1):.2f},scale=-2:360,tile=6x1", "-frames:v", "1", "-q:v", "6",
                        os.path.join(SAIDA, f"v_{base}.jpg")], check=True)
        os.makedirs(MIDIA, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-c:a", "aac", "-b:a", "128k",
                        os.path.join(MIDIA, f"{base}.mp4")], check=True)
        info["videos"].append({"arquivo": n, "largura": w, "altura": h, "duracao": round(dur, 1)})

from faster_whisper import WhisperModel  # noqa: E402
modelo = WhisperModel("small", device="cpu", compute_type="int8")
for v in info["videos"]:
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ORIG, v["arquivo"]), "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segs, _ = modelo.transcribe(audio, language="pt", vad_filter=True)
    v["fala"] = [{"ini": round(s.start, 1), "fim": round(s.end, 1), "texto": s.text.strip()} for s in segs]
    print(v["arquivo"], v["duracao"], " ".join(x["texto"] for x in v["fala"])[:300], flush=True)

json.dump(info, open(os.path.join(SAIDA, "material.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
