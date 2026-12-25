"""Respostas aos comentários no FACEBOOK do Áfricas Play e da Pensar Africanamente (16/12/2026).

Mesmas regras aprovadas pelo Washington para o Instagram (comentarios.py, 23/11/2026):
  APP        -> resposta no comentário com o link da matéria e os links do app (no Facebook não há direct)
  elogio     -> agradecimento curto, variado
  pergunta   -> resposta curta com base no texto da matéria (sem inventar)
  crítica    -> não responde; avisa o Washington por e-mail
  ofensa/spam-> esconde o comentário e avisa por e-mail
  resto      -> não faz nada
Liga/desliga em comentarios-fb-config.json. Com RESPONDER=nao, só mostra o que faria (teste).
"""
import json
import os
import re
import time
from datetime import datetime, timedelta, timezone

import requests

import comentarios as C   # classificar, avisar, pediu_app, vistos, lojas

API = "https://graph.facebook.com/v21.0/"
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "comentarios-fb-config.json")
ARQ_VISTOS = os.path.join(PASTA, "cache", "comentarios-fb-vistos.json")
HORAS_OLHANDO = 72
LIMITE_POR_RODADA = 40
SECO = (os.environ.get("RESPONDER") or "sim").strip().lower() in ("nao", "não", "no")


def log(t):
    print(t, flush=True)


def ligado():
    try:
        return bool(json.load(open(ARQ_CONFIG, encoding="utf-8")).get("ligado"))
    except Exception:
        return False


def fb(metodo, caminho, token, dados=None):
    url = API + caminho
    if metodo == "GET":
        r = requests.get(url, params={**(dados or {}), "access_token": token}, timeout=40)
    else:
        r = requests.post(url, data={**(dados or {}), "access_token": token}, timeout=40)
    corpo = r.json()
    if "error" in corpo:
        e = corpo["error"]
        raise RuntimeError(f"{e.get('message', 'erro')} (código {e.get('code')})")
    return corpo


def chave_da_pagina(pid):
    """Tira a chave da página na hora, pela META_USER_TOKEN (16/12/2026: só ela tem
    pages_read_user_content e pages_manage_engagement). Sem ela, usa a META_PAGE_TOKEN."""
    usuario = (os.environ.get("META_USER_TOKEN") or "").strip()
    if usuario and pid:
        try:
            r = fb("GET", pid, usuario, {"fields": "access_token"})
            if r.get("access_token"):
                return r["access_token"]
        except RuntimeError as e:
            log(f"chave da página {pid} pela META_USER_TOKEN falhou ({e}); usando META_PAGE_TOKEN")
    return (os.environ.get("META_PAGE_TOKEN") or "").strip()


def paginas():
    lista = []
    pid = (os.environ.get("FB_PAGE_ID") or "").strip()
    tok = chave_da_pagina(pid)
    if tok and pid:
        lista.append(("Áfricas Play", pid, tok))
    try:
        import espelho
        lista += espelho.paginas()
    except Exception as e:
        log(f"Páginas-espelho fora desta rodada: {e}")
    return lista


def post_como_materia(p):
    msg = p.get("message") or ""
    links = re.findall(r"https?://(?:www\.)?africas\.com\.br/\S+", msg)
    return {"titulo": (msg.split("\n")[0] or "Post do Áfricas Play")[:200],
            "link": links[0].rstrip(".,)") if links else "",
            "ig_link": p.get("permalink_url", "")}


def resposta_app(post):
    partes = ["Aqui está! 📲"]
    if post.get("link"):
        partes.append(f"Matéria completa: {post['link']}")
    partes.append(f"Baixe o app Áfricas Play: Android {C.LOJA_ANDROID} · iPhone {C.LOJA_IPHONE}")
    return "\n".join(partes)


def responder(cid, texto, token, rotulo):
    if SECO:
        log(f"  [teste] responderia: {texto[:160]}")
        return
    fb("POST", f"{cid}/comments", token, {"message": texto})
    log(f"  {rotulo}: respondido")


