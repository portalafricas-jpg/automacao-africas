"""Threads do Áfricas Play (@africasplay), pela API oficial do Threads (graph.threads.net).

Como funciona (aprovado pelo Washington em 28/11/2026):
- No Threads vai "frase curta com opinião": a partir de cada matéria que sai em carrossel no
  Instagram, o Claude escreve uma frase de até 2 linhas e o robô publica com o link da matéria.
- Só publica se threads-config.json estiver com "ligado": true (liga só com o sim do Washington).
- Se algo der errado aqui, o Instagram e o Facebook seguem normais (o erro só vai para o registro).

A chave do Threads (sem passar pelo Washington e sem gravar no cofre do GitHub):
- O robô deriva um par de chaves a partir de um segredo que já está no cofre (GMAIL_SENHA_APP).
  A parte pública pode ficar à vista; a parte privada nunca sai do robô.
- A chave do Threads e o segredo do app ficam em estado/threads-chave.json, TRANCADOS com a parte
  pública. Só o robô, com o segredo do cofre, consegue abrir.
- A chave do Threads vale 60 dias; o robô renova sozinho toda semana (threads.yml).
- Atenção: se a GMAIL_SENHA_APP for trocada, é preciso autorizar o Threads de novo.

Ações (python threads.py <acao>):
  chave-publica       mostra a parte pública (para trancar o segredo do app)
  trocar-codigo       troca o código da autorização (CODIGO) pela chave de 60 dias e guarda trancada
  renovar             renova a chave (rodar toda semana)
  previa              escreve estado/previa-threads.md com 3 exemplos, sem publicar
  conferir            confere se a chave funciona e mostra a conta
"""
import base64
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "threads-config.json")
ARQ_CHAVE = os.path.join(PASTA, "estado", "threads-chave.json")
ARQ_PREVIA = os.path.join(PASTA, "estado", "previa-threads.md")
API = "https://graph.threads.net/v1.0/"
MODELO = "claude-haiku-5-5"
LIMITE = 500  # o Threads aceita até 500 caracteres por post
REDIRECT = "https://aplicativo.africas.com.br/threads-retorno/"

INSTRUCAO = """Você escreve para o Threads do Áfricas Play, app e portal de cultura e mídia preta.
Recebe o título e o resumo de uma matéria e devolve UM post curto, em português do Brasil:
- no máximo 2 linhas e NO MÁXIMO 220 caracteres no total (conte; se passar, corte), com um olhar opinativo e humano sobre o fato,
  do jeito que um perfil de mídia preta comenta a notícia (provoca reflexão, orgulho ou debate);
- nunca invente dados, nomes, números ou falas que não estejam no título ou no resumo;
- sem hashtags, sem emojis em excesso (no máximo 1), sem "clique no link", sem aspas em volta;
- não comece com "Hoje" nem use datas.
Responda só com o texto do post."""


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- tranca (criptografia)
def _privada():
    segredo = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not segredo:
        raise RuntimeError("falta GMAIL_SENHA_APP no robô")
    semente = hashlib.sha256(("threads-africas:" + segredo).encode("utf-8")).digest()
    return X25519PrivateKey.from_private_bytes(semente)


def chave_publica_b64():
    pub = _privada().public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(pub).decode()


def _chave_aes(compartilhado):
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"threads-africas").derive(compartilhado)


def trancar(texto, pub_b64):
    pub = X25519PublicKey.from_public_bytes(base64.b64decode(pub_b64))
    efemera = X25519PrivateKey.generate()
    aes = AESGCM(_chave_aes(efemera.exchange(pub)))
    nonce = os.urandom(12)
    cifra = aes.encrypt(nonce, texto.encode("utf-8"), None)
    epub = efemera.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return base64.b64encode(epub + nonce + cifra).decode()


def abrir(tranca_b64):
    bruto = base64.b64decode(tranca_b64)
    epub, nonce, cifra = bruto[:32], bruto[32:44], bruto[44:]
    compartilhado = _privada().exchange(X25519PublicKey.from_public_bytes(epub))
    return AESGCM(_chave_aes(compartilhado)).decrypt(nonce, cifra, None).decode("utf-8")


# ---------------------------------------------------------------- estado
def ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def gravar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def ligado():
    return bool(ler_json(ARQ_CONFIG, {}).get("ligado"))


def _token():
    dados = ler_json(ARQ_CHAVE, {})
    if not dados.get("token"):
        raise RuntimeError("o Threads ainda não foi autorizado (falta estado/threads-chave.json)")
    tok = abrir(dados["token"])
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{tok}")
    return tok, dados.get("user_id") or "me"


def _guardar_token(tok, expira_em_s, user_id=None):
    dados = ler_json(ARQ_CHAVE, {})
    dados["token"] = trancar(tok, chave_publica_b64())
    dados["expira"] = (datetime.now(timezone.utc) + timedelta(seconds=int(expira_em_s or 0))).isoformat()
    dados["renovada_em"] = datetime.now(timezone.utc).isoformat()
    if user_id:
        dados["user_id"] = str(user_id)
    gravar_json(ARQ_CHAVE, dados)


