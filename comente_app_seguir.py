"""Comente APP em dois passos (pedido do Washington, 21 e 22/12/2026), nos perfis do Áfricas e do Araraquara News.

1) A pessoa comenta APP e recebe uma mensagem com o botão "Quero o link".
2) Ela toca. Só aí a Meta deixa ver se ela segue o perfil (is_user_follow_business):
   - segue: recebe o link da matéria;
   - não segue: recebe o convite e o botão "Já segui"; quando confirma, o robô confere de novo e manda o link.
Se a Meta não responder se a pessoa segue, o link vai mesmo assim (ninguém fica sem resposta por defeito nosso).
Falecimento: link direto, sem exigir seguir e sem emoji (campo falecimento_direto em comente-app-seguir.json).
Os pedidos em andamento ficam no cache do GitHub (nunca no repositório, que é público)."""
import json, os, random, re, time
from datetime import datetime, timedelta, timezone

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CONFIG = os.path.join(PASTA, "comente-app-seguir.json")
FALECIMENTO = re.compile(r"falec|vel[oó]rio|sepultament|nota de pesar|enterro|luto|óbito|obito|\bmorre", re.I)
HORAS_JANELA = 23      # a Meta só permite responder até 24 h depois da mensagem da pessoa
MAX_CONVITES = 3

# Caixas com botões (Washington, 22/12/2026): nada de texto solto nem emoji de celular; até três opções por caixa.
ABERTURA = [
    "Que bom que você quer saber mais! A matéria completa está aqui.",
    "Vi o seu comentário! Tem muito mais informação na matéria.",
    "Oi! Separei a matéria completa para você.",
    "Que legal que você se interessou! A matéria está pronta.",
]
CONVITE = [
    "Falta só um passo! O link é para quem acompanha a gente. Siga o {arroba} e depois toque em \"Já segui\".",
    "Quase lá! Siga o {arroba} para receber esta e as próximas notícias. Seguiu? Toque em \"Já segui\".",
]
AINDA_NAO = ["Ainda não apareceu aqui para mim. Confira se você tocou em \"Seguir\" no {arroba} e toque em \"Já segui\" de novo."]
NO_COMENTARIO = ["Te respondemos no direct!", "Já te respondi no direct.", "Olha o seu direct!", "Enviamos no seu direct."]
NO_COMENTARIO_FALECIMENTO = "Enviamos as informações no seu direct."


def config(perfil):
    try:
        with open(ARQ_CONFIG, encoding="utf-8") as f:
            d = json.load(f)
        return {**{k: v for k, v in d.items() if k != "perfis"}, **d["perfis"][perfil]}
    except Exception:
        return {"ligado": False}


def vale_para(perfil, autor):
    """Ligado para todos ou, no modo teste, só para as contas da lista."""
    cfg = config(perfil)
    return bool(cfg.get("ligado")) or autor.lower() in [u.lower() for u in cfg.get("testar_com", [])]


def _arq(perfil):
    return os.path.join(PASTA, "cache", f"pedidos-app-{perfil}.json")


