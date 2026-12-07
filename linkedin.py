"""LinkedIn pessoal do Washington pela API oficial (app "Áfricas Play – Perfil").

Produtos do app: Share on LinkedIn (w_member_social) e
Sign In with LinkedIn using OpenID Connect (openid, profile).

Ações (python linkedin.py <acao>):
- trocar-codigo: troca o código da autorização (env CODIGO) pela chave de 60 dias,
  guardada trancada em estado/linkedin-chave.json (mesma tranca do Threads)
- conferir: confere se a chave funciona e quantos dias faltam
- publicar: publica um texto (env TEXTO) no perfil pessoal. Só usar depois do "sim"
  do Washington na prévia.

O segredo do app fica só no Secret LINKEDIN_CLIENT_SECRET do GitHub.
A chave dura 60 dias; antes de vencer, o Washington autoriza de novo (1 clique).
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import threads  # reaproveita a tranca (trancar/abrir/chave pública)

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CHAVE = os.path.join(PASTA, "estado", "linkedin-chave.json")
CLIENT_ID = "775d4mt83u5w5t"
REDIRECT = "https://aplicativo.africas.com.br/linkedin-retorno/"
ESCOPOS = "openid profile w_member_social"


def log(msg):
    print(msg, flush=True)


def link_autorizacao():
    q = urllib.parse.urlencode({
        "response_type": "code", "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT, "scope": ESCOPOS, "state": "africas",
    })
    return "https://www.linkedin.com/oauth/v2/authorization?" + q


def _req(url, dados=None, cab=None, metodo=None):
    cab = dict(cab or {})
    corpo = None
    if dados is not None:
        if isinstance(dados, dict) and cab.get("Content-Type") == "application/json":
            corpo = json.dumps(dados).encode()
        else:
            corpo = urllib.parse.urlencode(dados).encode()
            cab.setdefault("Content-Type", "application/x-www-form-urlencoded")
    r = urllib.request.Request(url, data=corpo, headers=cab, method=metodo)
    try:
        with urllib.request.urlopen(r, timeout=40) as resp:
            texto = resp.read().decode() or "{}"
            return resp.status, json.loads(texto), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, {"erro": e.read().decode()[:500]}, {}


def _ler():
    return threads.ler_json(ARQ_CHAVE, {})


def _token():
    d = _ler()
    if not d.get("token"):
        raise SystemExit("LinkedIn ainda não autorizado.")
    return threads.abrir(d["token"]), d


def trocar_codigo(codigo):
    segredo = os.environ.get("LINKEDIN_CLIENT_SECRET", "").strip()
    if not segredo:
        raise SystemExit("Falta o Secret LINKEDIN_CLIENT_SECRET no GitHub.")
    st, r, _ = _req("https://www.linkedin.com/oauth/v2/accessToken", {
        "grant_type": "authorization_code", "code": codigo.strip(),
        "client_id": CLIENT_ID, "client_secret": segredo, "redirect_uri": REDIRECT,
    })
    if st != 200 or "access_token" not in r:
        raise SystemExit(f"Troca falhou ({st}): {r}")
    tok = r["access_token"]
    st2, eu, _ = _req("https://api.linkedin.com/v2/userinfo",
                      cab={"Authorization": f"Bearer {tok}"})
    sub = eu.get("sub", "") if st2 == 200 else ""
    expira = datetime.now(timezone.utc) + timedelta(seconds=int(r.get("expires_in", 5184000)))
    pub = threads.chave_publica_b64()
    threads.gravar_json(ARQ_CHAVE, {
        "client_id": CLIENT_ID,
        "token": threads.trancar(tok, pub),
        "pessoa": f"urn:li:person:{sub}" if sub else "",
        "nome": eu.get("name", ""),
        "escopos": r.get("scope", ""),
        "expira": expira.strftime("%Y-%m-%d"),
    })
    log(f"LinkedIn autorizado: {eu.get('name', '(nome não lido)')} · vale até {expira:%d/%m/%Y}")


def conferir():
    tok, d = _token()
    st, eu, _ = _req("https://api.linkedin.com/v2/userinfo",
                     cab={"Authorization": f"Bearer {tok}"})
    if st != 200:
        raise SystemExit(f"Chave do LinkedIn não funcionou ({st}): {eu}")
    log(f"OK: {eu.get('name')} · {d.get('pessoa')} · vale até {d.get('expira')}")


def publicar(texto):
    tok, d = _token()
    if not d.get("pessoa"):
        raise SystemExit("Falta o identificador do perfil (autorizar de novo com openid).")
    st, r, cab = _req("https://api.linkedin.com/v2/ugcPosts", {
        "author": d["pessoa"], "lifecycleState": "PUBLISHED",
        "specificContent": {"com.linkedin.ugc.ShareContent": {
            "shareCommentary": {"text": texto}, "shareMediaCategory": "NONE"}},
        "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
    }, cab={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"})
    if st not in (200, 201):
        raise SystemExit(f"Publicação falhou ({st}): {r}")
    log(f"Publicado: {cab.get('x-restli-id') or r.get('id')}")


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if acao == "trocar-codigo":
        trocar_codigo(os.environ.get("CODIGO", ""))
    elif acao == "publicar":
        publicar(os.environ.get("TEXTO", ""))
    elif acao == "link":
        log(link_autorizacao())
    else:
        conferir()
