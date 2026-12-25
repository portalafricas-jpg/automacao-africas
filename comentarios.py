# Robô dos comentários do Instagram do Áfricas Play (roda a cada 2 minutos).
# Regras aprovadas pelo Washington em 23/11/2026:
#   APP              -> link da matéria no direct + resposta no comentário
#   elogio           -> agradecimento curto, variado
#   pergunta         -> resposta curta com base no texto da matéria (sem inventar)
#   crítica          -> não responde; avisa o Washington por e-mail (aviso do GitHub)
#   ofensa ou spam   -> esconde o comentário e avisa por e-mail
#   resto (emoji, marcação de amigos etc.) -> não faz nada
# A classificação é feita pelo Claude. Os comentários já vistos ficam guardados no cache do GitHub
# (arquivo cache/comentarios-vistos.json), para não classificar duas vezes.

import json
import os
import re
import smtplib
import ssl
import sys
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

import requests

import comente_app_seguir as seguir
import respostas_comentarios as falas  # respostas variadas (22/12/2026)

API = "https://graph.facebook.com/v26.0/"
EMAIL_AVISOS = os.environ.get("GMAIL_CONTA", "")  # Secret GMAIL_CONTA no GitHub
PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_POSTS = os.path.join(PASTA, "estado", "posts-redes.json")
HORAS_OLHANDO = 72          # olha os comentários dos posts dos últimos 3 dias
LIMITE_POR_RODADA = 40      # trava de segurança

LOJA_ANDROID = "https://play.google.com/store/apps/details?id=br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c"
LOJA_IPHONE = "https://apps.apple.com/app/id6448585492"

ONDE_ACHAR = "O link do app Áfricas Play está na nossa bio."
USADAS = []   # respostas nossas já vistas nesta rodada, para não repetir

MODELO = "claude-haiku-5-5"
LIMITE_CLAUDE = 25          # comentários classificados por rodada (trava de custo)
ARQ_VISTOS = os.path.join(PASTA, "cache", "comentarios-vistos.json")
DIAS_GUARDANDO = 7
REPO = os.environ.get("GITHUB_REPOSITORY", "portalafricas-jpg/automacao-africas")
GH_TOKEN = (os.environ.get("GITHUB_TOKEN") or "").strip()
CLAUDE_CHAVE = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()

TOKEN = (os.environ.get("META_PAGE_TOKEN") or "").strip()
PAGINA = (os.environ.get("FB_PAGE_ID") or "").strip()
IG = (os.environ.get("IG_USER_ID") or "").strip()


def log(t):
    print(t, flush=True)


def meta(metodo, caminho, dados=None, json_corpo=None):
    url = API + caminho
    if metodo == "GET":
        r = requests.get(url, params={**(dados or {}), "access_token": TOKEN}, timeout=40)
    elif json_corpo is not None:
        r = requests.post(url, params={"access_token": TOKEN}, json=json_corpo, timeout=40)
    else:
        r = requests.post(url, data={**(dados or {}), "access_token": TOKEN}, timeout=40)
    corpo = r.json()
    if "error" in corpo:
        e = corpo["error"]
        raise RuntimeError(f"{e.get('message', 'erro')} (código {e.get('code')})")
    return corpo


PEDE_LOJA = r"\b(loja|lojas|quero|valor|valores|preco|quanto|interesse|interessado|interessada|informacao|informacoes|divulgar|anunciar)\b"