def _ler(perfil):
    try:
        with open(_arq(perfil), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _gravar(perfil, d):
    os.makedirs(os.path.join(PASTA, "cache"), exist_ok=True)
    with open(_arq(perfil), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def _enviar(c, destino, mensagem):
    erro = None
    for onde in (c.PAGINA, c.IG):
        try:
            return c.meta("POST", f"{onde}/messages", json_corpo={"recipient": destino, "message": mensagem})
        except RuntimeError as e:
            erro = e
    c.log(f"  direct falhou ({erro})")
    return None


def comecar(c, perfil, comentario_id, post):
    """Passo 1. Devolve (deu certo, resposta para o comentário)."""
    if FALECIMENTO.search(post.get("titulo", "")) and config(perfil).get("falecimento_direto", True):
        return c.mandar_direct(comentario_id, *c.mensagem_direct(post)), NO_COMENTARIO_FALECIMENTO
    convite, foto = random.choice(ABERTURA), c.foto_da_materia(post["link"]) if post.get("link") else ""
    r = (_enviar(c, {"comment_id": comentario_id}, c.cartao(post.get("titulo", ""), convite, ["Quero o link"], foto))
         or _enviar(c, {"comment_id": comentario_id}, c.caixa(convite, ["Quero o link"])))
    if not r or not r.get("recipient_id"):   # botão recusado: manda o link como antes, para ninguém ficar sem
        return c.mandar_direct(comentario_id, *c.mensagem_direct(post)), random.choice(NO_COMENTARIO)
    d = _ler(perfil)
    pedido = d.setdefault(r["recipient_id"], {"posts": [], "convites": 0})
    pedido["posts"] = ([p for p in pedido["posts"] if p.get("ig_media") != post.get("ig_media")] + [post])[-3:]
    pedido["em"] = datetime.now(timezone.utc).isoformat()
    _gravar(perfil, d)
    return True, random.choice(NO_COMENTARIO)


def _ultima_resposta(c, pessoa, desde):
    conversas = c.meta("GET", f"{c.PAGINA}/conversations", {"platform": "instagram", "user_id": pessoa,
                       "fields": "messages.limit(5){from,created_time}"}).get("data", [])
    todas = [m for x in conversas for m in (x.get("messages") or {}).get("data", [])]
    c.log(f"  conversa: {len(conversas)} achada(s), {len(todas)} mensagem(ns), "
          f"{sum((m.get('from') or {}).get('id') == pessoa for m in todas)} da pessoa; última: {max([m['created_time'] for m in todas], default='-')}")
    horas = [datetime.strptime(m["created_time"], "%Y-%m-%dT%H:%M:%S%z") for x in conversas
             for m in (x.get("messages") or {}).get("data", []) if (m.get("from") or {}).get("id") == pessoa]
    novas = [h for h in horas if h > desde]
    return max(novas) if novas else None


def continuar(c, perfil, arroba, endereco):
    """Passo 2: vê quem tocou no botão, confere se segue e manda o link ou o convite."""
    d, agora, enviados = _ler(perfil), datetime.now(timezone.utc), 0
    for pessoa, p in list(d.items()):
        desde = datetime.fromisoformat(p["em"])
        if agora - desde > timedelta(hours=HORAS_JANELA):
            del d[pessoa]
            continue
        try:
            if not _ultima_resposta(c, pessoa, desde):
                continue
        except Exception as e:
            if "Advanced Access" in str(e):   # sem a permissão da Meta não há como seguir: não insiste
                del d[pessoa]
                c.log("  Meta: falta o Acesso Avançado das mensagens; pedido encerrado")
                continue
            c.log(f"  conversa não lida agora ({str(e)[:90]}); tenta na próxima rodada")
            continue
        try:
            segue = c.meta("GET", pessoa, {"fields": "is_user_follow_business"}).get("is_user_follow_business")
        except Exception as e:
            c.log(f"  a Meta não disse se segue ({str(e)[:90]}): link enviado")
            segue = None
        if segue is False:
            if p["convites"] >= MAX_CONVITES:
                del d[pessoa]
                continue
            texto = random.choice(CONVITE if p["convites"] == 0 else AINDA_NAO).format(arroba=arroba)
            if _enviar(c, {"id": pessoa}, c.caixa(texto, [("Seguir", endereco), "Já segui"])):
                p["convites"] += 1
                p["em"] = datetime.now(timezone.utc).isoformat()
            continue
        for post in p["posts"]:
            msg, reserva = c.mensagem_direct(post)
            if _enviar(c, {"id": pessoa}, msg) or _enviar(c, {"id": pessoa}, reserva if isinstance(reserva, dict) else {"text": reserva}):
                enviados += 1
            time.sleep(0.5)
        del d[pessoa]
    _gravar(perfil, d)
    if enviados or d:
        c.log(f"Comente APP em dois passos ({perfil}): {enviados} link(s) entregue(s), {len(d)} esperando resposta.")