# ---------------------------------------------------------------- API do Threads
def _get(caminho, params):
    url = API + caminho + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def _post(caminho, params):
    dados = urllib.parse.urlencode(params).encode("utf-8")
    with urllib.request.urlopen(urllib.request.Request(API + caminho, data=dados), timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def trocar_codigo(codigo):
    dados = ler_json(ARQ_CHAVE, {})
    app_id = dados.get("app_id")
    if not app_id or not dados.get("app_secret"):
        raise RuntimeError("faltam app_id e app_secret (trancado) em estado/threads-chave.json")
    segredo = abrir(dados["app_secret"])
    print(f"::add-mask::{segredo}") if os.environ.get("GITHUB_ACTIONS") else None
    dados_curta = urllib.parse.urlencode({
        "client_id": app_id, "client_secret": segredo, "grant_type": "authorization_code",
        "redirect_uri": REDIRECT, "code": codigo.strip().rstrip("#_")}).encode("utf-8")
    with urllib.request.urlopen(urllib.request.Request(
            "https://graph.threads.net/oauth/access_token", data=dados_curta), timeout=60) as r:
        curta = json.loads(r.read().decode("utf-8"))
    longa = _get("access_token", {"grant_type": "th_exchange_token", "client_secret": segredo,
                                  "access_token": curta["access_token"]})
    _guardar_token(longa["access_token"], longa.get("expires_in"), curta.get("user_id"))
    log("Threads autorizado: chave de 60 dias guardada trancada.")


def renovar():
    if not ler_json(ARQ_CHAVE, {}).get("token"):
        log("Threads ainda não autorizado: nada para renovar.")
        return
    tok, _ = _token()
    nova = _get("refresh_access_token", {"grant_type": "th_refresh_token", "access_token": tok})
    _guardar_token(nova["access_token"], nova.get("expires_in"))
    log(f"Chave do Threads renovada (vale até {ler_json(ARQ_CHAVE, {}).get('expira', '?')[:10]}).")


def conferir():
    tok, uid = _token()
    eu = _get("me", {"fields": "id,username,name", "access_token": tok})
    log(f"Threads conectado: @{eu.get('username')} (id {eu.get('id')})")
    return eu


def publicar(texto, link=""):
    tok, uid = _token()
    params = {"media_type": "TEXT", "text": texto[:LIMITE], "access_token": tok}
    if link:
        params["link_attachment"] = link
    criado = _post(f"{uid}/threads", params)
    pub = _post(f"{uid}/threads_publish", {"creation_id": criado["id"], "access_token": tok})
    return pub.get("id")


# ---------------------------------------------------------------- texto (Claude)
def frase(titulo, resumo):
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return ""
    corpo = f"Título: {titulo}\nResumo: {resumo}"
    dados = json.dumps({"model": MODELO, "max_tokens": 3000, "system": INSTRUCAO,
                        "messages": [{"role": "user", "content": corpo}]}).encode("utf-8")
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=dados, headers={
        "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode("utf-8"))
    texto = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text").strip()
    if not texto:
        log(f"  Threads: o Claude não devolveu texto (stop_reason={resp.get('stop_reason')})")
    texto = texto.strip('"“” ')
    if len(texto) > 260:  # frase curta: se o Claude passar do tamanho, corta na última frase inteira
        corte = texto[:260].rsplit('. ', 1)[0]
        texto = corte if corte.endswith('.') else corte + '.'
    return texto[:LIMITE]


def publicar_materia(item, textos=None):
    """Chamado pelo robô das redes depois de cada carrossel. Só age se estiver ligado."""
    if not ligado():
        return None
    resumo = (item.get("resumo") or (textos or {}).get("frase_destaque") or "")[:600]
    texto = frase(item.get("titulo", ""), resumo)
    if not texto:
        log("  Threads: sem frase do Claude; post fica de fora.")
        return None
    pid = publicar(texto, item.get("link", ""))
    log(f"  Threads: publicado ({pid}).")
    return pid


# ---------------------------------------------------------------- prévia
def previa():
    posts = ler_json(os.path.join(PASTA, "estado", "posts-redes.json"), [])
    recentes = [p for p in reversed(posts) if p.get("titulo") and p.get("tipo") != "reels"][:3]
    linhas = ["# Prévia do Threads (@africasplay)", "",
              "Nada foi publicado. Abaixo, 3 matérias recentes e como elas sairiam no Threads.", ""]
    try:
        eu = conferir()
        linhas.append(f"- Conexão com o Threads: OK (@{eu.get('username')})")
    except Exception as e:
        linhas.append(f"- Conexão com o Threads: ainda não ({e})")
    linhas.append(f"- Chave de liga/desliga: {'ligada' if ligado() else 'desligada (nada sai no Threads)'}")
    linhas.append("")
    for p in recentes:
        linhas += [f"## {p['titulo']}", "", frase(p["titulo"], p.get("resumo", "")) or "(sem frase)", "",
                   f"Link: {p.get('link', '')}", ""]
    os.makedirs(os.path.dirname(ARQ_PREVIA), exist_ok=True)
    with open(ARQ_PREVIA, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    resumo = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as f:
            f.write("\n".join(linhas))
    log("\n".join(linhas))


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else ""
    if acao == "chave-publica":
        log("Parte pública (pode ficar à vista): " + chave_publica_b64())
    elif acao == "trocar-codigo":
        trocar_codigo(os.environ["CODIGO"])
    elif acao == "renovar":
        renovar()
    elif acao == "previa":
        previa()
    elif acao == "conferir":
        conferir()
    else:
        log(__doc__)
