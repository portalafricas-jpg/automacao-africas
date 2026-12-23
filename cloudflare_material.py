"""Publica o Worker de envio de material da rua (cloudflare/material.js) no Cloudflare.

Uso: python cloudflare_material.py <nome-do-worker>
O nome tem um sufixo aleatório (material-<hex>) e não é gravado no repositório: só a página o conhece.
Usa o KV "material-africas" (fila de pedidos) e o balde R2 "africas-assessorias" (prefixo material/).
"""
import json
import os
import sys
import uuid

from cloudflare_publicar import api, balde, conta, subdominio

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CODIGO = os.path.join(PASTA, "cloudflare", "material.js")
NOME_KV = "material-africas"


def namespace_fila(cid):
    for ns in api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"]:
        if ns["title"] == NOME_KV:
            return ns["id"]
    return api("POST", f"/accounts/{cid}/storage/kv/namespaces", {"title": NOME_KV})["result"]["id"]


def publicar(nome):
    cid = conta()
    ns = namespace_fila(cid)
    r2 = balde(cid)
    codigo = open(ARQ_CODIGO, "rb").read()
    chave = (os.environ.get("MATERIAL_CHAVE") or "").strip()
    if len(chave) < 16:
        raise SystemExit("Falta o segredo MATERIAL_CHAVE (16 caracteres ou mais).")
    meta = {"main_module": "material.js", "compatibility_date": "2024-11-01",
            "bindings": [{"type": "kv_namespace", "name": "KV", "namespace_id": ns},
                         {"type": "r2_bucket", "name": "R2", "bucket_name": r2},
                         {"type": "secret_text", "name": "CHAVE", "text": chave}]}
    fronteira = "----material" + uuid.uuid4().hex
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode()
        + json.dumps(meta).encode() + b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"material.js\"; filename=\"material.js\"\r\n"
        f"Content-Type: application/javascript+module\r\n\r\n".encode() + codigo + b"\r\n",
        f"--{fronteira}--\r\n".encode(),
    ]
    api("PUT", f"/accounts/{cid}/workers/scripts/{nome}", b"".join(partes),
        {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = subdominio(cid)
    api("POST", f"/accounts/{cid}/workers/scripts/{nome}/subdomain", {"enabled": True})
    print(f"Worker publicado: https://{nome}.{sub}.workers.dev")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].startswith("material-"):
        raise SystemExit("Uso: python cloudflare_material.py material-<sufixo>")
    publicar(sys.argv[1])
