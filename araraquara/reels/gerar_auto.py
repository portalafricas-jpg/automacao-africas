# Gerador automático do Reels do Araraquara News (Padrão Reels, 31/12/2026).
# Uso: python araraquara/reels/gerar_auto.py --titulo T --foto ARQ --texto NARRACAO --voz masculina|feminina --tag TAG --saida PASTA
# Narra o texto (voz escolhida), mede o tempo de cada palavra e monta o vídeo com teste_aida.video (modelo C).
import argparse
import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))

import narracao          # noqa: E402  (voz e tempos de palavra)
import teste_aida        # noqa: E402  (montagem do vídeo, modelo C)


def montar(titulo, foto, texto, voz, tag, saida, gravar_voz=True, audio_teste=None):
    os.makedirs(saida, exist_ok=True)
    pasta = os.path.join(saida, "voz")
    os.makedirs(pasta, exist_ok=True)
    if audio_teste:
        arquivo = audio_teste                      # teste local: áudio já pronto
    else:
        arquivos = narracao.gravar([texto], pasta, vozes=[voz])
        if not arquivos:
            raise SystemExit("PARADO: a narração não foi gravada.")
        arquivo = arquivos[0]
    # tempos por palavra (no GitHub mede no áudio; no teste local divide pelo tamanho das palavras)
    if audio_teste:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", arquivo], capture_output=True, text=True).stdout)
        palavras = texto.split()
        pesos = [max(len(p), 2) for p in palavras]
        t, lista = 0.0, []
        for p, w in zip(palavras, pesos):
            d = dur * w / sum(pesos)
            lista.append((p, t, t + d))
            t += d
    else:
        dur = narracao.duracao(arquivo)
        try:
            lista = narracao.tempos_palavras([arquivo], [texto])[0]
            lista = [(p, a, b) for p, (a, b) in zip(texto.split(), lista)]
        except Exception as e:      # 31/12/2026: se o cronometrista de palavras falhar, a legenda segue com tempo proporcional
            print("Tempo por palavra indisponível, usa tempo proporcional:", str(e)[:120])
            pesos = [max(len(p), 2) for p in texto.split()]
            t, lista = 0.0, []
            for p, w in zip(texto.split(), pesos):
                d = dur * w / sum(pesos)
                lista.append((p, t, t + d))
                t += d
    falas = [{"texto": texto, "inicio": 0.0, "fim": dur, "palavras": lista}]
    tempos = os.path.join(saida, "tempos.json")
    json.dump(falas, open(tempos, "w", encoding="utf-8"), ensure_ascii=False)
    duracao = round(dur + 1.5, 2)
    audio_ret = os.path.join(saida, "narracao.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arquivo, "-t", str(duracao), audio_ret], check=True)
    destino = os.path.join(saida, "reels.mp4")
    os.environ.setdefault("TMP_LEG", os.path.join(saida, "tmp"))
    os.makedirs(os.environ["TMP_LEG"], exist_ok=True)
    teste_aida.video("C", foto, audio_ret, falas, titulo, tag, destino, duracao)
    return destino


def publicar(arquivo, legenda, dry_run=True):
    """Publica o Reels no Instagram e no Facebook do Araraquara News (conta 'araraquara').
    dry_run=True só mostra o que faria. Sem teste no GitHub, nada é publicado."""
    if dry_run:
        print("PRÉVIA (nada publicado): ", arquivo, "| legenda:", legenda[:80])
        return None
    sys.path.insert(0, RAIZ)
    import ao_vivo
    import video
    tk, pag, ig, nome = ao_vivo._conta_destino("araraquara")
    midia, link = video.publicar_instagram(arquivo, legenda, tk, ig)
    try:
        video.publicar_facebook(arquivo, legenda, tk, pag)
    except Exception as e:
        print("Facebook não saiu:", str(e)[:160])
    print(nome + ": Reels publicado", link)
    return link


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--titulo", required=True)
    p.add_argument("--foto", required=True)
    p.add_argument("--texto", required=True)
    p.add_argument("--voz", choices=["masculina", "feminina"], required=True)
    p.add_argument("--tag", default="POLICIAL")
    p.add_argument("--saida", required=True)
    p.add_argument("--audio_teste", default=None, help="só para teste local: áudio pronto no lugar da voz")
    p.add_argument("--publicar", action="store_true", help="publica de verdade (sem isso, só mostra a prévia)")
    p.add_argument("--legenda", default="")
    a = p.parse_args()
    video_pronto = montar(a.titulo, a.foto, a.texto, a.voz, a.tag, a.saida, audio_teste=a.audio_teste)
    print(video_pronto)
    publicar(video_pronto, a.legenda or a.titulo, dry_run=not a.publicar)
