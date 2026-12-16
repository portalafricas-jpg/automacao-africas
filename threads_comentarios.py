"""Respostas aos comentários (respostas) nos posts do Áfricas Play no THREADS (@africasplay), 16/12/2026.

Mesmas regras aprovadas pelo Washington para o Instagram (comentarios.py):
  APP        -> resposta com o link da matéria e os links do app
  elogio     -> agradecimento curto, variado
  pergunta   -> resposta curta com base no texto da matéria (sem inventar)
  crítica    -> não responde; avisa o Washington por e-mail
  ofensa/spam-> esconde a resposta (o Threads permite) e avisa por e-mail
  resto      -> não faz nada
Roda dentro do comentarios.yml, no máximo a cada 10 minutos. Olha os posts dos últimos 3 dias.
Liga/desliga em threads-comentarios-config.json. Com RESPONDER=nao, só mostra o que faria.
Precisa da autorização com threads_read_replies e threads_manage_replies (feita em 16/12/2026).
"""
import json
import os
from datetime import datetime, timedelta, timezone

import comentarios as C   # classificar, avisar, pediu_app, lojas
import threads as T

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "threads-comentarios-config.json")
ARQ_ESTADO = os.path.join(PASTA, "cache", "threads-comentarios.json")
MINUTOS_ENTRE_RODADAS = 10
DIAS_OLHANDO = 3
LIMITE_POR_RODADA = 20
SECO = (os.environ.get("RESPONDER") or "sim").strip().lower() in ("nao", "não", "no")


def log(t):
    print(t, flush=True)


def ligado():
    return bool(T.ler_json(ARQ_CONFIG, {}).get("ligado"))


def ler_estado():
    e = T.ler_json(ARQ_ESTADO, {})
    corte = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    e["vistos"] = {k: v for k, v in (e.get("vistos") or {}).items() if v.get("em", "") >= corte}
    return e


def posts_recentes(tok, uid):
    corte = datetime.now(timezone.utc) - timedelta(days=DIAS_OLHANDO)
    r = T._get(f"{uid}/threads", {"fields": "id,text,permalink,timestamp,link_attachment_url",
                                  "since": int(corte.timestamp()), "limit": 50, "access_token": tok})
    return r.get("data", [])


def respostas(tok, pid):
    r = T._get(f"{pid}/replies", {"fields": "id,text,username,timestamp,hide_status,is_reply_owned_by_me",
                                  "limit": 50, "access_token": tok})
    return r.get("data", [])


def post_como_materia(p):
    link = p.get("link_attachment_url") or ""
    return {"titulo": (p.get("text") or "Post do Áfricas Play").split("\n")[0][:200],
            "link": link if "africas.com.br" in link else "",
            "ig_link": p.get("permalink", "")}


def resposta_app(post):
    partes = ["Aqui está! 📲"]
    if post.get("link"):
        partes.append(f"Matéria completa: {post['link']}")
    partes.append(f"Baixe o app Áfricas Play: Android {C.LOJA_ANDROID} · iPhone {C.LOJA_IPHONE}")
    return "\n".join(partes)


def responder(tok, uid, rid, texto, rotulo):
    if SECO:
        log(f"  [teste] responderia: {texto[:160]}")
        return
    criado = T._post(f"{uid}/threads", {"media_type": "TEXT", "text": texto[:T.LIMITE],
                                        "reply_to_id": rid, "access_token": tok})
    T._post(f"{uid}/threads_publish", {"creation_id": criado["id"], "access_token": tok})
    log(f"  {rotulo}: respondido")


def tratar(tok, uid, r, post, estado):
    texto = (r.get("text") or "").strip()
    autor = r.get("username") or "alguém"
    marca = lambda tipo: estado["vistos"].__setitem__(r["id"], {"tipo": tipo, "em": datetime.now(timezone.utc).isoformat()})
    if C.pediu_app(texto):
        responder(tok, uid, r["id"], resposta_app(post), "Comente APP")
        marca("app")
        return True
    if not C.CLAUDE_CHAVE:
        return False
    tipo, resposta = C.classificar({"username": autor, "text": texto}, post)
    log(f"Threads · {tipo}: @{autor}: {texto[:80]}")
    if tipo in ("elogio", "pergunta") and resposta:
        responder(tok, uid, r["id"], resposta, tipo)
    elif tipo == "critica" and not SECO:
        C.avisar(f"Crítica no Threads: @{autor}",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post['ig_link']}\n\n"
                 "O robô não respondeu. Responda você mesmo, se achar necessário.")
    elif tipo in ("ofensa", "spam") and not SECO:
        escondido = True
        try:
            T._post(f"{r['id']}/manage_reply", {"hide": "true", "access_token": tok})
        except Exception as e:
            escondido = False
            log(f"  não conseguiu esconder ({e})")
        C.avisar(f"Comentário {'escondido' if escondido else 'NÃO escondido'} no Threads ({tipo}): @{autor}",
                 f"Comentário: {texto}\n\nPost: {post['titulo']}\n{post['ig_link']}")
    marca(tipo)
    return True


def main():
    if not ligado() and not SECO:
        log("Respostas do Threads desligadas (threads-comentarios-config.json).")
        return
    estado = ler_estado()
    agora = datetime.now(timezone.utc)
    ultima = estado.get("ultima_rodada")
    if not SECO and ultima and agora - datetime.fromisoformat(ultima) < timedelta(minutes=MINUTOS_ENTRE_RODADAS - 1):
        log("Threads: rodada anterior há menos de 10 min; fica para a próxima.")
        return
    tok, uid = T._token()
    posts = posts_recentes(tok, uid)
    tratados = total = 0
    for p in posts:
        try:
            rs = respostas(tok, p["id"])
        except Exception as e:
            log(f"  respostas de {p['id']} não lidas ({e})")
            continue
        total += len(rs)
        post = post_como_materia(p)
        for r in rs:
            if tratados >= LIMITE_POR_RODADA:
                break
            if r.get("is_reply_owned_by_me") or (r.get("username") or "").lower() == "africasplay":
                continue
            if r["id"] in estado["vistos"] or (r.get("hide_status") or "").upper() == "HIDDEN":
                continue
            try:
                if tratar(tok, uid, r, post, estado):
                    tratados += 1
            except Exception as e:
                log(f"  comentário fica para a próxima rodada ({e})")
    log(f"Threads: {len(posts)} posts nos últimos {DIAS_OLHANDO} dias, {total} comentários no total")
    if not SECO:
        estado["ultima_rodada"] = agora.isoformat()
        os.makedirs(os.path.dirname(ARQ_ESTADO), exist_ok=True)
        T.gravar_json(ARQ_ESTADO, estado)
    log(f"Fim Threads: {tratados} comentários tratados{' (TESTE, nada publicado)' if SECO else ''}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # erro aqui nunca derruba o Instagram e o Facebook
        log(f"Threads: rodada falhou ({e})")
