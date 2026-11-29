"""Cópia das fotos das matérias no GitHub (plano B aprovado por Washington em 29/11/2026).

Por quê: o site africas.com.br às vezes bloqueia os robôs (erro 415 / página de proteção) e aí as fotos não
baixam. Agora, toda foto que o robô consegue baixar ganha uma cópia no galho "midia", na pasta
fotos/AAAA-MM-DD/. O limpador (limpa-midia.yml, todo dia às 3h) apaga o que tem mais de 15 dias, para o
depósito não estourar.

Ordem para conseguir uma foto:
  1. a cópia guardada no GitHub (se já existe);
  2. o site, como sempre (e guarda a cópia);
  3. se o site bloquear: a foto da fonte original da matéria, registrada pelo robô do portal
     (estado/publicadas.json), achada pelo título da própria matéria (mesma matéria, mesma foto do texto).
No fim da rodada, guardar() grava as cópias novas de uma vez só.
"""
import hashlib
import io
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image

PASTA = os.path.dirname(os.path.abspath(__file__))
FUSO = ZoneInfo("America/Sao_Paulo")
REPO = "portalafricas-jpg/automacao-africas"
LADO_MAX = 1600           # suficiente para o vídeo (1080 de largura) e o carrossel; deixa o arquivo leve
_indice = None
_pendentes = []


def log(t):
    print(t, flush=True)


def _chave(url):
    return hashlib.sha1(url.strip().encode()).hexdigest()[:20]


def _carregar_indice():
    """Lista as cópias pela API do GitHub (sem baixar os vídeos do galho midia)."""
    global _indice
    if _indice is not None:
        return _indice
    _indice = {}
    try:
        import json
        import urllib.request
        cab = {"Accept": "application/vnd.github+json"}
        if os.environ.get("GITHUB_TOKEN"):
            cab["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/git/trees/midia?recursive=1", headers=cab)
        with urllib.request.urlopen(req, timeout=60) as r:
            arvore = json.loads(r.read().decode())
        for item in arvore.get("tree", []):
            if item.get("path", "").startswith("fotos/"):
                _indice[os.path.splitext(os.path.basename(item["path"]))[0]] = item["path"]
    except Exception as e:
        log(f"Fotos: não li a lista de cópias do GitHub ({str(e)[:80]}).")
    return _indice


def _valida(dados):
    """Só aceita se for imagem de verdade (o site bloqueado devolve página HTML)."""
    try:
        img = Image.open(io.BytesIO(dados))
        img.load()
        return img.convert("RGB")
    except Exception:
        return None


def _guardar_copia(url, img):
    k = _chave(url)
    if k in _carregar_indice() or any(k in p for p in _pendentes):
        return
    rel = f"fotos/{datetime.now(FUSO).strftime('%Y-%m-%d')}/{k}.jpg"
    destino = os.path.join(PASTA, rel)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    copia = img.copy()
    copia.thumbnail((LADO_MAX, LADO_MAX), Image.LANCZOS)
    copia.save(destino, "JPEG", quality=88)
    _pendentes.append(rel)


def _do_github(url):
    rel = _carregar_indice().get(_chave(url))
    if not rel:
        return None
    try:
        import urllib.request
        with urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/midia/{rel}", timeout=60) as r:
            return r.read()
    except Exception:
        return None


def _baixar(url):
    import redes as R
    try:
        return R.baixar(url)
    except Exception:
        return None


def original_pelo_titulo(titulo):
    """Foto da fonte original, registrada pelo robô do portal para a mesma matéria."""
    if not titulo:
        return ""
    import json
    import redes as R
    alvo = R.normalizar(titulo)
    try:
        for m in reversed(json.load(open(os.path.join(PASTA, "estado", "publicadas.json"), encoding="utf-8"))):
            if R.normalizar(m.get("titulo", "")) == alvo and m.get("imagem"):
                return m["imagem"]
    except Exception:
        pass
    return ""


def obter(url, titulo=None):
    """Devolve os bytes da foto (JPEG ou original) ou None."""
    if not url:
        return None
    dados = _do_github(url)
    if dados and _valida(dados):
        return dados
    dados = _baixar(url)
    img = _valida(dados) if dados else None
    if img is not None:
        _guardar_copia(url, img)
        return dados
    orig = original_pelo_titulo(titulo)
    if orig and orig != url:
        dados = _do_github(orig) or _baixar(orig)
        img = _valida(dados) if dados else None
        if img is not None:
            log(f"Fotos: site bloqueado; usei a foto da fonte original da mesma matéria: {titulo[:60]}")
            _guardar_copia(url, img)     # da próxima vez, a cópia já responde pelo endereço do site
            return dados
    return None


def registrar(url, dados):
    """Para quem baixou por outro caminho (ex.: tentativa como navegador): guarda a cópia."""
    img = _valida(dados) if dados else None
    if img is not None:
        _guardar_copia(url, img)


def guardar():
    """Grava no galho midia as cópias novas desta rodada, uma a uma pela API do GitHub
    (sem baixar o galho inteiro, que tem os vídeos)."""
    global _pendentes
    if not _pendentes:
        return
    import base64
    import json
    import time
    import urllib.error
    import urllib.request
    lista, _pendentes = _pendentes, []
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        log("Fotos: sem permissão de gravar nesta rodada; as cópias ficam para a próxima.")
        return
    ok = 0
    for rel in lista:
        corpo = json.dumps({"message": "Foto de matéria (cópia de 15 dias)", "branch": "midia",
                            "content": base64.b64encode(open(os.path.join(PASTA, rel), "rb").read()).decode()}).encode()
        for tentativa in range(3):
            try:
                req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/contents/{rel}", data=corpo,
                                             method="PUT", headers={"Authorization": f"Bearer {token}",
                                                                    "Accept": "application/vnd.github+json"})
                urllib.request.urlopen(req, timeout=60).read()
                ok += 1
                break
            except urllib.error.HTTPError as e:
                if e.code == 422:      # já existe
                    break
                time.sleep(3 * (tentativa + 1))
            except Exception:
                time.sleep(3 * (tentativa + 1))
    log(f"Fotos: {ok} de {len(lista)} cópia(s) guardada(s) no GitHub (ficam 15 dias).")
