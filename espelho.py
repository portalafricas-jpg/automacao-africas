"""Espelho do Facebook do Áfricas Play (16/12/2026, decisão do Washington: cópia idêntica).

Tudo o que o robô publica na página do Facebook do Áfricas (fotos, álbuns/carrosséis, textos com link,
Reels/vídeos) é publicado igual nas páginas da lista de espelho-config.json (hoje: Pensar Africanamente).

Como funciona: a função redes.meta() chama espelho.replicar() logo depois de cada publicação que deu certo
na página do Áfricas. As fotos sobem de novo na página-espelho e o álbum é montado com as fotos dela.
A chave da página-espelho sai na hora da META_USER_TOKEN (app AutoShareAfricas), sem chave nova no cofre.
Qualquer erro no espelho fica só no registro: nunca atrapalha a publicação do Áfricas.
"""
import json
import os

import requests

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "espelho-config.json")
API = "https://graph.facebook.com/v21.0/"

_paginas = None          # [(nome, id, token)]
_mapa_fotos = {}         # id da foto no Áfricas -> {id_pagina_espelho: id da foto no espelho}


def log(t):
    print(f"  Espelho: {t}", flush=True)


def _config():
    try:
        with open(ARQ_CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def ligado():
    return bool(_config().get("ligado"))


def pagina_africas():
    return (os.environ.get("FB_PAGE_ID") or "").strip()


def paginas():
    """Descobre (uma vez por rodada) o id e a chave de cada página-espelho pela META_USER_TOKEN."""
    global _paginas
    if _paginas is not None:
        return _paginas
    _paginas = []
    nomes = [n.lower() for n in _config().get("paginas", [])]
    usuario = (os.environ.get("META_USER_TOKEN") or "").strip()
    if not nomes or not usuario:
        if nomes:
            log("falta META_USER_TOKEN neste robô; espelho não roda aqui.")
        return _paginas
    url = API + "me/accounts"
    params = {"access_token": usuario, "limit": 100, "fields": "id,name,access_token"}
    while url:
        r = requests.get(url, params=params, timeout=60).json()
        for p in r.get("data", []):
            if (p.get("name") or "").lower() in nomes and p.get("access_token"):
                _paginas.append((p["name"], p["id"], p["access_token"]))
        url = (r.get("paging") or {}).get("next")
        params = None
    faltam = set(nomes) - {n.lower() for n, _, _ in _paginas}
    if faltam:
        log(f"páginas não encontradas na chave da Meta: {sorted(faltam)}")
    return _paginas


def preparar_arquivos(arquivos):
    """Lê os arquivos uma vez (bytes), para servirem ao Áfricas e às páginas-espelho."""
    if not arquivos:
        return arquivos
    novos = {}
    for chave, v in arquivos.items():
        if isinstance(v, tuple) and len(v) >= 2 and hasattr(v[1], "read"):
            conteudo = v[1].read()
            novos[chave] = (v[0], conteudo) + tuple(v[2:])
        else:
            novos[chave] = v
    return novos


def deve_espelhar(metodo, caminho):
    pag = pagina_africas()
    if metodo != "POST" or not pag or not ligado():
        return False
    return caminho in (f"{pag}/photos", f"{pag}/feed", f"{pag}/videos")


def replicar(caminho, dados, arquivos, resposta, chamar):
    """chamar(metodo, caminho, token, dados, arquivos) = a mesma função meta() do robô."""
    destino = caminho.split("/", 1)[1]
    id_africas = (resposta or {}).get("id") or (resposta or {}).get("post_id")
    for nome, pid, token in paginas():
        try:
            d = dict(dados or {})
            if destino == "feed":
                for k, v in list(d.items()):
                    if k.startswith("attached_media"):
                        media = json.loads(v)
                        trocada = _mapa_fotos.get(media.get("media_fbid"), {}).get(pid)
                        if not trocada:
                            raise RuntimeError("foto do álbum não foi copiada antes")
                        d[k] = json.dumps({**media, "media_fbid": trocada})
            r = chamar("POST", f"{pid}/{destino}", token, d, arquivos)
            if destino == "photos" and id_africas:
                _mapa_fotos.setdefault(id_africas, {})[pid] = r.get("id")
            if destino != "photos" or str(d.get("published", "true")).lower() != "false":
                log(f"{nome}: publicado ({destino}) {r.get('id') or r.get('post_id')}")
        except Exception as e:
            log(f"{nome}: não copiou ({destino}): {e}")


# ------------------------------------------------ conferência e teste (python espelho.py conferir|teste)
def _ultimo_post_africas():
    import redes as R
    pag = pagina_africas()
    tok = os.environ["META_PAGE_TOKEN"].strip()
    r = R._meta("GET", f"{pag}/posts", tok, {"limit": 5, "fields":
               "id,message,permalink_url,attachments{type,media{image{src}},subattachments{media{image{src}}}}"})
    for p in r.get("data", []):
        fotos = []
        for a in (p.get("attachments") or {}).get("data", []):
            subs = (a.get("subattachments") or {}).get("data") or [a]
            fotos += [s["media"]["image"]["src"] for s in subs if s.get("media", {}).get("image")]
        if p.get("message") and fotos:
            return p, fotos
    raise SystemExit("Nenhum post recente com fotos no Facebook do Áfricas.")


if __name__ == "__main__":
    import sys
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    achadas = paginas()
    log(f"páginas-espelho encontradas: {[(n, i) for n, i, _ in achadas]} · ligado: {ligado()}")
    if acao == "teste":
        post, fotos = _ultimo_post_africas()
        log(f"post do Áfricas usado no teste: {post.get('permalink_url')} ({len(fotos)} foto(s))")
        log("texto: " + post["message"][:300].replace("\n", " "))
        if os.environ.get("PUBLICAR") == "sim":
            import redes as R
            for nome, pid, token in achadas:
                ids = [R._meta("POST", f"{pid}/photos", token, {"published": "false", "url": u})["id"] for u in fotos]
                dados = {"message": post["message"]}
                for i, f in enumerate(ids):
                    dados[f"attached_media[{i}]"] = json.dumps({"media_fbid": f})
                r = R._meta("POST", f"{pid}/feed", token, dados)
                log(f"{nome}: TESTE publicado {r.get('id')}")
