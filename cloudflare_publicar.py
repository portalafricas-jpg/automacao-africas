"""Publica o formulário das assessorias no Cloudflare Workers (grátis) e conversa com o KV.

O token fica só no cofre do GitHub (CLOUDFLARE_API_TOKEN). Uso:
  python cloudflare_publicar.py publicar   -> cria o KV (se faltar), publica o formulário e grava o endereço
  python cloudflare_publicar.py paginas    -> publica a política de privacidade e os termos de uso
Funções usadas pelo robô de envio: gravar_pagina(), ler_respostas(), apagar_resposta().
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

API = "https://api.cloudflare.com/client/v4"
NOME_WORKER = "formulario-africas"
NOME_KV = "assessorias"
NOME_R2 = "africas-assessorias"  # fotos, vídeos brutos e áudios do formulário (09/12/2026)
SUBDOMINIO_PREFERIDO = "africasplay"
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_FORMULARIO = os.path.join(PASTA, "assessorias", "formulario.json")
ARQ_CODIGO = os.path.join(PASTA, "cloudflare", "formulario.js")


def _token():
    t = (os.environ.get("CLOUDFLARE_API_TOKEN") or "").strip()
    if not t:
        raise SystemExit("Falta CLOUDFLARE_API_TOKEN no cofre.")
    return t


def api(metodo, caminho, dados=None, cabecalhos=None, cru=False):
    h = {"Authorization": f"Bearer {_token()}"}
    corpo = None
    if dados is not None and not isinstance(dados, (bytes, bytearray)):
        corpo = json.dumps(dados).encode()
        h["Content-Type"] = "application/json"
    elif dados is not None:
        corpo = dados
    h.update(cabecalhos or {})
    req = urllib.request.Request(API + caminho, data=corpo, method=metodo, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            bruto = r.read()
    except urllib.error.HTTPError as e:
        bruto = e.read()
        if cru:
            raise
        raise SystemExit(f"Cloudflare recusou {metodo} {caminho}: {e.code} {bruto[:500]!r}")
    if cru:
        return bruto
    return json.loads(bruto or b"{}")


def conta():
    contas = api("GET", "/accounts")["result"]
    if not contas:
        raise SystemExit("O token não enxerga nenhuma conta do Cloudflare.")
    return contas[0]["id"]


def namespace(cid):
    for ns in api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"]:
        if ns["title"] == NOME_KV:
            return ns["id"]
    return api("POST", f"/accounts/{cid}/storage/kv/namespaces", {"title": NOME_KV})["result"]["id"]


def balde(cid):
    """Cria o balde do R2 se ainda não existir (exige o R2 ativado na conta)."""
    nomes = [b["name"] for b in (api("GET", f"/accounts/{cid}/r2/buckets").get("result") or {}).get("buckets", [])]
    if NOME_R2 not in nomes:
        api("POST", f"/accounts/{cid}/r2/buckets", {"name": NOME_R2})
        print("Balde do R2 criado:", NOME_R2)
    # Regra de 09/12/2026 (Washington): vídeos brutos saem 7 dias depois de publicados (robô) e, sem uso, em no máximo 30 dias.
    # Fotos NÃO têm prazo: vão para a biblioteca de personalidades e espaços.
    try:
        api("PUT", f"/accounts/{cid}/r2/buckets/{NOME_R2}/lifecycle", {"rules": [
            {"id": "videos-30-dias", "enabled": True, "conditions": {"prefix": "videos/"},
             "deleteObjectsTransition": {"condition": {"type": "Age", "maxAge": 30 * 86400}},
             "abortMultipartUploadsTransition": {"condition": {"type": "Age", "maxAge": 7 * 86400}}}]})
        print("Regra do R2: vídeos apagados com 30 dias")
    except SystemExit as e:
        print("Regra do R2 não gravada:", e)
    return NOME_R2


def subdominio(cid):
    try:
        r = api("GET", f"/accounts/{cid}/workers/subdomain")
        sub = (r.get("result") or {}).get("subdomain")
        if sub:
            return sub
    except SystemExit:
        pass
    r = api("PUT", f"/accounts/{cid}/workers/subdomain", {"subdomain": SUBDOMINIO_PREFERIDO})
    return r["result"]["subdomain"]


def publicar():
    cid = conta()
    ns = namespace(cid)
    r2 = balde(cid)
    codigo = open(ARQ_CODIGO, "rb").read()
    meta = {"main_module": "formulario.js", "compatibility_date": "2024-11-01",
            "bindings": [{"type": "kv_namespace", "name": "KV", "namespace_id": ns},
                         {"type": "r2_bucket", "name": "R2", "bucket_name": r2}]}
    fronteira = "----africas" + uuid.uuid4().hex
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(meta).encode() + b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"formulario.js\"; filename=\"formulario.js\"\r\n"
        f"Content-Type: application/javascript+module\r\n\r\n".encode() + codigo + b"\r\n",
        f"--{fronteira}--\r\n".encode(),
    ]
    api("PUT", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}", b"".join(partes),
        {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = subdominio(cid)
    api("POST", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}/subdomain", {"enabled": True})
    endereco = f"https://{NOME_WORKER}.{sub}.workers.dev"
    with open(ARQ_FORMULARIO, "w", encoding="utf-8") as f:
        json.dump({"endereco": endereco, "conta": cid, "kv": ns, "r2": r2}, f, ensure_ascii=False, indent=1)
    print(f"Formulário publicado: {endereco}")
    return endereco


def _dados():
    with open(ARQ_FORMULARIO, encoding="utf-8") as f:
        return json.load(f)


def gravar_pagina(token, dados):
    """Dados da página pessoal: nome, assessoria, e-mail, sugestões de @ e título da matéria."""
    d = _dados()
    chave = urllib.parse.quote(f"p:{token}", safe="")
    api("PUT", f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}/values/{chave}",
        json.dumps(dados, ensure_ascii=False).encode(), {"Content-Type": "text/plain; charset=utf-8"})


def ler_respostas():
    d = _dados()
    base = f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}"
    chaves = api("GET", f"{base}/keys?prefix=r:&limit=1000")["result"]
    respostas = []
    for k in chaves:
        bruto = api("GET", f"{base}/values/{urllib.parse.quote(k['name'], safe='')}", cru=True)
        r = json.loads(bruto)
        r["_chave"] = k["name"]
        respostas.append(r)
    return respostas


def apagar_resposta(chave):
    d = _dados()
    api("DELETE", f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}/values/{urllib.parse.quote(chave, safe='')}")


NOME_WORKER_PAGINAS = "paginas-africas"
ARQ_PAGINAS = os.path.join(PASTA, "cloudflare", "paginas.json")


def publicar_paginas():
    """Publica a política de privacidade e os termos de uso (worker separado, sem KV)."""
    cid = conta()
    codigo = open(os.path.join(PASTA, "cloudflare", "paginas.js"), "rb").read()
    meta = {"main_module": "paginas.js", "compatibility_date": "2024-11-01"}
    fronteira = "----africas" + uuid.uuid4().hex
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(meta).encode() + b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"paginas.js\"; filename=\"paginas.js\"\r\n"
        f"Content-Type: application/javascript+module\r\n\r\n".encode() + codigo + b"\r\n",
        f"--{fronteira}--\r\n".encode(),
    ]
    api("PUT", f"/accounts/{cid}/workers/scripts/{NOME_WORKER_PAGINAS}", b"".join(partes),
        {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = subdominio(cid)
    api("POST", f"/accounts/{cid}/workers/scripts/{NOME_WORKER_PAGINAS}/subdomain", {"enabled": True})
    base = f"https://{NOME_WORKER_PAGINAS}.{sub}.workers.dev"
    with open(ARQ_PAGINAS, "w", encoding="utf-8") as f:
        json.dump({"inicio": base, "privacidade": base + "/privacidade", "termos": base + "/termos"},
                  f, ensure_ascii=False, indent=1)
    print(f"Páginas publicadas: {base}/privacidade e {base}/termos")
    return base


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "publicar":
        publicar()
    elif modo == "paginas":
        publicar_paginas()
    elif modo == "teste":
        # Cria um link de teste (não envia e-mail). Respostas com e-mail portalafricas@gmail.com são de teste.
        gravar_pagina("teste-washington", {"nome": "Washington", "assessoria": "Assessoria Teste Áfricas",
                                           "email": "portalafricas@gmail.com", "materia": "Matéria de teste do Áfricas", "artista": "Artista Teste",
                                           "link": "https://www.africas.com.br",
                                           "redes": ["instagram", "facebook", "threads", "youtube"]})
        print("Link de teste:", _dados()["endereco"] + "/?t=teste-washington")
    elif modo == "verificar":
        # Só leitura: confere a chave, a conta e o acesso ao KV e aos Workers. Não publica nada.
        st = api("GET", "/user/tokens/verify")["result"].get("status")
        print("Chave:", st)
        cid = conta()
        print("Conta encontrada: sim")
        kvs = api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"]
        print("KV acessível: sim,", len(kvs), "espaço(s):", ", ".join(n["title"] for n in kvs) or "nenhum ainda")
        ws = api("GET", f"/accounts/{cid}/workers/scripts")["result"]
        print("Workers acessível: sim,", len(ws), "robô(s):", ", ".join(w["id"] for w in ws) or "nenhum ainda")
        print("RESULTADO: chave da Cloudflare OK")
    elif modo == "respostas":
        # Só leitura: mostra respostas e fotos guardadas no KV (sem apagar).
        d = _dados(); base = f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}"
        for r in ler_respostas():
            print("RESPOSTA:", json.dumps(r, ensure_ascii=False))
        objs = (api("GET", f"/accounts/{d['conta']}/r2/buckets/{NOME_R2}/objects?per_page=1000").get("result") or [])
        for o in objs:
            print("R2:", o.get("key"), o.get("size"), "bytes")
        print("Total no R2:", len(objs), "arquivo(s)")
    elif modo == "paginas-kv":
        # Grava no KV as páginas pessoais listadas em assessorias/paginas-novas.json e esvazia a lista.
        arq = os.path.join(PASTA, "assessorias", "paginas-novas.json")
        for p in json.load(open(arq, encoding="utf-8")):
            gravar_pagina(p["token"], p["dados"]); print("Página:", _dados()["endereco"] + "/?t=" + p["token"])
    elif modo == "limpar-teste":
        # Apaga tudo do link de teste (respostas, fotos e vídeos). Só o token teste-washington.
        d = _dados(); base = f"/accounts/{d['conta']}/storage/kv/namespaces/{d['kv']}"
        for r in ler_respostas():
            if r.get("token") == "teste-washington":
                apagar_resposta(r["_chave"]); print("apagada resposta", r["_chave"])
        for pre in ("fotos/teste-washington/", "videos/teste-washington/"):
            objs = api("GET", f"/accounts/{d['conta']}/r2/buckets/{NOME_R2}/objects?prefix={urllib.parse.quote(pre)}&per_page=1000").get("result") or []
            for o in objs:
                api("DELETE", f"/accounts/{d['conta']}/r2/buckets/{NOME_R2}/objects/{urllib.parse.quote(o['key'])}")
                print("apagado", o["key"])
    elif modo == "audios":
        # Sobe os áudios explicativos (pasta audios_formulario/N.mp3) para o R2.
        d = _dados(); pasta = os.path.join(PASTA, "audios_formulario")
        for nome in sorted(os.listdir(pasta)):
            if nome.endswith(".mp3"):
                api("PUT", f"/accounts/{d['conta']}/r2/buckets/{NOME_R2}/objects/audios/{nome}",
                    open(os.path.join(pasta, nome), "rb").read(), {"Content-Type": "audio/mpeg"})
                print("Áudio no ar:", d["endereco"] + "/audio/" + nome)
