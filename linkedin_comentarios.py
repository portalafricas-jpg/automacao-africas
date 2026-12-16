"""Respostas aos comentários da PÁGINA do Áfricas Play no LinkedIn (16/12/2026).

Mesmas regras aprovadas pelo Washington para o Instagram e o Facebook:
  APP        -> resposta no comentário com o link da matéria e os links do app
  elogio     -> agradecimento curto, variado
  pergunta   -> resposta curta com base no texto da matéria (sem inventar)
  crítica    -> não responde; avisa o Washington por e-mail
  ofensa/spam-> NÃO apaga nada sozinho (no LinkedIn não dá para esconder); só avisa por e-mail
  resto      -> não faz nada
Roda dentro do comentarios.yml, mas só a cada 15 minutos (limite de chamadas da LinkedIn no
nível de testes). Gasta 2 chamadas por rodada; só lê os comentários do post que ganhou comentário novo.
Liga/desliga em linkedin-comentarios-config.json. Com RESPONDER=nao, só mostra o que faria.
"""
import json
import os
import re
import urllib.parse
from datetime import datetime, timedelta, timezone

import comentarios as C   # classificar, avisar, pediu_app, lojas
import linkedin_pagina as L
import threads
from linkedin import _req

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "linkedin-comentarios-config.json")
ARQ_ESTADO = os.path.join(PASTA, "cache", "linkedin-comentarios.json")
MINUTOS_ENTRE_RODADAS = 15
DIAS_OLHANDO = 3
LIMITE_POR_RODADA = 15
SECO = (os.environ.get("RESPONDER") or "sim").strip().lower() in ("nao", "não", "no")


def log(t):
    print(t, flush=True)


def ligado():
    try:
        return bool(json.load(open(ARQ_CONFIG, encoding="utf-8")).get("ligado"))
    except Exception:
        return False


def q(urn):
    return urllib.parse.quote(urn, safe="")


def ler_estado():
    e = threads.ler_json(ARQ_ESTADO, {})
    corte = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    e["vistos"] = {k: v for k, v in (e.get("vistos") or {}).items() if v.get("em", "") >= corte}
    e.setdefault("contagem", {})
    return e


def gravar_estado(e):
    os.makedirs(os.path.dirname(ARQ_ESTADO), exist_ok=True)
    threads.gravar_json(ARQ_ESTADO, e)


def posts_recentes(tok, org):
    st, r, _ = _req(f"https://api.linkedin.com/rest/posts?author={q(org)}&q=author&count=20&sortBy=LAST_MODIFIED",
                    cab=L._cab(tok))
    if st != 200:
        raise RuntimeError(f"não leu os posts da página ({st}): {str(r)[:200]}")
    corte = (datetime.now(timezone.utc) - timedelta(days=DIAS_OLHANDO)).timestamp() * 1000
    return [p for p in r.get("elements", []) if (p.get("createdAt") or 0) >= corte and p.get("id")]


def contagens(tok, urns):
    """Quantos comentários cada post tem, numa chamada só (socialActions em lote).
    Se a LinkedIn recusar o lote, devolve None e o robô lê post a post."""
    if not urns:
        return {}
    lista = ",".join(q(u) for u in urns)
    st, r, _ = _req(f"https://api.linkedin.com/rest/socialActions?ids=List({lista})", cab=L._cab(tok))
    if st != 200:
        log(f"  contagem em lote recusada ({st}); lendo post a post")
        return None
    saida = {}
    for urn, m in (r.get("results") or {}).items():
        s = m.get("commentsSummary") or {}
        saida[urllib.parse.unquote(urn)] = s.get("aggregatedTotalComments") or s.get("totalFirstLevelComments") or 0
    return saida


def comentarios_do_post(tok, urn):
    st, r, _ = _req(f"https://api.linkedin.com/rest/socialActions/{q(urn)}/comments?count=50", cab=L._cab(tok))
    if st != 200:
        raise RuntimeError(f"não leu os comentários ({st}): {str(r)[:200]}")
    return r.get("elements", [])


def post_como_materia(p):
    texto = p.get("commentary") or ""
    links = re.findall(r"https?://(?:www\.)?africas\.com\.br/\S+", texto)
    artigo = ((p.get("content") or {}).get("article") or {}).get("source", "")
    link = (links[0].rstrip(".,)") if links else "") or (artigo if "africas.com.br" in artigo else "")
    return {"titulo": (texto.split("\n")[0] or "Post do Áfricas Play")[:200], "link": link,
            "ig_link": f"https://www.linkedin.com/feed/update/{p['id']}/"}


