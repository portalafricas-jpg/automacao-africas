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
# 16/12/2026 (Washington: "tudo de uma vez e não voltar mais"): todos os escopos que o app oferece,
# inclusive os de comentários da página (*_feed), seguidores e os do perfil pessoal.
ESCOPOS = ("w_organization_social r_organization_social rw_organization_admin "
           "r_organization_social_feed w_organization_social_feed r_organization_followers "
           "r_member_postAnalytics r_member_profileAnalytics w_member_social w_member_social_feed "
           "r_basicprofile r_1st_connections_size")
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
    post = {"author": d["pagina"], "commentary": escapar(texto), "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                             "thirdPartyDistributionChannels": []},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    if link:
        post["content"] = {"article": {"source": link, "title": texto.split("\n")[0][:200]}}
    st, r, cab = _req("https://api.linkedin.com/rest/posts", post, cab=_cab(tok, True))
    if st not in (200, 201):
        raise SystemExit(f"Publicação falhou ({st}): {r}")
    log(f"Publicado na página: {cab.get('x-restli-id') or cab.get('X-RestLi-Id') or r}")


# ------------------------------------------------ fluxo automático (16/12/2026)
# Decisão do Washington: a página do LinkedIn recebe as matérias (imagem + texto + link) e os Reels.
ARQ_CONFIG = os.path.join(PASTA, "linkedin-pagina-config.json")


def ligado():
    return bool(threads.ler_json(ARQ_CONFIG, {}).get("ligado"))


def _subir(tok, org, tipo, conteudo):
    """Sobe imagem ou vídeo para a LinkedIn e devolve o urn (urn:li:image:... ou urn:li:video:...)."""
    import time
    import requests
    cab = {**_cab(tok, True)}
    if tipo == "imagem":
        r = requests.post("https://api.linkedin.com/rest/images?action=initializeUpload", headers=cab,
                          json={"initializeUploadRequest": {"owner": org}}, timeout=60).json()["value"]
        p = requests.put(r["uploadUrl"], data=conteudo, headers={"Authorization": f"Bearer {tok}"}, timeout=120)
        if p.status_code >= 300:
            raise RuntimeError(f"imagem não subiu ({p.status_code})")
        return r["image"]
    r = requests.post("https://api.linkedin.com/rest/videos?action=initializeUpload", headers=cab,
                      json={"initializeUploadRequest": {"owner": org, "fileSizeBytes": len(conteudo),
                                                        "uploadCaptions": False, "uploadThumbnail": False}},
                      timeout=60).json()["value"]
    partes = []
    for ins in r["uploadInstructions"]:
        p = requests.put(ins["uploadUrl"], data=conteudo[ins["firstByte"]:ins["lastByte"] + 1],
                         headers={"Content-Type": "application/octet-stream"}, timeout=300)
        if p.status_code >= 300:
            raise RuntimeError(f"vídeo não subiu ({p.status_code})")
        partes.append(p.headers.get("etag") or p.headers.get("ETag"))
    f = requests.post("https://api.linkedin.com/rest/videos?action=finalizeUpload", headers=cab,
                      json={"finalizeUploadRequest": {"video": r["video"], "uploadToken": r.get("uploadToken", ""),
                                                      "uploadedPartIds": partes}}, timeout=60)
    if f.status_code >= 300:
        raise RuntimeError(f"vídeo não fechou ({f.status_code}): {f.text[:200]}")
    for _ in range(36):  # espera a LinkedIn processar (até 3 min)
        st = requests.get("https://api.linkedin.com/rest/videos/" + urllib.parse.quote(r["video"]),
                          headers=_cab(tok), timeout=60).json().get("status")
        if st == "AVAILABLE":
            break
        if st == "PROCESSING_FAILED":
            raise RuntimeError("a LinkedIn não conseguiu processar o vídeo")
        time.sleep(5)
    return r["video"]


def escapar(texto):
    """A LinkedIn lê o texto do post em "little text": ( ) [ ] { } < > @ # * _ ~ | \\ precisam de barra,
    senão ela corta o texto no primeiro desses sinais (foi o que cortou o post de teste em 16/12)."""
    import re
    partes = re.split(r"(https?://\S+)", texto or "")  # links ficam como estão
    return "".join(p if p.startswith("http") else re.sub(r"([\\|{}@\[\]()<>#*_~])", r"\\\1", p) for p in partes)


def publicar_midia(texto, tipo, conteudo, titulo=""):
    tok, d = _token()
    if not VERSAO:
        _achar_versao(tok)
    urn = _subir(tok, d["pagina"], tipo, conteudo)
    post = {"author": d["pagina"], "commentary": escapar(texto), "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [],
                             "thirdPartyDistributionChannels": []},
            "content": {"media": {"id": urn, **({"title": titulo[:200]} if titulo else {})}},
            "lifecycleState": "PUBLISHED", "isReshareDisabledByAuthor": False}
    st, r, cab = _req("https://api.linkedin.com/rest/posts", post, cab=_cab(tok, True))
    if st not in (200, 201):
        raise SystemExit(f"Publicação falhou ({st}): {r}")
    pid = cab.get("x-restli-id") or cab.get("X-RestLi-Id") or ""
    log(f"  LinkedIn (página): publicado {pid}")
    return pid


