"""Campanha de convites das assessorias (aprovada por Washington em 09/12/2026). Sem crédito do Claude.

Ordem (prioridade): 1) quem publicou na plataforma nos últimos 15 dias (modelo 7, com a página da última matéria);
2) escolas de samba (texto das escolas); 3) assessorias paradas (modelo 1); 4) por último, os "convidados" (modelo 1).
Ritmo: no máximo 15 e-mails por hora e 2 por rodada (o robô roda a cada 7 ou 8 minutos). Grupo 1 a qualquer hora;
os outros só das 9h às 18h, de segunda a sexta. Cada grupo só começa depois que Washington aprova o teste dele
(estado/campanha/convites.json, campo "ligado"). Os e-mails entram em emails/fila-envio/ e o ferramentas/enviar_email.py
envia pelo redacao@, com a assinatura em rodízio da equipe.
Travas: quem recebeu e-mail nosso nos últimos 15 dias, quem recusou ou pediu para sair, equipe e colunistas ficam de fora.

Uso: python campanha_convites.py montar | rodar | teste N | ligar N
"""
import glob
import hashlib
import html
import json
import os
import re
import secrets
import sys
import urllib.request
from datetime import datetime, timezone, timedelta

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
ARQ = os.path.join(PASTA, "estado", "campanha", "convites.json")
FILA = os.path.join(PASTA, "emails", "fila-envio")
POR_HORA, POR_RODADA = 15, 2
EQUIPE = ["Thays Andrade", "Maria Andrade", "Washington Andrade", "Larissa Mariano", "Ricardo Martins", "Vitor Lúcio Andrade"]
CADASTRO_URL = "https://africas.com.br/cadastrar"
PASSO_URL = "https://canva.link/dhdb9w5np8okd5p"
RODAPE = "redacao@africas.com.br · WhatsApp (11) 95606-0503"
FORA = {"descadastrado", "sem_interesse", "recusou", "recusado", "descadastrar"}
GENERICOS = {"gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "yahoo.com.br", "icloud.com", "live.com", "uol.com.br", "bol.com.br"}


def ler(c, p):
    try:
        return json.load(open(c, encoding="utf-8"))
    except Exception:
        return p


def gravar(c, d):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    json.dump(d, open(c, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def assinatura(email):
    return EQUIPE[int(hashlib.sha1(email.lower().encode()).hexdigest(), 16) % len(EQUIPE)]


def primeiro_nome(nome):
    if re.search(r"assessoria|comunica|produ|ltda|agência|agencia|&|imprensa|press", nome, re.I) or len(nome.split()) > 4:
        return nome.strip()
    return nome.split()[0].strip() if nome.strip() else "tudo bem"


def em_html(texto, links):
    h = "\n".join("<p>" + "<br>".join(html.escape(l) for l in b.split("\n")) + "</p>" for b in texto.split("\n\n"))
    for u in sorted(set(links), key=len, reverse=True):
        if u:
            h = h.replace(html.escape(u), f'<a href="{html.escape(u)}">{html.escape(u)}</a>')
    return h


def recebeu_recentemente():
    limite = (datetime.now(SP) - timedelta(days=15)).strftime("%Y-%m-%d")
    saida = set()
    for f in glob.glob(os.path.join(PASTA, "emails", "enviados", "*.json")):
        d = ler(f, {})
        if d.get("para") and os.path.basename(f)[:10] >= limite and not d.get("teste"):
            saida.add(d["para"].lower())
    return saida


# ------------------------------------------------------------------ textos
def _assunto_de(it):
    art = (it.get("artista") or "").strip()
    return art if art and not re.search(r"identificad|unknown|desconhecid", art, re.I) else ""


def texto_grupo1(it):
    """Textos curtos aprovados em 09/12/2026: o e-mail desperta a curiosidade; roteiro, perguntas, áudio e envio ficam na página."""
    a = _assunto_de(it)
    sobre = f"sobre {a}" if a else "de vocês"
    fim = (f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\n{RODAPE}\n\n"
           f"👉 Não temos interesse: {it['recusa']}\nSe não quiser mais receber esses e-mails, é só nos avisar.")
    abre = f"Olá, {it['primeiro']}!\n\nA matéria {sobre} já está no site e no app Áfricas Play, que passou de 5 mil downloads 👉 {it['link']}"
    if it.get("pedido") == "convite":
        quem = a or "o artista"
        ev = it.get("nome_evento") or "o evento"
        t = (f"{abre}\n\nAgora queremos levar {ev} para o nosso Instagram e o nosso TikTok, e convite bom é na voz de quem vai estar no palco.\n\n"
             f"🎥 Um vídeo curtinho, em pé, de {quem} chamando o público. Preparamos o roteiro e um áudio explicando tudo na página de vocês:\n👉 {it['pagina']}\n\n"
             f"É por lá que vocês mandam o vídeo e escolhem o collab no Instagram. Por e-mail não precisa.\n\n{fim}")
        return f"{it['primeiro']}, {quem} pode convidar o público do Áfricas para {ev}", t, [it["link"], it["pagina"], it["recusa"]]
    perg = (it.get("perguntas") or [""])[0]
    dica = f'Já separamos as perguntas a partir da matéria. Uma delas: "{perg}"\n\nAs outras, o jeito de gravar e o espaço para enviar estão na página de vocês 👉 {it["pagina"]}' if perg else \
           f"O jeito de gravar e o espaço para enviar estão na página de vocês 👉 {it['pagina']}"
    t = (f"{abre}\n\nQueremos ir além do texto: uma entrevista em vídeo para o nosso canal no YouTube, que vira também Reels e Shorts.\n\n"
         f"{dica}\n\nO vídeo vai pela página, não por e-mail. Lá também dá para escolher o collab no Instagram.\n\n{fim}")
    return f"{it['primeiro']}, uma entrevista {sobre} para o nosso canal no YouTube?", t, [it["link"], it["pagina"], it["recusa"]]


def texto_escola(it):
    e = it["nome"]
    t = (f"Olá, equipe de comunicação da {e}!\n\n"
         f"O Áfricas Play é o portal e app de cultura e protagonismo negro, com mais de 5 mil downloads, e queremos acompanhar de perto o Carnaval 2027 da {e}: enredo, samba, ensaios, fantasias e a comunidade.\n\n"
         "Por isso, convidamos vocês a publicar as notícias da escola direto na nossa plataforma, de graça:\n"
         "✨ matéria no site e no app Áfricas Play, com notificação no celular;\n"
         "✨ post nas nossas redes em collab com o Instagram da escola;\n"
         "✨ vídeos de ensaio e bastidores no nosso canal do YouTube, em Reels e em Shorts. A nossa equipe edita.\n\n"
         f"Cadastro 👉 {CADASTRO_URL}\nPasso a passo 👉 {PASSO_URL}\n\n"
         "Qualquer dúvida, é só responder este e-mail ou chamar no WhatsApp (11) 95606-0503.\n"
         "Se não quiser mais receber esses e-mails, é só nos avisar.\n\n"
         f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\nredacao@africas.com.br")
    return f"{e}, o Carnaval 2027 da {e} no Áfricas Play", t, [CADASTRO_URL, PASSO_URL]


def texto_modelo1(it):
    t = (f"Olá, {it['primeiro']}!\n\n"
         "Obrigado por fazer parte da Parceria Multimídia Preta. A sua assessoria está na nossa rede, e estamos com saudade do conteúdo de vocês por aqui.\n\n"
         "O app Áfricas Play já passou de 5 mil downloads, e preparamos novidades:\n\n"
         "✨ Collab no Instagram: as matérias da sua assessoria passam a sair nas nossas redes em parceria com o Instagram de vocês e dos artistas, aparecendo também no perfil de vocês.\n"
         "✨ Seu artista no nosso canal do YouTube: vídeos e entrevistas viram conteúdo para o canal, para o Shorts e para o Reels.\n"
         "✨ Nossa equipe edita: vocês mandam o vídeo bruto e nós cuidamos do corte e da edição.\n\n"
         "Tudo isso continua gratuito, porque é um projeto de comunicação preta.\n\n"
         f"Para voltar a publicar, é só entrar na plataforma:\nCadastro 👉 {CADASTRO_URL}\nPasso a passo 👉 {PASSO_URL}\n\n"
         "Se tiver alguma dificuldade para publicar, fale com a gente pelo e-mail redacao@africas.com.br ou pelo WhatsApp (11) 95606-0503.\n"
         "Se não quiser mais receber esses e-mails, é só nos avisar.\n\n"
         f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\nredacao@africas.com.br")
    return f"{it['primeiro']}, sentimos falta das pautas de vocês no Áfricas", t, [CADASTRO_URL, PASSO_URL]


def saudacao(it):
    """Grupo 4: o nome da instituição, sem as anotações entre parênteses; os outros: o primeiro nome de sempre."""
    n = it["nome"] if it.get("grupo") == 4 else it["primeiro"]
    return re.sub(r"\s*\([^)]*\)", "", n).strip() or "tudo bem"


def texto_convidado(it):
    """Grupo 4 (convidados, em geral instituições): o texto das escolas adaptado (09/12/2026)."""
    p = saudacao(it)
    t = (f"Olá, {p}!\n\n"
         "O Áfricas Play é o portal e app de cultura e protagonismo negro, com mais de 5 mil downloads, e queremos dar espaço às ações, aos projetos e aos eventos de vocês.\n\n"
         "Por isso, convidamos vocês a publicar as notícias direto na nossa plataforma, de graça:\n"
         "✨ matéria no site e no app Áfricas Play, com notificação no celular;\n"
         "✨ post nas nossas redes em collab com o Instagram de vocês;\n"
         "✨ vídeos no nosso canal do YouTube, em Reels e em Shorts. A nossa equipe edita.\n\n"
         f"Cadastro 👉 {CADASTRO_URL}\nPasso a passo 👉 {PASSO_URL}\n\n"
         "Qualquer dúvida, é só responder este e-mail ou chamar no WhatsApp (11) 95606-0503.\n"
         "Se não quiser mais receber esses e-mails, é só nos avisar.\n\n"
         f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\nredacao@africas.com.br")
    return f"{p}, as notícias de vocês no Áfricas Play", t, [CADASTRO_URL, PASSO_URL]


def texto_lembrete(it, n):
    """Lembretes 2 e 3 do modelo 1 (emails/modelos.md), com o caminho novo: cadastro e passo a passo (09/12/2026)."""
    fim = f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\nredacao@africas.com.br"
    if n == 1:
        t = (f"Oi, {saudacao(it)}, tudo bem?\n\nVocê chegou a receber o nosso e-mail sobre as novidades? Ainda não recebemos o retorno de vocês.\n\n"
             f"É rapidinho: basta entrar na plataforma e publicar a próxima pauta.\nCadastro 👉 {CADASTRO_URL}\nPasso a passo 👉 {PASSO_URL}\n\n"
             "Depois disso, as matérias de vocês já saem em collab nas nossas redes.\n"
             "Se não quiser mais receber esses e-mails, é só nos avisar.\n\n" + fim)
    else:
        t = (f"Olá, {saudacao(it)}!\n\nPassando só para não deixar vocês de fora: as novidades do Áfricas (collab no Instagram, vídeos no YouTube e edição feita pela nossa equipe) continuam esperando por vocês.\n\n"
             f"Cadastro 👉 {CADASTRO_URL}\nPasso a passo 👉 {PASSO_URL}\n\n"
             "Qualquer dificuldade, é só chamar no WhatsApp (11) 95606-0503.\n"
             "Se não quiser mais receber esses e-mails, é só nos avisar.\n\n" + fim)
    return t, [CADASTRO_URL, PASSO_URL]


TEXTOS = {1: texto_grupo1, 2: texto_escola, 3: texto_modelo1, 4: texto_convidado}


# ------------------------------------------------------------------ montar a lista
def rss_site():
    """Resumo das matérias do RSS geral do site (para as perguntas da entrevista do grupo 1)."""
    try:
        with urllib.request.urlopen("https://www.africas.com.br/noticias.xml", timeout=40) as r:
            xml = r.read().decode("utf-8", "replace")
    except Exception:
        return {}
    saida = {}
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        l = re.search(r"<link>(.*?)</link>", item, re.S)
        d = re.search(r"<description>(.*?)</description>", item, re.S)
        if l:
            txt = re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", " ", d.group(1) if d else "")
            saida[l.group(1).strip()] = re.sub(r"\s+", " ", html.unescape(txt)).strip()[:2500]
    return saida


FERRAMENTA = {"name": "dados_da_materia", "description": "Dados para o e-mail de convite a partir de uma matéria publicada.",
              "input_schema": {"type": "object", "properties": {
                  "artista": {"type": "string", "description": "Artista, autor, projeto ou pessoa central da matéria."},
                  "evento": {"type": "boolean", "description": "A matéria é sobre um evento que ainda vai acontecer?"},
                  "nome_evento": {"type": "string"}, "data_evento": {"type": "string", "description": "Ex.: 12 de dezembro"},
                  "data_evento_iso": {"type": "string", "description": "AAAA-MM-DD do evento (o primeiro dia), se houver; vazio se não houver."},
                  "local": {"type": "string"},
                  "perguntas": {"type": "array", "items": {"type": "string"}, "description": "6 perguntas curtas de entrevista para o canal do YouTube, tiradas da matéria."}},
                  "required": ["artista", "evento", "perguntas"]}}


def dados_materia(titulo, resumo):
    sys.path.insert(0, PASTA)
    import robo as R
    pedido = f"Título: {titulo}\nTexto: {resumo or '(sem texto, use só o título)'}"
    return R.enviar_claude("Você ajuda a redação do Áfricas Play. Use só o que está na matéria; não invente datas nem locais.", pedido, FERRAMENTA, max_tokens=600)


def montar():
    est = ler(ARQ, {"ligado": {"1": False, "2": False, "3": False, "4": False}, "itens": []})
    ja = {it["email"] for it in est["itens"]}
    cad = ler(os.path.join(PASTA, "assessorias", "cadastro.json"), {}).get("pessoas", [])
    limite = (datetime.now(SP) - timedelta(days=15)).isoformat()
    novos = []
    # grupo 1: publicaram nos últimos 15 dias
    escolas_emails = {e.lower() for x in ler(os.path.join(PASTA, "assessorias", "escolas-samba.json"), {}).get("escolas", []) for e in x.get("emails", [])}
    rss = None
    for p in cad:
        em = (p.get("email") or "").lower()
        if not em or em in ja or p.get("tipo") in ("equipe", "colunista", "colaborador") or "teste" in em:
            continue
        if p.get("situacao") in FORA or p.get("convite") in FORA or em in escolas_emails:
            continue
        mats = [m for m in p.get("materias", []) if m.get("quando", "") >= limite[:10]]
        if p.get("situacao") == "ativo" and mats:
            m = sorted(mats, key=lambda x: x.get("quando", ""))[-1]
            rss = rss if rss is not None else rss_site()
            try:
                d = dados_materia(m.get("titulo", ""), rss.get(m.get("link", ""), ""))
            except Exception as e:
                print("Dados da matéria falharam:", m.get("titulo"), type(e).__name__)
                d = {"artista": "", "evento": False, "perguntas": []}
            hoje = datetime.now(SP).strftime("%Y-%m-%d")
            pedido = "convite" if d.get("evento") and d.get("nome_evento") and (d.get("data_evento_iso") or "") >= hoje else "entrevista"
            perguntas = [q for q in (d.get("perguntas") or []) if q and not re.search(r"unknown|<|>", q, re.I)][:6]
            fala = ""
            if pedido == "convite":
                quem = d.get("artista") or "o artista"
                fala = f"Oi, eu sou {quem}! Dia {d.get('data_evento') or '[data]'} tem {d['nome_evento']}" + (f" em {d['local']}" if d.get("local") else "") + ". Vem com a gente! Mais informações no Áfricas Play."
            if pedido == "entrevista" and not perguntas:
                print("Sem perguntas: fica de fora por enquanto:", p["nome"])
                continue
            token = secrets.token_urlsafe(10).replace("-", "x").replace("_", "y")[:14]
            novos.append({"grupo": 1, "email": em, "nome": p["nome"], "primeiro": primeiro_nome(p["nome"]),
                          "titulo": m.get("titulo", ""), "link": m.get("link", ""), "artista": d.get("artista", ""),
                          "evento": d.get("evento"), "nome_evento": d.get("nome_evento", ""), "data_evento": d.get("data_evento", ""),
                          "local": d.get("local", ""), "perguntas": perguntas, "pedido": pedido, "fala": fala,
                          "data_evento_iso": d.get("data_evento_iso", ""), "token": token,
                          "pagina": f"https://formulario-africas.africasplay.workers.dev/?t={token}",
                          "recusa": f"https://formulario-africas.africasplay.workers.dev/recusar?t={token}&tipo=sem_interesse",
                          "pagina_gravada": False})
        elif p.get("tipo") == "assessoria" and p.get("situacao") == "parado":
            novos.append({"grupo": 3, "email": em, "nome": p["nome"], "primeiro": primeiro_nome(p["nome"])})
        elif p.get("tipo") == "convidado" and p.get("situacao") == "convidado":
            novos.append({"grupo": 4, "email": em, "nome": p["nome"], "primeiro": primeiro_nome(p["nome"])})
    # grupo 2: escolas de samba (a Porto da Pedra já publica com a gente)
    for x in ler(os.path.join(PASTA, "assessorias", "escolas-samba.json"), {}).get("escolas", []):
        if "porto da pedra" in x["nome"].lower():
            continue
        for em in x.get("emails", []):
            em = em.lower()
            if em not in ja and em not in {n["email"] for n in novos}:
                novos.append({"grupo": 2, "email": em, "nome": x["nome"], "primeiro": x["nome"]})
    for n in novos:
        n.update(status="pendente", assinatura=assinatura(n["email"]))
    est["itens"] += novos
    est["itens"].sort(key=lambda it: it["grupo"])
    gravar(ARQ, est)
    from collections import Counter
    print("Campanha montada:", dict(Counter(it["grupo"] for it in est["itens"] if it["status"] == "pendente")))


# ------------------------------------------------------------------ envio
def gravar_pagina(it):
    if it.get("grupo") != 1 or it.get("pagina_gravada"):
        return
    import cloudflare_publicar as C
    C.gravar_pagina(it["token"], {"nome": it["primeiro"], "assessoria": it["nome"], "email": it["email"],
                                  "materia": it["titulo"], "artista": _assunto_de(it), "link": it["link"],
                                  "redes": ["instagram", "facebook", "threads", "youtube"],
                                  "pedido": it.get("pedido", "entrevista"), "fala": it.get("fala", ""),
                                  "perguntas": it.get("perguntas", []), "evento": it.get("nome_evento", "")})
    it["pagina_gravada"] = True


def por_na_fila(it, teste=False):
    assunto, texto, links = TEXTOS[it["grupo"]](it)
    para = os.environ.get("GMAIL_CONTA", "") if teste else it["email"]  # teste vai para a conta (Secret GMAIL_CONTA)
    # 09/12/2026 (Washington): o teste chega igual ao e-mail real, sem marca no assunto; o destino fica só no registro
    nome = f"{datetime.now(SP).strftime('%Y-%m-%d')}-convite-g{it['grupo']}{'-entrevista' if it.get('pedido') == 'entrevista' and it.get('entrevista_em') is None and it.get('grupo') == 1 else ''}-{re.sub(r'[^a-z0-9]', '-', it['email'])[:40]}{'-teste' if teste else ''}.json"
    gravar(os.path.join(FILA, nome), {"para": para, "assunto": assunto, "texto": texto, "html": em_html(texto, links),
                                      "assinatura": it["assinatura"], "campanha": "convites", "grupo": it["grupo"], "teste": teste,
                                      "iria_para": it["email"] if teste else ""})
    return nome


def na_janela(grupo):
    agora = datetime.now(SP)
    return grupo == 1 or (agora.weekday() < 5 and 9 <= agora.hour < 18)


def rodar():
    est = ler(ARQ, None)
    if not est:
        print("Campanha ainda não montada.")
        return
    agora = datetime.now(SP)
    respostas(est, agora)
    encadear(est)
    ultima_hora = sum(1 for it in est["itens"] if it.get("enviado_em") and
                      datetime.fromisoformat(it["enviado_em"]) > agora - timedelta(hours=1))
    vaga = min(POR_RODADA, POR_HORA - ultima_hora)
    recentes = recebeu_recentemente()
    feitos = 0
    for it in est["itens"]:
        if feitos >= vaga:
            break
        if it["status"] != "pendente" or not est["ligado"].get(str(it["grupo"])) or not na_janela(it["grupo"]):
            continue
        if it["email"] in recentes:
            it["status"] = "pulado: recebeu e-mail nosso nos últimos 15 dias"
            continue
        try:
            gravar_pagina(it)
            it["arquivo"] = por_na_fila(it)
            it["status"], it["enviado_em"] = "na fila de envio", agora.isoformat(timespec="seconds")
            feitos += 1
            print(f"Convite grupo {it['grupo']}: {it['email']} ({it['assinatura']})")
        except Exception as e:
            print("Falhou:", it["email"], type(e).__name__, str(e)[:120])
    # 2º e-mail do grupo 1: quem recebeu o pedido de vídeo-convite recebe o pedido de entrevista 3 dias depois
    for it in est["itens"]:
        if feitos >= vaga or it.get("grupo") != 1 or it.get("pedido") != "convite" or it.get("entrevista_em") or it.get("status") != "na fila de envio":
            continue
        if not it.get("enviado_em") or datetime.fromisoformat(it["enviado_em"]) > agora - timedelta(days=3):
            continue
        if not (agora.weekday() < 5 and 9 <= agora.hour < 18) or not it.get("perguntas"):
            continue
        try:
            seg = dict(it, pedido="entrevista", pagina_gravada=False)
            gravar_pagina(seg)
            por_na_fila(dict(seg, email=it["email"]))
            it["entrevista_em"] = agora.isoformat(timespec="seconds")
            feitos += 1
            print(f"Entrevista (2º e-mail) grupo 1: {it['email']}")
        except Exception as e:
            print("Falhou a entrevista:", it["email"], type(e).__name__)
    feitos += lembretes(est, vaga - feitos, agora)
    gravar(ARQ, est)
    print(f"Rodada: {feitos} convite(s) na fila; {ultima_hora} na última hora (limite {POR_HORA}).")


# ------------------------------------------------------------------ sequência, respostas e lembretes (09/12/2026)
SAIR = ("não tenho interesse", "nao tenho interesse", "não temos interesse", "nao temos interesse", "sem interesse",
        "não quero mais receber", "nao quero mais receber", "não quero receber", "nao quero receber", "descadastr",
        "remover meu", "parar de receber", "não enviar mais", "nao enviar mais", "unsubscribe")


def encadear(est):
    """Washington (09/12/2026): acabou um grupo, começa o próximo, sem pedir o sim dele. Ordem 1 > 2 > 3 > 4."""
    for a, b in ((1, 2), (2, 3), (3, 4)):
        if est["ligado"].get(str(a)) and not est["ligado"].get(str(b)) and \
                not any(it["grupo"] == a and it["status"] == "pendente" for it in est["itens"]):
            est["ligado"][str(b)] = True
            print(f"Grupo {a} terminou: grupo {b} ligado.")


def dias_uteis(desde, ate):
    d, n = desde.date(), 0
    while d < ate.date():
        d += timedelta(days=1)
        n += d.weekday() < 5
    return n


def lembretes(est, vaga, agora):
    """Grupos 3 e 4: lembrete 2 (4 dias úteis depois) e lembrete 3 (5 dias úteis depois do 2), na mesma conversa."""
    if vaga <= 0 or not (agora.weekday() < 5 and 9 <= agora.hour < 18):
        return 0
    feitos = 0
    for it in est["itens"]:
        if feitos >= vaga:
            break
        if it.get("grupo") not in (3, 4) or it.get("status") != "na fila de envio" or not it.get("enviado_em"):
            continue
        n = len(it.get("lembretes", []))
        if n >= 2:
            continue
        base = datetime.fromisoformat(it["lembretes"][-1] if n else it["enviado_em"])
        if dias_uteis(base, agora) < (4 if n == 0 else 5):
            continue
        orig = ler(os.path.join(PASTA, "emails", "enviados", it.get("arquivo") or "-"), {})
        if not orig.get("message_id"):
            continue
        t, links = texto_lembrete(it, n + 1)
        nome = f"{agora.strftime('%Y-%m-%d')}-convite-g{it['grupo']}-lembrete{n + 1}-{re.sub(r'[^a-z0-9]', '-', it['email'])[:40]}.json"
        gravar(os.path.join(FILA, nome), {"para": it["email"], "assunto": "Re: " + orig.get("assunto", ""), "texto": t,
                                          "html": em_html(t, links), "assinatura": it["assinatura"], "campanha": "convites",
                                          "grupo": it["grupo"], "teste": False, "responder_a": orig["message_id"]})
        it.setdefault("lembretes", []).append(agora.isoformat(timespec="seconds"))
        feitos += 1
        print(f"Lembrete {n + 1} grupo {it['grupo']}: {it['email']}")
    return feitos


def _sair_do_cadastro(email):
    arq = os.path.join(PASTA, "assessorias", "cadastro.json")
    cad = ler(arq, None)
    if not cad:
        return
    for p in cad.get("pessoas", []):
        if (p.get("email") or "").lower() == email:
            p["convite"] = "descadastrado"
    gravar(arq, cad)


def _card_resposta(it, assunto, trecho, agora):
    """Resposta por e-mail que não é recusa: vai para o painel (só informação), para Washington ver."""
    pasta = os.path.join(PASTA, "estado", "painel", "fila")
    os.makedirs(pasta, exist_ok=True)
    cid = "camp-" + hashlib.sha1(it["email"].encode()).hexdigest()[:10]
    gravar(os.path.join(pasta, cid + ".json"), {
        "id": cid, "tipo": "Resposta da campanha", "fase": "info", "aba": "hoje", "quando": agora.isoformat(timespec="seconds"),
        "titulo": f"{it['nome']} respondeu o convite (grupo {it['grupo']})",
        "texto": f"Assunto: {assunto}\n\n{trecho}\n\nOs lembretes para esse contato pararam."})


def respostas(est, agora):
    """Olha as respostas na página (KV do formulário) e por e-mail; quem respondeu não recebe mais lembrete."""
    enviados = [it for it in est["itens"] if it.get("enviado_em") and it.get("status") == "na fila de envio"]
    if not enviados:
        return
    try:
        import cloudflare_publicar as C
        por_token = {it["token"]: it for it in enviados if it.get("token")}
        for r in C.ler_respostas():
            it = por_token.get(r.get("token"))
            if it:
                recusa = (r.get("tipo") or "").lower() in FORA
                it["status"] = "recusou (página)" if recusa else "respondeu pela página"
                it["respondeu_em"] = agora.isoformat(timespec="seconds")
                if recusa:
                    _sair_do_cadastro(it["email"])
                print("Resposta na página:", it["email"], it["status"])
    except (Exception, SystemExit) as e:  # o cloudflare_publicar avisa erro com SystemExit
        print("Respostas da página: não li agora", type(e).__name__)
    conta = os.environ.get("GMAIL_CONTA", "")
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    if not conta or not senha:
        return
    import email as E
    import imaplib
    from email.header import decode_header, make_header
    from email.utils import parseaddr, parsedate_to_datetime
    por_email = {it["email"]: it for it in enviados if it.get("status") == "na fila de envio"}
    desde = min(datetime.fromisoformat(it["enviado_em"]) for it in enviados).strftime("%d-%b-%Y")
    try:
        im = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
        im.login(conta, senha)
        im.select("INBOX", readonly=True)
        ids = im.search(None, "SINCE", desde)[1][0].split()[-500:]
        if not ids:
            im.logout()
            return
        _, dados = im.fetch(b",".join(ids), "(BODY.PEEK[HEADER.FIELDS (FROM DATE)])")
        achados = []
        for i, parte in zip(ids, [d for d in dados if isinstance(d, tuple)]):
            m = E.message_from_bytes(parte[1])
            de = parseaddr(m.get("From", ""))[1].lower()
            it = por_email.get(de)
            if not it:
                continue
            try:
                quando = parsedate_to_datetime(m.get("Date"))
                if quando < datetime.fromisoformat(it["enviado_em"]):
                    continue
            except Exception:
                pass
            achados.append((i, it))
        for i, it in achados:
            m = E.message_from_bytes(im.fetch(i, "(BODY.PEEK[])")[1][0][1])
            assunto = str(make_header(decode_header(m.get("Subject", ""))))
            corpo = ""
            for p in (m.walk() if m.is_multipart() else [m]):
                if p.get_content_type() == "text/plain":
                    corpo = p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
                    break
            novo = re.split(r"\n\s*(?:Em .{5,80}escreveu:|On .{5,80}wrote:|-----)", corpo)[0].strip()
            low = (assunto + " " + novo).lower()
            it["respondeu_em"] = agora.isoformat(timespec="seconds")
            if any(s in low for s in SAIR):
                it["status"] = "recusou (e-mail)"
                _sair_do_cadastro(it["email"])
            else:
                it["status"] = "respondeu por e-mail"
                _card_resposta(it, assunto, novo[:900], agora)
            print("Resposta por e-mail:", it["email"], it["status"])
        im.logout()
    except Exception as e:
        print("Respostas por e-mail: não li agora", type(e).__name__, str(e)[:120])


def teste(grupo):
    """Um exemplo do grupo para a conta do Gmail; no grupo 1, um de cada tipo (vídeo-convite e entrevista).
    Grava a página de verdade, para o link do teste abrir (ela é a mesma que a assessoria vai receber)."""
    est = ler(ARQ, {})
    pend = [x for x in est.get("itens", []) if x["grupo"] == grupo and x["status"] == "pendente"]
    escolha = [next((x for x in pend if x.get("pedido") == p), None) for p in ("convite", "entrevista")] if grupo == 1 else pend[:1]
    for it in [x for x in escolha if x]:
        gravar_pagina(it)
        print("Teste do grupo", grupo, it.get("pedido", ""), "com os dados de", it["email"], "->", por_na_fila(it, teste=True))
    gravar(ARQ, est)


def ligar(grupo):
    est = ler(ARQ, {})
    est["ligado"][str(grupo)] = True
    gravar(ARQ, est)
    print("Grupo", grupo, "ligado.")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "rodar"
    if modo == "montar":
        montar()
    elif modo == "conferir":
        # confere a página de um token: o que está no KV e o que o site mostra
        import cloudflare_publicar as Cf, urllib.parse
        tok = sys.argv[2]
        dd = Cf._dados()
        chave = urllib.parse.quote(f"p:{tok}", safe="")
        try:
            v = Cf.api("GET", f"/accounts/{dd['conta']}/storage/kv/namespaces/{dd['kv']}/values/{chave}", cru=True)
            print("KV:", str(v)[:300])
        except Exception as e:
            print("KV falhou:", type(e).__name__, str(e)[:200])
        print("Endereço gravado no formulario.json:", dd.get("endereco"), "| kv:", dd.get("kv"))
        for ua in ("Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",):
            req = urllib.request.Request(f"https://formulario-africas.africasplay.workers.dev/?t={tok}", headers={"User-Agent": ua})
            h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
            print("Página:", len(h), "bytes | tem 'O pedido para vocês':", "O pedido para vocês" in h, "| tem 'Olá,':", "Olá," in h)
            print(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))[:400])
    elif modo == "refazer1":
        est = ler(ARQ, {})
        est["itens"] = [x for x in est.get("itens", []) if not (x["grupo"] == 1 and x["status"] == "pendente")]
        gravar(ARQ, est)
        montar()
    elif modo == "teste":
        teste(int(sys.argv[2]))
    elif modo == "ligar":
        ligar(int(sys.argv[2]))
    else:
        rodar()
