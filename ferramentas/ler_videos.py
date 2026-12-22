"""Leitor de vídeos de referência (pedido do Washington em 22/12/2026). Grátis e sem a API do Claude.

Assiste aos Reels públicos de um perfil para estudar o FORMATO: quadros, cortes, volume e fala transcrita.
Usa só a consulta oficial da Meta (business_discovery). Quando a Meta não entrega o vídeo (música protegida
ou download desligado pelo dono), fica só a capa. O vídeo é apagado no fim: nunca é republicado nem reaproveitado.

Uso: python3 ferramentas/ler_videos.py perfil1,perfil2 [quantos_por_perfil] [link_do_post]
"""
import glob, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request

SAIDA = "leitura-videos"


def consultar(perfil, com_views=True):
    v = ",view_count" if com_views else ""
    campos = (f"business_discovery.username({perfil}){{followers_count,media.limit(50){{caption,media_type,media_product_type,"
              f"media_url,thumbnail_url,permalink,timestamp,like_count,comments_count{v}}}}}")
    url = (f"https://graph.facebook.com/v21.0/{os.environ['IG_USER_ID']}?fields={urllib.parse.quote(campos)}"
           f"&access_token={urllib.parse.quote(os.environ.get('META_USER_TOKEN') or os.environ['META_PAGE_TOKEN'])}")
    try:
        return json.loads(urllib.request.urlopen(url, timeout=60).read())["business_discovery"]
    except urllib.error.HTTPError as e:
        msg = json.loads(e.read() or b"{}").get("error", {}).get("message", "erro")
        if com_views and "view_count" in msg:
            return consultar(perfil, False)
        print(f"{perfil}: não consegui ler ({msg[:160]})")
        return None


def rodar(*args):
    return subprocess.run(args, capture_output=True, text=True, errors="ignore")


def ler(url, base, ouvinte):
    with tempfile.TemporaryDirectory() as d:
        v = os.path.join(d, "v.mp4")
        urllib.request.urlretrieve(url, v)
        i = json.loads(rodar("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", v).stdout)
        dur = float(i["format"]["duration"])
        video = next(s for s in i["streams"] if s["codec_type"] == "video")
        tem_audio = any(s["codec_type"] == "audio" for s in i["streams"])
        c = rodar("ffmpeg", "-i", v, "-vf", "select='gt(scene,0.25)',showinfo", "-an", "-f", "null", "-").stderr
        cortes = [round(float(x), 1) for x in re.findall(r"pts_time:([\d.]+)", c)]
        # folha: 3 quadros do começo (gancho) + 9 distribuídos até o fim
        tempos = [0.2, 1.0, 2.0] + [round(3 + (max(dur - 3.4, 0.1)) * n / 8, 2) for n in range(9)]
        for n, t in enumerate(tempos):
            rodar("ffmpeg", "-y", "-ss", str(min(t, max(dur - 0.2, 0))), "-i", v, "-frames:v", "1", "-vf",
                  "scale=300:534:force_original_aspect_ratio=decrease,pad=300:534:(ow-iw)/2:(oh-ih)/2", os.path.join(d, f"q{n:02d}.png"))
        rodar("ffmpeg", "-y", "-i", os.path.join(d, "q%02d.png"), "-vf", "tile=6x2:padding=6", "-frames:v", "1", "-q:v", "4", base + ".jpg")
        volume, fala = None, ""
        if tem_audio:
            m = re.search(r"I:\s+(-?[\d.]+) LUFS\s+Threshold", rodar("ffmpeg", "-i", v, "-af", "ebur128", "-f", "null", "-").stderr[-1500:])
            volume = m.group(1) if m else None
            fala = " ".join(s.text.strip() for s in ouvinte().transcribe(v, language="pt", vad_filter=True)[0])
        return {"duracao_s": round(dur, 1), "tamanho": f"{video['width']}x{video['height']}", "cortes": len(cortes),
                "segundos_por_corte": round(dur / (len(cortes) + 1), 1), "momentos_dos_cortes": cortes[:40],
                "volume_lufs": volume, "fala": fala[:1500]}


_modelo = None
def ouvinte():
    global _modelo
    if _modelo is None:
        from faster_whisper import WhisperModel
        _modelo = WhisperModel("small", device="cpu", compute_type="int8")
    return _modelo


def main():
    perfis = [p.strip().lstrip("@") for p in sys.argv[1].split(",") if p.strip()]
    quantos = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else 2
    link = re.search(r"/(?:p|reel)/([^/?]+)", sys.argv[3]) if len(sys.argv) > 3 else None
    os.makedirs(SAIDA, exist_ok=True)
    tudo = []
    for p in perfis:
        b = consultar(p)
        if not b:
            continue
        posts = (b.get("media") or {}).get("data") or []
        videos = [m for m in posts if m.get("media_type") == "VIDEO"]
        print(f"{p}: {b.get('followers_count')} seguidores | {len(posts)} posts lidos | {len(videos)} vídeos | com arquivo: {sum(1 for m in videos if m.get('media_url'))}")
        if link:
            alvo = [m for m in posts if link.group(1) in m.get("permalink", "")]
        else:
            videos.sort(key=lambda m: (bool(m.get("media_url")), m.get("view_count") or m.get("like_count") or 0), reverse=True)
            alvo = videos[:quantos]
        for n, m in enumerate(alvo, 1):
            base = os.path.join(SAIDA, f"{p}-{n}")
            r = {"perfil": p, "seguidores": b.get("followers_count"), "link": m.get("permalink"), "quando": m.get("timestamp"),
                 "tipo": m.get("media_type"), "visualizacoes": m.get("view_count"), "curtidas": m.get("like_count"),
                 "comentarios": m.get("comments_count"), "legenda": (m.get("caption") or "")[:400]}
            try:
                if m.get("media_type") == "VIDEO" and m.get("media_url"):
                    r.update(ler(m["media_url"], base, ouvinte))
                else:
                    r["aviso"] = "a Meta não entregou o vídeo; só a capa"
                    capa = m.get("thumbnail_url") or m.get("media_url")
                    if capa:
                        urllib.request.urlretrieve(capa, base + ".jpg")
            except Exception as e:
                r["aviso"] = f"falhou: {type(e).__name__} {str(e)[:120]}"
            tudo.append(r)
    json.dump(tudo, open(os.path.join(SAIDA, "relatorio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(tudo, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