def pediu_app(texto, post=None):
    t = unicodedata.normalize("NFD", (texto or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    if (post or {}).get("venda") and re.search(PEDE_LOJA, t):      # campanha "Comente LOJA" do Araraquara News
        return True
    return re.search(r"\b(app|aplicativo|apps)\b", t) is not None


APP_PAGINA = "https://app.africas.com.br"          # página do portal com as duas lojas (Android e iPhone)
PERFIL = "https://www.instagram.com/africasplay/"
PERFIL_NOME, ARROBA = "africas", "@africasplay"   # usado pelo Comente APP em dois passos
SITE = "https://africas.com.br"                  # botão "Visitar o site" (aprovado em 03/12/2026)
CONVITE = "No app Áfricas Play ela abre direto. E siga o Áfricas para não perder as próximas! 👇"


def com_utm(link, conteudo):
    """Marca o link para o Google Analytics mostrar os leitores que vieram do direct (aprovado em 25/11/2026)."""
    sep = "&" if "?" in link else "?"
    return f"{link}{sep}utm_source=instagram&utm_medium=direct&utm_campaign=comente-app&utm_content={conteudo}"


def foto_da_materia(link, cache={}):
    """Foto oficial da matéria (og:image), para o cartão do carrossel no direct."""
    if link not in cache:
        foto = ""
        try:
            h = requests.get(link, timeout=20, headers={"User-Agent": "Mozilla/5.0 (robo-africas)"}).text
            m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', h) or \
                re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', h)
            foto = m.group(1) if m and m.group(1).startswith("https://") else ""
        except Exception:
            pass
        cache[link] = foto
    return cache[link]


def mensagem_direct(post):
    """Direct com botões clicáveis (aprovado em 25/11/2026). Devolve (mensagem com botões, texto reserva)."""
    if post.get("links"):  # Reels com várias matérias: carrossel, um cartão por matéria
        cartoes = []
        for n, m in enumerate(post["links"][:9], 1):
            c = {"title": m["titulo"][:80], "subtitle": "Áfricas Play",
                 "buttons": [{"type": "web_url", "url": com_utm(m["link"], f"radar-{n}"), "title": "Ler a matéria"}]}
            foto = foto_da_materia(m["link"])
            if foto:
                c["image_url"] = foto
            cartoes.append(c)
        cartoes.append({"title": "Áfricas Play: jornalismo negro", "subtitle": "No app as matérias abrem direto. Siga o Áfricas!",
                        "buttons": [{"type": "web_url", "url": APP_PAGINA, "title": "Baixar o app"},
                                    {"type": "web_url", "url": PERFIL, "title": "Seguir o Áfricas"}]})
        mensagem = {"attachment": {"type": "template", "payload": {"template_type": "generic", "elements": cartoes}}}
        lista = "\n\n".join(f"• {m['titulo']}\n{m['link']}" for m in post["links"])
        reserva = (f"Oi! Aqui estão as matérias completas do {post['titulo']}:\n\n{lista}\n\n"
                   f"Baixe o app Áfricas Play: {APP_PAGINA}")
        return mensagem, reserva
    if post.get("tipo") == "reels_campanha":  # vídeo de campanha/evento: link do app, sem "matéria" (03/12/2026)
        texto = post.get("direct") or "Oi! 👋 Aqui está o Áfricas Play, o app de cultura e jornalismo negro."
        texto += "\n\nE siga o Áfricas para não perder as próximas! 👇"
        mensagem = {"attachment": {"type": "template", "payload": {
            "template_type": "button", "text": texto[:640],
            "buttons": [{"type": "web_url", "url": LOJA_ANDROID, "title": "Baixar no Android"},
                        {"type": "web_url", "url": LOJA_IPHONE, "title": "Baixar no iPhone"},
                        {"type": "web_url", "url": com_utm(SITE, "site"), "title": "Visitar o site"}]}}}
        return mensagem, f"{texto}\n\nBaixe o app Áfricas Play: {APP_PAGINA}"
    botoes = [("Ler a matéria", com_utm(post["link"], "materia")), ("Baixar o app", APP_PAGINA), ("Visitar o site", com_utm(SITE, "site"))]
    if e_falecimento(post):
        return caixa(f"Aqui estão as informações divulgadas:\n\n{post['titulo']}", botoes[:1]), caixa(post["titulo"], botoes[:1])
    return (cartao(post["titulo"], "Aqui está a matéria completa.", botoes, foto_da_materia(post["link"])),
            caixa(f"Aqui está a matéria completa:\n\n{post['titulo']}", botoes))


def e_falecimento(post):
    return bool(seguir.FALECIMENTO.search(post.get("titulo") or ""))


def _botoes(lista):
    """(título, endereço) abre um link; só o título é botão de resposta."""
    return [{"type": "web_url", "url": b[1], "title": b[0]} if isinstance(b, tuple)
            else {"type": "postback", "title": b, "payload": b.upper().replace(" ", "_")} for b in lista[:3]]


def cartao(titulo, subtitulo, botoes, foto=""):
    """Cartão com foto, título e até três botões (Washington, 22/12/2026: resposta do direct é sempre caixa, nunca texto)."""
    c = {"title": titulo[:80], "subtitle": subtitulo[:80], "buttons": _botoes(botoes)}
    if foto:
        c["image_url"] = foto
    return {"attachment": {"type": "template", "payload": {"template_type": "generic", "elements": [c]}}}


def caixa(texto, botoes):
    """Caixa simples com botões, usada quando o cartão com foto não passa e em falecimento."""
    return {"attachment": {"type": "template", "payload": {"template_type": "button", "text": texto[:640], "buttons": _botoes(botoes)}}}


def mandar_direct(comentario_id, mensagem, reserva=None):
    """Tenta a mensagem com botões; se o Instagram recusar, manda o texto reserva."""
    tentativas = [mensagem] + ([reserva if isinstance(reserva, dict) else {"text": reserva}] if reserva else [])
    for msg in tentativas:
        corpo = {"recipient": {"comment_id": comentario_id}, "message": msg}
        for onde in (PAGINA, IG):
            try:
                meta("POST", f"{onde}/messages", json_corpo=corpo)
                return True
            except RuntimeError as e:
                log(f"  direct pela conta {onde} falhou ({e})")
    return False


# ---------------- Outros comentários (elogio, pergunta, crítica, ofensa) ----------------

INSTRUCAO = (
    "Você cuida dos comentários do Instagram do Áfricas Play, portal de jornalismo negro. Classifique o comentário "
    "e, quando for elogio ou pergunta, escreva a resposta pública.\n"
    "Tipos: elogio (parabéns, gostei, orgulho, apoio, emoji de aplauso/coração com palavra positiva); pergunta "
    "(dúvida sobre o fato da matéria); critica (discorda, reclama do conteúdo ou do portal, aponta erro, sem "
    "xingamento); ofensa (xingamento, racismo, ódio, ataque pessoal, ameaça); spam (propaganda, golpe, link, "
    "'me segue', venda); outro (só emoji, marcação de amigo, comentário neutro, conversa entre seguidores).\n"
    "Resposta: português do Brasil, tom acolhedor e direto, no máximo 160 caracteres, no máximo 1 emoji, sem "
    "hashtag, sem link. Elogio: agradeça de forma variada e natural (nunca a mesma frase pronta). Pergunta: "
    "responda SÓ com o que está no texto da matéria; se couber, termine com 'Comente "
    "APP aqui que a gente te manda a matéria.' (exatamente assim: a pessoa COMENTA APP, não chama no direct). Nunca invente fatos. Para os "
    "outros tipos, deixe a resposta vazia.")
INSTRUCAO += falas.TOM

FERRAMENTA = {
    "name": "classificar",
    "description": "Classifica o comentário e escreve a resposta pública quando couber.",
    "input_schema": {"type": "object", "properties": {
        "tipo": {"type": "string", "enum": ["elogio", "pergunta", "critica", "ofensa", "spam", "outro"]},
        "resposta": {"type": "string"}}, "required": ["tipo", "resposta"]},
}


def texto_da_materia(link, cache={}):
    if link in cache:
        return cache[link]
    texto = ""
    try:
        h = requests.get(link, timeout=30, headers={"User-Agent": "Mozilla/5.0 (robo-africas)"}).text
        i = h.find('id="content"')
        if i >= 0:
            trecho = h[i:i + 40000]
            trecho = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", trecho, flags=re.S)
            texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", trecho)).strip()[:6000]
    except Exception:
        pass
    cache[link] = texto
    return texto


def classificar(comentario, post):
    if falas.PERGUNTA_ROBO.search(comentario.get("text") or ""):   # sempre a verdade, sem depender do modelo
        return "pergunta", falas.E_AUTOMATICO
    materia = "\n".join(f"- {m['titulo']}" for m in post["links"]) if post.get("links") else \
        texto_da_materia(post["link"])
    pedido = (f"Post: {post['titulo']}\n\nTexto da matéria:\n{materia or '(indisponível)'}\n\n"
              f"Comentário de @{comentario.get('username', '')}: {comentario.get('text', '')}")
    if USADAS:
        pedido += "\n\nRESPOSTAS RECENTES (não repetir):\n" + "\n".join(f"- {t}" for t in USADAS[-12:])
    corpo = {"model": MODELO, "max_tokens": 400, "system": INSTRUCAO,
             "messages": [{"role": "user", "content": pedido}],
             "tools": [FERRAMENTA], "tool_choice": {"type": "tool", "name": "classificar"}}
    r = requests.post("https://api.anthropic.com/v1/messages", json=corpo, timeout=60, headers={
        "x-api-key": CLAUDE_CHAVE, "anthropic-version": "2023-06-01"}).json()
    for bloco in r.get("content", []):
        if bloco.get("type") == "tool_use":
            resposta = (bloco["input"].get("resposta") or "").strip()[:220]
            if resposta:
                USADAS.append(resposta)
            return bloco["input"].get("tipo", "outro"), resposta
    raise RuntimeError(f"Claude não classificou: {str(r)[:200]}")


def avisar(titulo, texto):
    """Manda o aviso só por e-mail (Gmail dos robôs) para a conta.
    Não abre mais aviso (issue) no GitHub: o repositório é público e o @ da pessoa ficaria exposto."""
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not senha:
        log(f"  (sem GMAIL_SENHA_APP para avisar) {titulo}")
        return
    try:
        msg = EmailMessage()
        msg["From"] = f"Comente APP · Áfricas Play <{EMAIL_AVISOS}>"
        msg["To"] = EMAIL_AVISOS
        msg["Subject"] = titulo
        msg.set_content(texto)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=60) as smtp:
            smtp.login(EMAIL_AVISOS, senha)
            smtp.send_message(msg)
    except Exception as e:
        log(f"  aviso por e-mail não foi enviado: {e}")


