"""TikTok do Áfricas Play (@africasplay) pela API oficial (app "Áfricas Play").

Como funciona:
- A "mesa de postagem" é a página https://aplicativo.africas.com.br/tiktok/ . Ela conversa com o
  Worker "tiktok-africas" do Cloudflare (cloudflare/tiktok.js), que guarda a autorização do TikTok,
  a fila de vídeos e faz a postagem direta (Content Posting API, Direct Post).
- O robô põe os vídeos na fila; a postagem segue as regras do TikTok (escolha de quem pode ver,
  comentários, dueto, costura, aviso de conteúdo de marca e confirmação de uso de música).
- Até a auditoria do TikTok, os posts só podem sair como privados (SELF_ONLY).

Segredos: ficam TRANCADOS em estado/tiktok-chave.json (mesma tranca do Threads, só o robô abre).
Nunca pedir chave ao Washington.

Ações (python tiktok.py <acao>):
- publicar-worker : publica/atualiza o Worker com os segredos do ambiente escolhido (sandbox ou producao)
- conferir        : mostra se a conta está conectada, o nome e as opções de privacidade
- enfileirar      : põe um vídeo na fila (env VIDEO=caminho.mp4, TITULO=legenda, ORIGEM=texto)
- fila            : lista a fila
- link            : mostra o endereço da mesa de postagem (sem a chave)
- enviar-link     : manda ao Washington, por e-mail, o link da mesa já com a chave de acesso
                    (a chave não passa pela conversa com o Claude)
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

import threads  # tranca (abrir) e leitura de JSON
import cloudflare_publicar as cf

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CHAVE = os.path.join(PASTA, "estado", "tiktok-chave.json")
ARQ_CODIGO = os.path.join(PASTA, "cloudflare", "tiktok.js")
ARQ_CONFIG = os.path.join(PASTA, "tiktok-config.json")
NOME_WORKER = "tiktok-africas"
MESA = "https://aplicativo.africas.com.br/tiktok/"


def log(msg):
    print(msg, flush=True)


def _dados():
    d = threads.ler_json(ARQ_CHAVE, {})
    if not d:
        raise SystemExit("Falta estado/tiktok-chave.json")
    return d


def _chave_painel():
    k = threads.abrir(_dados()["chave_painel"])
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{k}")
    return k


def _endereco():
    cfg = threads.ler_json(ARQ_CONFIG, {})
    return cfg.get("worker") or f"https://{NOME_WORKER}.africasplay.workers.dev"


def publicar_worker():
    d = _dados()
    amb = d.get("ambiente", "sandbox")
    cred = d[amb]
    if not cred.get("client_secret"):
        raise SystemExit(f"Falta o segredo do ambiente {amb}.")
    segredo = threads.abrir(cred["client_secret"])
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{segredo}")
    cid = cf.conta()
    ns = cf.namespace(cid)
    r2 = cf.balde(cid)
    meta = {"main_module": "tiktok.js", "compatibility_date": "2024-11-01",
            "bindings": [
                {"type": "kv_namespace", "name": "KV", "namespace_id": ns},
                {"type": "r2_bucket", "name": "R2", "bucket_name": r2},
                {"type": "plain_text", "name": "CLIENT_KEY", "text": cred["client_key"]},
                {"type": "secret_text", "name": "CLIENT_SECRET", "text": segredo},
                {"type": "secret_text", "name": "CHAVE", "text": _chave_painel()},
            ]}
    fronteira = "----africas" + uuid.uuid4().hex
    with open(ARQ_CODIGO, "rb") as f:
        codigo = f.read()
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode(),
        json.dumps(meta).encode(), b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"tiktok.js\"; filename=\"tiktok.js\"\r\n"
        "Content-Type: application/javascript+module\r\n\r\n".encode(),
        codigo, f"\r\n--{fronteira}--\r\n".encode(),
    ]
    cf.api("PUT", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}", b"".join(partes),
           {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = cf.subdominio(cid)
    cf.api("POST", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}/subdomain", {"enabled": True})
    endereco = f"https://{NOME_WORKER}.{sub}.workers.dev"
    cfg = threads.ler_json(ARQ_CONFIG, {})
    cfg.update({"worker": endereco, "ambiente": amb})
    threads.gravar_json(ARQ_CONFIG, cfg)
    log(f"Worker publicado ({amb}): {endereco}")


def _api(caminho, metodo="GET", corpo=None, cab=None):
    h = {"X-Chave": _chave_painel(), "User-Agent": "robo-africas"}
    h.update(cab or {})
    if isinstance(corpo, dict):
        corpo = json.dumps(corpo).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(_endereco() + caminho, data=corpo, headers=h, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Worker respondeu {e.code}: {e.read()[:400]!r}")


def conferir():
    c = _api("/api/conta")
    if not c.get("conectado"):
        log("TikTok ainda NÃO conectado. Abrir a mesa de postagem e clicar em Conectar.")
        return c
    u = c.get("usuario", {})
    cr = c.get("criador", {})
    log(f"Conectado: {u.get('display_name')} · escopos {c.get('escopos')} · reautorizar até {c.get('renovar_ate')}")
    log(f"Quem pode ver (opções do TikTok): {cr.get('privacy_level_options')}")
    log(f"Duração máxima: {cr.get('max_video_post_duration_sec')} s")
    if c.get("erro_criador"):
        log(f"Aviso do TikTok: {c['erro_criador']}")
    return c


def _duracao(caminho):
    try:
        s = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", caminho],
                           capture_output=True, text=True, timeout=60).stdout.strip()
        return round(float(s))
    except Exception:
        return 0


def enfileirar(caminho, titulo, origem="", ident=None):
    with open(caminho, "rb") as f:
        video = f.read()
    fronteira = "----africas" + uuid.uuid4().hex
    campos = {"titulo": titulo, "origem": origem, "duracao": str(_duracao(caminho))}
    if ident:
        campos["id"] = ident
    partes = []
    for k, v in campos.items():
        partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n".encode(),
                   v.encode("utf-8"), b"\r\n"]
    partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"video.mp4\"\r\n"
               "Content-Type: video/mp4\r\n\r\n".encode(), video, f"\r\n--{fronteira}--\r\n".encode()]
    item = _api("/api/fila", "POST", b"".join(partes), {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    log(f"Na fila do TikTok: {item.get('id')} · {item.get('titulo', '')[:60]}")
    return item


def listar():
    for i in _api("/api/fila").get("itens", []):
        log(f"{i['id']} · {i.get('estado')} · {i.get('status_tiktok', '')} · {i.get('titulo', '')[:60]}")


def enviar_link():
    import envio_assessorias as ea
    link = MESA + "#k=" + _chave_painel()
    texto = ("Washington, este é o link da mesa de postagem do TikTok do Áfricas Play.\n\n"
             f"{link}\n\n"
             "Abra no computador, no Chrome (o mesmo em que o Claude trabalha). O link grava a chave de acesso "
             "no navegador; depois disso basta abrir aplicativo.africas.com.br/tiktok/.\n"
             "Não encaminhe este e-mail: quem tiver o link consegue publicar no TikTok do Áfricas.\n")
    smtp = ea.conectar()
    ea.enviar(smtp, ea.CONTA, "TikTok: link da mesa de postagem (não encaminhar)", texto)
    smtp.quit()
    log("Link enviado por e-mail.")


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if acao == "publicar-worker":
        publicar_worker()
    elif acao == "enfileirar":
        enfileirar(os.environ["VIDEO"], os.environ.get("TITULO", ""), os.environ.get("ORIGEM", ""))
    elif acao == "fila":
        listar()
    elif acao == "enviar-link":
        enviar_link()
    elif acao == "link":
        log(MESA)
    else:
        conferir()
