"""Vídeo automático com o material da assessoria (10/12/2026, Washington: "básico bem feito e tudo automático").

Quando a assessoria manda vídeo bruto (pela página ou por e-mail), o leitor de respostas guarda o arquivo no R2 e
registra em estado/videos-assessorias.json. Este robô (video-assessoria.yml) monta sozinho o vídeo em pé
(Reels/Shorts), no padrão do Áfricas:
  1. abertura de 3,5 s: foto da matéria com o título (logo à esquerda, como em todos os vídeos);
  2. o vídeo bruto da assessoria (até 45 s), com o som original, encaixado em pé (vídeo deitado vai sobre fundo
     desfocado do próprio vídeo), logo à esquerda;
  3. até 4 fotos da matéria, 2,5 s cada;
  4. tela final padrão do Radar (logo, "Comente APP" em amarelo, botões das lojas).
O vídeo fica no galho midia (videos-assessorias/<matéria>.mp4) e vai um alerta no celular com o link para ver.
Publicar continua com o "sim" do Washington (regra da prévia); a legenda leva "vídeo autorizado por <assessoria>".
"""
import glob, json, os, subprocess, sys, tempfile, urllib.parse
from datetime import datetime, timedelta, timezone

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PASTA)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import redes as R  # noqa: E402
import video as V  # noqa: E402

ARQ = os.path.join(PASTA, "estado", "videos-assessorias.json")
SAIDA = os.path.join(PASTA, "videos-assessorias")
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/midia/"   # vídeos ficam no galho midia
L, A, FPS = 1080, 1920, 30
MAX_BRUTO = 45


def ler(arq, p):
    try:
        return json.load(open(arq, encoding="utf-8"))
    except Exception:
        return p


def baixar_r2(chave, destino):
    import cloudflare_publicar as CF
    d = CF._dados()
    dados = CF.api("GET", f"/accounts/{d['conta']}/r2/buckets/{CF.NOME_R2}/objects/{urllib.parse.quote(chave, safe='/')}", cru=True)
    open(destino, "wb").write(dados)


def still(img, dur, saida):
    """Imagem parada vira trecho de vídeo com zoom leve e áudio mudo."""
    png = saida + ".png"
    img.save(png)
    q = int(dur * FPS)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", png, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-filter_complex", f"[0:v]scale={int(L*1.08)}:{int(A*1.08)},zoompan=z='min(zoom+0.0004,1.05)':d={q}:"
                    f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={L}x{A}:fps={FPS},setsar=1,format=yuv420p[v]",
                    "-map", "[v]", "-map", "1:a", "-t", f"{dur}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", saida], check=True)


def bruto_em_pe(entrada, logo_png, saida):
    """Vídeo da assessoria em pé, com o som original, até 45 s; deitado vai sobre o próprio vídeo desfocado."""
    tem_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", entrada],
                               capture_output=True, text=True).stdout.strip() != ""
    filtro = (f"[0:v]split[a][b];[a]scale={L}:{A}:force_original_aspect_ratio=increase,crop={L}:{A},boxblur=30:5,eq=brightness=-0.08[fundo];"
              f"[b]scale={L}:{A}:force_original_aspect_ratio=decrease[frente];[fundo][frente]overlay=(W-w)/2:(H-h)/2[base];"
              f"[1:v]scale=300:-1[logo];[base][logo]overlay=60:90,fps={FPS},setsar=1,format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", entrada, "-i", logo_png]
    if not tem_audio:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    cmd += ["-filter_complex", filtro, "-map", "[v]", "-map", "0:a:0" if tem_audio else "2:a", "-t", str(MAX_BRUTO),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-ar", "44100", "-ac", "2", saida]
    subprocess.run(cmd, check=True)


def montar(item):
    m = ler(item["materia"], {})
    pasta = tempfile.mkdtemp()
    fotos = [m.get("imagem")] + [f.get("url") for f in m.get("fotos_extras", [])]
    imgs = []
    for u in [u for u in fotos if u][:6]:
        try:
            imgs.append(V.abrir(u))
        except Exception:
            pass
    partes = []
    # 1) abertura
    abertura = V.fundo_foto(imgs[0]) if imgs else V.tela_final()
    try:
        abertura = V.tela_materia(imgs[0], m.get("titulo", ""), m.get("categoria", ""), 1, 1, "ÁFRICAS PLAY", "") if imgs else abertura
    except Exception:
        pass
    still(abertura, 3.5, os.path.join(pasta, "p0.mp4"))
    partes.append(os.path.join(pasta, "p0.mp4"))
    # 2) vídeos brutos
    from PIL import Image
    logo = os.path.join(pasta, "logo.png")
    lg = Image.new("RGBA", (600, 200), (0, 0, 0, 0))
    R.colar_logo(lg, 0, 0, 600)
    lg.save(logo)
    for i, chave in enumerate(item["brutos"][:2]):
        bruto = os.path.join(pasta, f"bruto{i}.mp4")
        baixar_r2(chave, bruto)
        saida = os.path.join(pasta, f"v{i}.mp4")
        bruto_em_pe(bruto, logo, saida)
        partes.append(saida)
    # 3) fotos
    for j, img in enumerate(imgs[1:5]):
        s = os.path.join(pasta, f"f{j}.mp4")
        still(V.fundo_foto(img, escurecer=1.0, inicio=0.75), 2.5, s)
        partes.append(s)
    # 4) final padrão
    fim = os.path.join(pasta, "fim.mp4")
    still(V.tela_final(), 3.5, fim)
    partes.append(fim)
    lista = os.path.join(pasta, "lista.txt")
    open(lista, "w").write("".join(f"file '{p}'\n" for p in partes))
    os.makedirs(SAIDA, exist_ok=True)
    nome = os.path.basename(item["materia"])[:-5] + ".mp4"
    destino = os.path.join(SAIDA, nome)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", destino + ".tmp.mp4"], check=True)
    try:
        import hyperframes_radar
        hyperframes_radar.volume_14(destino + ".tmp.mp4", destino)
        os.remove(destino + ".tmp.mp4")
    except Exception:
        os.replace(destino + ".tmp.mp4", destino)
    return destino, m


def main():
    fila = ler(ARQ, [])
    mudou = False
    for item in fila:
        if item.get("feito"):
            continue
        try:
            destino, m = montar(item)
        except Exception as e:
            item["erro"] = f"{type(e).__name__}: {str(e)[:200]}"
            print("Não montou:", item["materia"], item["erro"])
            mudou = True
            continue
        item["feito"] = datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="minutes")
        item["video"] = os.path.relpath(destino, PASTA)
        r = subprocess.run(["bash", os.path.join(PASTA, "guardar_midia.sh"), f"Vídeo da assessoria: {m.get('titulo', '')[:60]}", item["video"]])
        if r.returncode != 0:
            item.pop("feito", None)
            item["erro_guardar"] = "não guardou no galho midia; tenta de novo"
            mudou = True
            continue
        item["legenda_autorizacao"] = f"Vídeo autorizado por {item.get('assessoria') or 'assessoria'}."
        mudou = True
        print("Vídeo pronto:", destino)
        try:
            import alerta_celular as AL
            AL.alerta(f"video-{item['materia']}", f"Vídeo pronto: {m.get('titulo', '')[:55]}",
                      f"Vídeo montado com o material de {item.get('assessoria') or 'assessoria'}.\nVer: {RAW + item['video']}\n"
                      f"Para publicar (Reels, Facebook, Shorts), é só dar o sim.")
        except Exception as e:
            print("Alerta não saiu:", e)
    if mudou:
        json.dump(fila, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