def ler_vistos():
    try:
        with open(ARQ_VISTOS, encoding="utf-8") as f:
            vistos = json.load(f)
    except Exception:
        vistos = {}
    corte = (datetime.now(timezone.utc) - timedelta(days=DIAS_GUARDANDO)).isoformat()
    return {k: v for k, v in vistos.items() if v.get("em", "") >= corte}


def salvar_vistos(vistos):
    os.makedirs(os.path.dirname(ARQ_VISTOS), exist_ok=True)
    with open(ARQ_VISTOS, "w", encoding="utf-8") as f:
        json.dump(vistos, f, ensure_ascii=False)


def tratar_outro(c, post, vistos):
    """Elogio, pergunta, crítica, ofensa ou spam. Devolve True se chamou o Claude."""
    autor = c.get("username", "")
    tipo, resposta = classificar(c, post)
    vistos[c["id"]] = {"tipo": tipo, "em": datetime.now(timezone.utc).isoformat()}
    link_post = post.get("ig_link") or ""
    if tipo in ("elogio", "pergunta", "outro") and resposta:      # "outro" só traz resposta no Araraquara News (25/12/2026)
        try:
            meta("POST", f"{c['id']}/replies", {"message": resposta})
            log(f"{tipo.capitalize()}: @{autor} -> respondido: {resposta}")
        except RuntimeError as e:
            log(f"  resposta falhou ({e})")
        # 25/12/2026: quem agradece ou elogia também recebe no direct os botões Ler a matéria / Baixar o app
        if tipo == "elogio" and not post.get("venda") and not e_falecimento(post):
            ok = mandar_direct(c["id"], *mensagem_direct(post))
            log(f"  direct com botões para @{autor}: {'enviado' if ok else 'não aceito pelo Instagram'}")
    elif tipo == "critica":
        avisar(f"Crítica no Instagram: @{autor}",
               f"**Comentário:** {c.get('text', '')}\n\n**Post:** {post['titulo']}\n{link_post}\n\n"
               f"O robô não respondeu. Responda você mesmo, se achar necessário.")
        log(f"Crítica: @{autor} -> aviso enviado")
    elif tipo in ("ofensa", "spam"):
        escondido = True
        try:
            meta("POST", c["id"], {"hide": "true"})
        except RuntimeError as e:
            escondido = False
            log(f"  não conseguiu esconder ({e})")
        avisar(f"Comentário {'escondido' if escondido else 'NÃO escondido'} ({tipo}): @{autor}",
               f"**Comentário:** {c.get('text', '')}\n\n**Post:** {post['titulo']}\n{link_post}\n\n"
               f"{'O robô escondeu o comentário. Se foi engano, mostre de novo pelo Instagram (comentário > Mostrar).' if escondido else 'O robô não conseguiu esconder; veja no Instagram.'}")
        log(f"{tipo.capitalize()}: @{autor} -> {'escondido' if escondido else 'falhou ao esconder'}")
    else:
        log(f"Outro: @{autor} -> sem ação")