def texto_materia(item, textos=None):
    resumo = (item.get("resumo") or (textos or {}).get("frase_destaque") or "").strip()
    if len(resumo) > 500:
        resumo = resumo[:500].rsplit(" ", 1)[0] + "…"
    partes = [item.get("titulo", "").strip(), resumo, f"Leia a matéria completa no Áfricas Play: {item.get('link', '')}"]
    return "\n\n".join(p for p in partes if p)


# Regra do LinkedIn (16/12/2026, aprovada pelo Washington, padrão de veículos de mídia):
# - até 3 matérias por dia útil e 1 por dia no fim de semana, as primeiras do dia que tenham perfil de LinkedIn
#   (Radar/política, Protagonistas, ou assunto de trabalho, economia, empreendedorismo, educação, tecnologia);
#   Cultura e Ancestralidade só entram se o assunto tiver esse perfil;
# - 1 Reels por dia: o Resumo da noite (o primeiro Reels depois das 18h).
ARQ_REGISTRO = os.path.join(PASTA, "estado", "linkedin-pagina-registro.json")
LIMITE_UTIL, LIMITE_FDS = 3, 1
CATEGORIAS_LINKEDIN = {"radar", "protagonistas", "politica", "política"}
PALAVRAS_LINKEDIN = ("trabalh", "empreg", "salári", "renda", "econom", "empreend", "negócio", "empresa", "mercado",
                     "educa", "universidad", "escola", "cota", "carreira", "polític", "lei ", "governo", "stf",
                     "startup", "tecnolog", "inova", "jornada", "6x1", "investiment", "crédito", "diversidade")


def _hoje_sp():
    return datetime.now(timezone(timedelta(hours=-3)))


def _registro():
    r = threads.ler_json(ARQ_REGISTRO, {})
    dia = _hoje_sp().strftime("%Y-%m-%d")
    if r.get("dia") != dia:
        r = {"dia": dia, "materias": [], "reels": []}
    return r


def tem_perfil(item):
    if item.get("prioridade") == "breaking":
        return True
    if (item.get("categoria") or "").strip().lower() in CATEGORIAS_LINKEDIN:
        return True
    texto = f" {item.get('titulo', '')} {item.get('resumo', '')} ".lower()
    return any(p in texto for p in PALAVRAS_LINKEDIN)


def publicar_materia(item, textos, capa_jpeg):
    """Chamado pelo robô das redes depois do carrossel. Só age se estiver ligado e dentro da regra."""
    if not ligado():
        return None
    reg = _registro()
    limite = LIMITE_FDS if _hoje_sp().weekday() >= 5 else LIMITE_UTIL
    if len(reg["materias"]) >= limite:
        log(f"  LinkedIn (página): limite do dia atingido ({limite}); matéria fica de fora.")
        return None
    if not tem_perfil(item):
        log("  LinkedIn (página): matéria sem perfil de LinkedIn; fica de fora.")
        return None
    pid = publicar_midia(texto_materia(item, textos), "imagem", capa_jpeg, item.get("titulo", ""))
    reg["materias"].append({"titulo": item.get("titulo", ""), "post": pid})
    threads.gravar_json(ARQ_REGISTRO, reg)
    return pid


def publicar_reels(caminho, texto):
    """Chamado pelo robô de vídeo depois do Reels no Facebook. Só o Resumo da noite (1 por dia)."""
    if not ligado():
        return None
    reg = _registro()
    if _hoje_sp().hour < 18 or reg["reels"]:
        return None
    with open(caminho, "rb") as f:
        pid = publicar_midia(texto, "video", f.read())
    reg["reels"].append(pid)
    threads.gravar_json(ARQ_REGISTRO, reg)
    return pid


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if acao == "trocar-codigo":
        trocar_codigo(os.environ.get("CODIGO", ""))
    elif acao == "publicar":
        publicar(os.environ.get("TEXTO", ""), os.environ.get("LINK", ""))
    elif acao == "link":
        log(link_autorizacao())
    elif acao == "apagar":
        tok, d = _token()
        if not VERSAO:
            _achar_versao(tok)
        urn = os.environ.get("POST_URN", "").strip()
        if not urn.startswith("urn:li:"):
            raise SystemExit("Falta o identificador do post (POST_URN).")
        st, r, _ = _req("https://api.linkedin.com/rest/posts/" + urllib.parse.quote(urn, safe=""),
                        cab=_cab(tok), metodo="DELETE")
        if st not in (200, 204):
            raise SystemExit(f"Não apagou ({st}): {r}")
        log(f"Post apagado: {urn}")
    elif acao == "teste-materia":
        import json as _j
        posts = threads.ler_json(os.path.join(PASTA, "estado", "posts-redes.json"), [])
        p = next(x for x in reversed(posts) if x.get("titulo") and x.get("link") and x.get("tipo") != "reels")
        import requests as _r
        capa = _r.get(p["foto"], timeout=60).content if p.get("foto") else None
        txt = texto_materia(p)
        log("TEXTO:\n" + txt)
        if os.environ.get("PUBLICAR") == "sim":
            publicar_midia(txt, "imagem", capa, p["titulo"]) if capa else publicar(txt, p["link"])
    else:
        conferir()