def tratar(c, post, nome, token, vistos):
    autor = (c.get("from") or {}).get("name", "alguém")
    texto = c.get("message", "")
    if C.pediu_app(texto):
        responder(c["id"], resposta_app(post), token, "Comente APP")
        vistos[c["id"]] = {"tipo": "app", "em": datetime.now(timezone.utc).isoformat()}
        return True
    if not C.CLAUDE_CHAVE:
        return False
    tipo, resposta = C.classificar({"username": autor, "text": texto}, post)
    vistos[c["id"]] = {"tipo": tipo, "em": datetime.now(timezone.utc).isoformat()}
    log(f"{nome} · {tipo}: {autor}: {texto[:80]}")
    if tipo in ("elogio", "pergunta", "outro") and resposta:      # "outro" só traz resposta no Araraquara News (25/12/2026)
        responder(c["id"], resposta, token, tipo)
        # 25/12/2026: quem agradece ou elogia também recebe no direct os botões Ler a matéria / Baixar o app
        if tipo == "elogio" and not post.get("venda") and not C.e_falecimento(post) and not SECO:
            try:
                msg, _ = C.mensagem_direct(post)
                r = requests.post(API + "me/messages", params={"access_token": token},
                                  json={"recipient": {"comment_id": c["id"]}, "message": msg}, timeout=40).json()
                if "error" in r:
                    raise RuntimeError(r["error"].get("message", "erro"))
                log(f"  direct com botões para {autor} (Facebook): enviado")
            except Exception as e:
                log(f"  direct com botões para {autor} (Facebook) falhou ({str(e)[:120]})")
    elif tipo == "critica" and not SECO:
        C.avisar(f"Crítica no Facebook ({nome}): {autor}",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post.get('ig_link', '')}\n\n"
                 "O robô não respondeu. Responda você mesmo, se achar necessário.")
    elif tipo in ("ofensa", "spam") and not SECO:
        escondido = True
        try:
            fb("POST", c["id"], token, {"is_hidden": "true"})
        except RuntimeError as e:
            escondido = False
            log(f"  não conseguiu esconder ({e})")
        C.avisar(f"Comentário {'escondido' if escondido else 'NÃO escondido'} no Facebook ({nome}, {tipo}): {autor}",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post.get('ig_link', '')}")
    return True


def ler_vistos():
    try:
        vistos = json.load(open(ARQ_VISTOS, encoding="utf-8"))
    except Exception:
        vistos = {}
    corte = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    return {k: v for k, v in vistos.items() if v.get("em", "") >= corte}


def main():
    if not ligado() and not SECO:
        log("Respostas do Facebook desligadas (comentarios-fb-config.json).")
        return
    vistos = ler_vistos()
    desde = int((datetime.now(timezone.utc) - timedelta(hours=HORAS_OLHANDO)).timestamp())
    tratados = claude = 0
    for nome, pid, token in paginas():
        try:
            posts = fb("GET", f"{pid}/posts", token, {"since": desde, "limit": 50,
                                                      "fields": "id,message,permalink_url,comments.summary(true).limit(0)"}).get("data", [])
        except RuntimeError as e:
            log(f"{nome}: não leu os posts ({e})")
            continue
        total = sum(((p.get("comments") or {}).get("summary") or {}).get("total_count", 0) for p in posts)
        log(f"{nome}: {len(posts)} posts nos últimos 3 dias, {total} comentários no total")
        for p in posts:
            if not ((p.get("comments") or {}).get("summary") or {}).get("total_count"):
                continue
            try:
                coms = fb("GET", f"{p['id']}/comments", token, {
                    "filter": "toplevel", "limit": 50,
                    "fields": "id,message,from{id,name},is_hidden,comments.limit(25){from{id}}"}).get("data", [])
            except RuntimeError as e:
                log(f"  comentários de {p['id']} não lidos ({e})")
                continue
            post = post_como_materia(p)
            for c in coms:
                if tratados >= LIMITE_POR_RODADA or claude >= C.LIMITE_CLAUDE:
                    break
                de = (c.get("from") or {}).get("id")
                if de == pid or c.get("is_hidden") or c["id"] in vistos:
                    continue
                if any((r.get("from") or {}).get("id") == pid for r in (c.get("comments") or {}).get("data", [])):
                    continue
                try:
                    if tratar(c, post, nome, token, vistos):
                        tratados += 1
                        claude += 0 if C.pediu_app(c.get("message", "")) else 1
                except Exception as e:
                    log(f"  comentário fica para a próxima rodada ({e})")
                time.sleep(1)
    if not SECO:
        os.makedirs(os.path.dirname(ARQ_VISTOS), exist_ok=True)
        json.dump(vistos, open(ARQ_VISTOS, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"Fim: {tratados} comentários tratados{' (TESTE, nada publicado)' if SECO else ''}.")


if __name__ == "__main__":
    import regras_app_africas
    C.INSTRUCAO += regras_app_africas.REGRAS_AFRICAS
    main()