def main():
    if not (TOKEN and PAGINA and IG):
        raise SystemExit("Faltam META_PAGE_TOKEN, FB_PAGE_ID ou IG_USER_ID no cofre.")
    try:
        with open(ARQ_POSTS, encoding="utf-8") as f:
            posts = json.load(f)
    except Exception:
        posts = []
    limite = datetime.now(timezone.utc) - timedelta(hours=HORAS_OLHANDO)
    recentes = [p for p in posts if p.get("ig_media") and datetime.fromisoformat(p["publicado_em"]) >= limite]
    nosso = meta("GET", IG, {"fields": "username"}).get("username", "africasplay").lower()
    respondidos = 0
    vistos = ler_vistos()
    chamadas_claude = 0
    for post in recentes:
        if post.get("sem_comentario"):      # poupa a cota por hora da Meta (22/12/2026)
            continue
        try:
            dados = meta("GET", f"{post['ig_media']}/comments",
                         {"fields": "id,text,username,timestamp,hidden,replies{username,text}", "limit": "50"})
        except RuntimeError as e:
            log(f"Não leu os comentários de '{post['titulo'][:50]}': {e}")
            continue
        comentarios = dados.get("data", [])
        USADAS.extend(r.get("text") or "" for c in comentarios for r in (c.get("replies") or {}).get("data", [])
                      if (r.get("username") or "").lower() == nosso)
        # quem já foi atendido neste post não recebe de novo
        atendidos = {c.get("username", "").lower() for c in comentarios
                     if any((r.get("username") or "").lower() == nosso for r in (c.get("replies") or {}).get("data", []))}
        for c in comentarios:
            if respondidos >= LIMITE_POR_RODADA:
                break
            autor = (c.get("username") or "").lower()
            if autor == nosso or c.get("hidden"):
                continue
            ja_respondido = any((r.get("username") or "").lower() == nosso
                                for r in (c.get("replies") or {}).get("data", []))
            if not pediu_app(c.get("text"), post):
                if ja_respondido or c["id"] in vistos or not CLAUDE_CHAVE or chamadas_claude >= LIMITE_CLAUDE:
                    continue
                chamadas_claude += 1
                try:
                    tratar_outro(c, post, vistos)
                except Exception as e:
                    log(f"  comentário de @{autor} fica para a próxima rodada ({e})")
                time.sleep(1)
                continue
            if autor in atendidos:
                continue
            if not post.get("venda") and seguir.vale_para(PERFIL_NOME, autor):
                ok, no_comentario = seguir.comecar(sys.modules[__name__], PERFIL_NOME, c["id"], post)
            else:
                ok, no_comentario = mandar_direct(c["id"], *mensagem_direct(post)), \
                    post.get("fala") or falas.enviado(post["titulo"], e_falecimento(post), USADAS[-8:])
            publica = no_comentario if ok else falas.escolher(falas.NAO_ENVIADO, []).format(onde=ONDE_ACHAR)
            USADAS.append(publica)
            try:
                meta("POST", f"{c['id']}/replies", {"message": publica})
            except RuntimeError as e:
                log(f"  resposta no comentário falhou ({e})")
            atendidos.add(autor)
            respondidos += 1
            log(f"Comente APP: @{autor} em '{post['titulo'][:50]}' -> {'direct enviado' if ok else 'sem direct'}")
            time.sleep(1)
    try:
        seguir.continuar(sys.modules[__name__], PERFIL_NOME, ARROBA, PERFIL)
    except Exception as e:
        log(f"Comente APP em dois passos: falhou nesta rodada ({type(e).__name__}: {str(e)[:120]})")
    salvar_vistos(vistos)
    log(f"Fim: {respondidos} pedidos de APP atendidos, {chamadas_claude} outros comentários avaliados, "
        f"{len(recentes)} posts olhados.")


if __name__ == "__main__":
    import regras_app_africas
    INSTRUCAO += regras_app_africas.REGRAS_AFRICAS
    main()
