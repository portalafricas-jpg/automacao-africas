"""Página do Áfricas Play no LinkedIn pela API oficial (app "Áfricas Play – Página Oficial").

Produto do app: Community Management API (nível de testes, liberado em 16/12/2026).
Escopos usados: w_organization_social (publicar como a página), r_organization_social
(ler posts e reações da página) e rw_organization_admin (descobrir a página que o
Washington administra e ler os números).

Ações (python linkedin_pagina.py <acao>):
- link          : mostra o link de autorização (Washington clica 1 vez)
- trocar-codigo : troca o código da autorização (env CODIGO) pela chave de 60 dias,
                  guardada trancada em estado/linkedin-pagina-chave.json (mesma tranca do Threads),
                  e descobre a página da empresa (urn:li:organization:...)
- conferir      : confere se a chave funciona, a página e quantos dias faltam
- publicar      : publica um texto (env TEXTO) na página, com link opcional (env LINK).
                  Só usar depois do "sim" do Washington na prévia.

O segredo do app fica só no Secret LINKEDIN_PAGINA_CLIENT_SECRET do GitHub.
A chave dura 60 dias; antes de vencer, o Washington autoriza de novo (1 clique).
"""
import os
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone

import threads
from linkedin import _req, log

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CHAVE = os.path.join(PASTA, "estado", "linkedin-pagina-chave.json")
CLIENT_ID = "773lsmq7k5kktk"
REDIRECT = "https://aplicativo.africas.com.br/linkedin-retorno/"
ESCOPOS = "w_organization_social r_organization_social rw_organization_admin"
VERSAO = None  # descoberta na hora: a LinkedIn só aceita versões recentes (formato AAAAMM)


def _versoes():
    hoje = datetime.now(timezone.utc)
    a, m = hoje.year, hoje.month
    for _ in range(14):
        yield f"{a}{m:02d}"
        m -= 1
        if m == 0:
            a, m = a - 1, 12


def link_autorizacao():
    q = urllib.parse.urlencode({
        "response_type": "code", "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT, "scope": ESCOPOS, "state": "africas-pagina",
    })
    return "https://www.linkedin.com/oauth/v2/authorization?" + q


def _cab(tok, json_=False):
    c = {"Authorization": f"Bearer {tok}", "LinkedIn-Version": VERSAO or "202601",
         "X-Restli-Protocol-Version": "2.0.0"}
    if json_:
        c["Content-Type"] = "application/json"
    return c


def _achar_versao(tok):
    global VERSAO
    for v in _versoes():
        VERSAO = v
        st, r, _ = _req("https://api.linkedin.com/rest/organizationAcls?q=roleAssignee"
                        "&role=ADMINISTRATOR&state=APPROVED", cab=_cab(tok))
        if not (st == 426 or "NONEXISTENT_VERSION" in str(r)):
            log(f"Versão da API: {v}")
            return v
    raise SystemExit("Nenhuma versão da API da LinkedIn aceita.")


def _paginas(tok):
    if not VERSAO:
        _achar_versao(tok)
    st, r, _ = _req("https://api.linkedin.com/rest/organizationAcls?q=roleAssignee&state=APPROVED",
                    cab=_cab(tok))
    if st != 200:
        raise SystemExit(f"Não consegui ler as páginas que você administra ({st}): {r}")
    log(f"Papéis nas páginas: {[(e.get('organization'), e.get('role')) for e in r.get('elements', [])]}")
    lista = []
    vistos = set()
    for el in r.get("elements", []):
        if el.get("organization") in vistos:
            continue
        vistos.add(el.get("organization"))
        org = el.get("organization") or el.get("organizationTarget") or ""
        oid = org.rsplit(":", 1)[-1]
        st2, o, _ = _req(f"https://api.linkedin.com/rest/organizations/{oid}", cab=_cab(tok))
        nome = (o.get("localizedName") or o.get("vanityName") or "") if st2 == 200 else ""
        lista.append({"urn": org, "nome": nome})
    return lista


def trocar_codigo(codigo):
    segredo = os.environ.get("LINKEDIN_PAGINA_CLIENT_SECRET", "").strip()
    if not segredo:
        raise SystemExit("Falta o Secret LINKEDIN_PAGINA_CLIENT_SECRET no GitHub.")
    st, r, _ = _req("https://www.linkedin.com/oauth/v2/accessToken", {
        "grant_type": "authorization_code", "code": codigo.strip(),
        "client_id": CLIENT_ID, "client_secret": segredo, "redirect_uri": REDIRECT,
    })
    if st != 200 or "access_token" not in r:
        raise SystemExit(f"Troca falhou ({st}): {r}")
    tok = r["access_token"]
    expira0 = datetime.now(timezone.utc) + timedelta(seconds=int(r.get("expires_in", 5184000)))
    threads.gravar_json(ARQ_CHAVE, {"client_id": CLIENT_ID, "token": threads.trancar(tok, threads.chave_publica_b64()),
                                    "escopos": r.get("scope", ""), "expira": expira0.strftime("%Y-%m-%d")})
    paginas = _paginas(tok)
    escolhida = next((p for p in paginas if "frica" in p["nome"].lower()), paginas[0] if paginas else {})
    expira = datetime.now(timezone.utc) + timedelta(seconds=int(r.get("expires_in", 5184000)))
    threads.gravar_json(ARQ_CHAVE, {
        "client_id": CLIENT_ID,
        "token": threads.trancar(tok, threads.chave_publica_b64()),
        "pagina": escolhida.get("urn", ""),
        "nome_pagina": escolhida.get("nome", ""),
        "paginas_administradas": paginas,
        "escopos": r.get("scope", ""),
        "expira": expira.strftime("%Y-%m-%d"),
        "versao_api": VERSAO,
    })
    log(f"Página autorizada: {escolhida.get('nome') or '(sem nome)'} {escolhida.get('urn', '')} · vale até {expira:%d/%m/%Y}")
    log(f"Páginas que você administra: {[p['nome'] for p in paginas]}")


def _token():
    global VERSAO
    d = threads.ler_json(ARQ_CHAVE, {})
    if not d.get("token"):
        raise SystemExit("Página do LinkedIn ainda não autorizada.")
    VERSAO = d.get("versao_api") or VERSAO
    return threads.abrir(d["token"]), d


def conferir():
    tok, d = _token()
    paginas = _paginas(tok)
    log(f"OK: {d.get('nome_pagina')} · {d.get('pagina')} · vale até {d.get('expira')} · administra {len(paginas)} página(s)")


def publicar(texto, link=""):
    tok, d = _token()
    if not d.get("pagina"):
        raise SystemExit("Falta a página (autorizar de novo).")
    post = {"author": d["pagina"], "commentary": texto, "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                             "thirdPartyDistributionChannels": []},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    if link:
        post["content"] = {"article": {"source": link, "title": texto.split("\n")[0][:200]}}
    st, r, cab = _req("https://api.linkedin.com/rest/posts", post, cab=_cab(tok, True))
    if st not in (200, 201):
        raise SystemExit(f"Publicação falhou ({st}): {r}")
    log(f"Publicado na página: {cab.get('x-restli-id') or cab.get('X-RestLi-Id') or r}")


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if acao == "trocar-codigo":
        trocar_codigo(os.environ.get("CODIGO", ""))
    elif acao == "publicar":
        publicar(os.environ.get("TEXTO", ""), os.environ.get("LINK", ""))
    elif acao == "link":
        log(link_autorizacao())
    else:
        conferir()
