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
def texto_grupo1(it):
    # 09/12/2026: as matérias já saíram há dias e muitos eventos já passaram: sempre a versão entrevista (sem vídeo-convite)
    art = (it.get("artista") or "").strip()
    a = art if art and not re.search(r"identificad|unknown|desconhecid", art, re.I) else "vocês"
    it = dict(it, evento=False, perguntas=[p for p in (it.get("perguntas") or []) if p and not re.search(r"unknown|<|>", p, re.I)])
    linhas = [f"Olá, {it['primeiro']}!", (f"A matéria sobre {a}" if a != "vocês" else "A pauta de vocês") + f" já está no ar no site e no app Áfricas Play, que já passou de 5 mil downloads: {it['link']}",
              f"🤝 Collab no Instagram: escolha até 3 perfis (a assessoria, o artista, o local do evento) para o post aparecer também no perfil de vocês 👉 {it['pagina']}"]
    if it.get("evento") and it.get("nome_evento"):
        fala = f"Oi, eu sou {a}! Dia {it.get('data_evento') or '[data]'} tem {it['nome_evento']}" + (f" em {it['local']}" if it.get("local") else "") + ". Vem com a gente! Mais informações no Áfricas Play."
        linhas.append(f"🎤 Que tal {a} convidar o público do Áfricas para {it['nome_evento']}? Um vídeo curto, com o celular em pé, de 20 a 60 segundos. A gente sobe o convite nas nossas redes.\nSugestão de fala: \"{fala}\"")
    elif it["perguntas"]:
        perg = "\n".join(f"{i}. {p}" for i, p in enumerate(it.get("perguntas") or [], 1))
        linhas.append(f"🎙️ Rola uma entrevista sobre {a} para o nosso canal no YouTube? Já preparamos as perguntas, e vocês podem mudar ou acrescentar:\n{perg}\n\nVocês mesmos gravam e enviam pela página, com o celular deitado e quem fala no centro da imagem, em no mínimo 2 minutos." if a != "vocês" else f"🎙️ Rola uma entrevista para o nosso canal no YouTube? Já preparamos as perguntas, e vocês podem mudar ou acrescentar:\n{perg}\n\nVocês mesmos gravam e enviam pela página, com o celular deitado e quem fala no centro da imagem, em no mínimo 2 minutos.")
    linhas += [f"🎬 Tem o clipe ou um vídeo sobre {a}? Mande o arquivo original pela página e nós transformamos em Reels e Shorts narrados, com o crédito de quem autorizou.",
               "Pode mandar sem editar, a nossa equipe cuida do resto.",
               f"👉 Enviar fotos, vídeos e o collab: {it['pagina']}\n👉 Não temos interesse: {it['recusa']}\nSe não quiser mais receber esses e-mails, é só nos avisar.",
               f"Um abraço,\n{it['assinatura']} | Equipe Áfricas Play\n{RODAPE}"]
    return (f"{it['primeiro']}, a matéria sobre {a} está no Áfricas. Vamos além?" if a != "vocês" else f"{it['primeiro']}, a pauta de vocês está no Áfricas. Vamos além?"), "\n\n".join(linhas), [it["link"], it["pagina"], it["recusa"]]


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


TEXTOS = {1: texto_grupo1, 2: texto_escola, 3: texto_modelo1, 4: texto_modelo1}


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
                  "local": {"type": "string"},
                  "perguntas": {"type": "array", "items": {"type": "string"}, "description": "3 perguntas curtas de entrevista para o canal do YouTube, tiradas da matéria."}},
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
            if not d.get("perguntas") and not d.get("evento"):
                print("Sem perguntas: fica de fora por enquanto:", p["nome"])
                continue
            token = secrets.token_urlsafe(10).replace("-", "x").replace("_", "y")[:14]
            novos.append({"grupo": 1, "email": em, "nome": p["nome"], "primeiro": primeiro_nome(p["nome"]),
                          "titulo": m.get("titulo", ""), "link": m.get("link", ""), "artista": d.get("artista", ""),
                          "evento": d.get("evento"), "nome_evento": d.get("nome_evento", ""), "data_evento": d.get("data_evento", ""),
                          "local": d.get("local", ""), "perguntas": (d.get("perguntas") or [])[:3], "token": token,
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
                                  "materia": it["titulo"], "artista": it["artista"], "link": it["link"],
                                  "redes": ["instagram", "facebook", "threads", "youtube"]})
    it["pagina_gravada"] = True


def por_na_fila(it, teste=False):
    assunto, texto, links = TEXTOS[it["grupo"]](it)
    para = "portalafricas@gmail.com" if teste else it["email"]
    if teste:
        assunto = f"[TESTE grupo {it['grupo']} — iria para {it['email']}] " + assunto
    nome = f"{datetime.now(SP).strftime('%Y-%m-%d')}-convite-g{it['grupo']}-{re.sub(r'[^a-z0-9]', '-', it['email'])[:40]}{'-teste' if teste else ''}.json"
    gravar(os.path.join(FILA, nome), {"para": para, "assunto": assunto, "texto": texto, "html": em_html(texto, links),
                                      "assinatura": it["assinatura"], "campanha": "convites", "grupo": it["grupo"], "teste": teste})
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
    gravar(ARQ, est)
    print(f"Rodada: {feitos} convite(s) na fila; {ultima_hora} na última hora (limite {POR_HORA}).")


def teste(grupo):
    est = ler(ARQ, {})
    it = next((x for x in est.get("itens", []) if x["grupo"] == grupo and x["status"] == "pendente"), None)
    if not it:
        print("Nenhum item pendente no grupo", grupo)
        return
    print("Teste do grupo", grupo, "com os dados de", it["email"], "->", por_na_fila(it, teste=True))


def ligar(grupo):
    est = ler(ARQ, {})
    est["ligado"][str(grupo)] = True
    gravar(ARQ, est)
    print("Grupo", grupo, "ligado.")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "rodar"
    if modo == "montar":
        montar()
    elif modo == "teste":
        teste(int(sys.argv[2]))
    elif modo == "ligar":
        ligar(int(sys.argv[2]))
    else:
        rodar()