def resposta_app(post):
    partes = ["Aqui está! 📲"]
    if post.get("link"):
        partes.append(f"Matéria completa: {post['link']}")
    partes.append(f"Baixe o app Áfricas Play: Android {C.LOJA_ANDROID} · iPhone {C.LOJA_IPHONE}")
    return "\n".join(partes)


def responder(tok, org, post_urn, comentario, texto, rotulo):
    if SECO:
        log(f"  [teste] responderia: {texto[:160]}")
        return
    pai = comentario.get("commentUrn") or comentario.get("$URN") or ""
    corpo = {"actor": org, "object": comentario.get("object") or post_urn,
             "message": {"text": texto}, "parentComment": pai}
    st, r, _ = _req(f"https://api.linkedin.com/rest/socialActions/{q(pai)}/comments", corpo,
                    cab=L._cab(tok, True))
    if st not in (200, 201):
        raise RuntimeError(f"resposta recusada ({st}): {str(r)[:200]}")
    log(f"  {rotulo}: respondido")


def tratar(tok, org, post_urn, c, post, estado):
    texto = ((c.get("message") or {}).get("text") or "").strip()
    cid = c.get("commentUrn") or c.get("$URN") or str(c.get("id"))
    marca = lambda tipo: estado["vistos"].__setitem__(cid, {"tipo": tipo, "em": datetime.now(timezone.utc).isoformat()})
    if C.pediu_app(texto):
        responder(tok, org, post_urn, c, resposta_app(post), "Comente APP")
        marca("app")
        return True
    if not C.CLAUDE_CHAVE:
        return False
    tipo, resposta = C.classificar({"username": "leitor do LinkedIn", "text": texto}, post)
    log(f"LinkedIn · {tipo}: {texto[:80]}")
    if tipo in ("elogio", "pergunta") and resposta:
        responder(tok, org, post_urn, c, resposta, tipo)
    elif tipo == "critica" and not SECO:
        C.avisar("Crítica no LinkedIn da página do Áfricas",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post['ig_link']}\n\n"
                 "O robô não respondeu. Responda você mesmo, se achar necessário.")
    elif tipo in ("ofensa", "spam") and not SECO:
        C.avisar(f"Comentário de {tipo} no LinkedIn da página do Áfricas (NÃO apagado)",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post['ig_link']}\n\n"
                 "O robô não apaga nada sozinho. Se quiser, apague pelo LinkedIn.")
    marca(tipo)
    return True


def main():
    if not ligado() and not SECO:
        log("Respostas do LinkedIn desligadas (linkedin-comentarios-config.json).")
        return
    estado = ler_estado()
    agora = datetime.now(timezone.utc)
    ultima = estado.get("ultima_rodada")
    if not SECO and ultima and agora - datetime.fromisoformat(ultima) < timedelta(minutes=MINUTOS_ENTRE_RODADAS - 1):
        log("LinkedIn: rodada anterior há menos de 15 min; fica para a próxima.")
        return
    tok, d = L._token()
    org = d.get("pagina")
    if not L.VERSAO:
        L._achar_versao(tok)
    posts = posts_recentes(tok, org)
    cont = contagens(tok, [p["id"] for p in posts])
    if cont is not None:
        log(f"LinkedIn (página): {len(posts)} posts nos últimos {DIAS_OLHANDO} dias, "
            f"{sum(cont.values())} comentários no total")
    else:
        log(f"LinkedIn (página): {len(posts)} posts nos últimos {DIAS_OLHANDO} dias")
    tratados = 0
    for p in posts:
        if cont is not None:
            n = cont.get(p["id"], 0)
            if not n or (n == estado["contagem"].get(p["id"]) and not SECO):
                continue
        try:
            coms = comentarios_do_post(tok, p["id"])
        except RuntimeError as e:
            log(f"  {e}")
            continue
        if cont is None:
            n = len(coms)
            log(f"  {post_como_materia(p)['titulo'][:60]}: {n} comentários")
        post = post_como_materia(p)
        completo = True
        for c in coms:
            if tratados >= LIMITE_POR_RODADA:
                completo = False
                break
            cid = c.get("commentUrn") or c.get("$URN") or str(c.get("id"))
            if c.get("actor") == org or cid in estado["vistos"] or c.get("parentComment"):
                continue
            try:
                if tratar(tok, org, p["id"], c, post, estado):
                    tratados += 1
            except Exception as e:
                completo = False
                log(f"  comentário fica para a próxima rodada ({e})")
        if completo:
            estado["contagem"][p["id"]] = n
    if not SECO:
        estado["ultima_rodada"] = agora.isoformat()
        gravar_estado(estado)
    log(f"Fim LinkedIn: {tratados} comentários tratados{' (TESTE, nada publicado)' if SECO else ''}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # erro aqui nunca derruba o Instagram e o Facebook
        log(f"LinkedIn: rodada falhou ({e})")
