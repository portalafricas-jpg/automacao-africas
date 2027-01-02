"""Robô do Araraquara News (fase 1, 10/12/2026).

Lê as fontes de araraquara/fontes.json, o editor-chefe (Claude) dá nota e categoria, o redator reescreve
na linha editorial do Araraquara News (factual, local, antirracista) e o robô grava um RSS por categoria
em araraquara/feeds/<categoria>.xml, que o site lê. Usa as ferramentas do robô do Áfricas (robo.py),
mas com arquivos, regras e categorias próprios: um não mexe no outro.
"""
import html
import json
import os
import random
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin, urlparse

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import robo  # noqa: E402
import feed_app  # noqa: E402  feed do app (acumula as últimas matérias)
import feed_completo
import frase_quebrada  # noqa: E402  (22/12/2026)
import mesmo_fato as anti_repeticao  # noqa: E402  protocolo anti-repetição v2 (17/12/2026)
sys.path.insert(0, AQUI)
import olho  # noqa: E402  confere a foto antes de usar (22/12/2026)

RSS_GERAL_AN = "https://www.araraquaranews.com.br/noticias.xml"

CATEGORIAS = ["cotidiano", "esporte", "policial", "cultura", "politica", "regiao"]
PRIORIDADES = ["breaking", "alta", "media"]
TEMAS_FOTO = ["policia", "transito", "educacao", "saude", "prefeitura", "regiao", "emprego", "cidade", "nenhum"]
NOTA_MINIMA = 6
JANELA_HORAS = 6            # 29/12/2026: era 3 h; com rodadas atrasadas, matéria boa estava sendo descartada como velha
VALIDADE_HORAS = 6          # na fila, vale até 6 horas
TETO_DIA = 40               # no máximo 40 matérias por dia (breaking fora do teto; 30/12/2026: subiu de 30 para 40)
TETO_HORA = 4
HORA_INICIO = 6
MINUTO_PARTIDA = 2          # o robô do Áfricas parte em :02, :17, :32, :47 e aciona este junto
MINUTOS_PARA_PUBLICAR = 9
MAX_TRIAGEM = 50
SITE = "https://www.araraquaranews.com.br"
FUSO_SP = robo.FUSO_SP

ARQ_FONTES = os.path.join(AQUI, "fontes.json")
ARQ_LINHA = os.path.join(AQUI, "linha-editorial.md")
ARQ_BANCO = os.path.join(AQUI, "banco-fotos.json")
PASTA_ESTADO = os.path.join(AQUI, "estado")
PASTA_FEEDS = os.path.join(AQUI, "feeds")
ARQ_FILA = os.path.join(PASTA_ESTADO, "fila.json")
ARQ_VISTOS = os.path.join(PASTA_ESTADO, "vistos.json")
ARQ_PUBLICADAS = os.path.join(PASTA_ESTADO, "publicadas.json")
ARQ_PRIMEIRA = os.path.join(PASTA_ESTADO, "primeira-vez.json")
ARQ_BANCO_CACHE = os.path.join(PASTA_ESTADO, "banco-fotos-cache.json")
ARQ_RELATORIO = os.path.join(PASTA_ESTADO, "relatorio-hoje.json")
# matérias já prontas que chegam por e-mail (triagem_an.py) e do guia do Sesc (agenda_sesc.py), 10/12/2026
ARQS_PRONTAS = [os.path.join(PASTA_ESTADO, "fila-pronta-email.json"), os.path.join(PASTA_ESTADO, "fila-pronta-sesc.json")]
ARQ_PRONTAS_FEITAS = os.path.join(PASTA_ESTADO, "prontas-feitas.json")
VALIDADE_PRONTA_DIAS = 3

# Regra de fotos (Washington, 10/12/2026): pode usar foto de divulgação, rede social, colaboração ou de outra fonte.
# Só não usa a foto que é do próprio jornal (crédito g1, São Carlos Agora, Portal Morada, Araraquara Agora,
# "Arquivo Araraquara Agora" ou Willian Oliveira) nem foto ilustrativa de banco: nesses casos, foto do nosso Drive.
CREDITO_PROPRIO_JORNAL = re.compile(r"\bg1\b|globo|s[aã]o carlos agora|portal morada|araraquara agora|willian oliveira|tv tem|eptv|fala araraquara|fl[aá]vio fernandes", re.I)
CREDITO_ILUSTRATIVA = re.compile(r"ilustrativ|freepik|pixabay|shutterstock|adobe ?stock|istock|depositphotos|unsplash|pexels|canva|banco de imagens", re.I)
CREDITO_LIBERADO = re.compile(r"divulga[cç][aã]o|reprodu[cç][aã]o|redes? socia|instagram|facebook|colabora|arquivo pessoal|prefeitura|c[aâ]mara|governo|pol[ií]cia|assessoria|leitor|whatsapp|fala mat[aã]o|comando ?vp|jornal imparcial", re.I)
# Parceiros liberados (Washington, 17/12/2026): Fala Matão, Comando VP e Jornal Imparcial podem ter as fotos usadas,
# sempre com o crédito. Foto deles sem crédito escrito recebe o nome do site como crédito.
CREDITO_PARCEIROS = {"falamatao.com.br": "Fala Matão", "comandovp190.com.br": "Comando VP", "jornalimparcial.com.br": "Jornal Imparcial"}
# Na primeira leitura de uma página sem data, o que casar com isto entra mesmo assim (fatos de ontem que são prioridade).
FORCAR_PRIMEIRA_VEZ = re.compile(r"mesa diretora|comando da c[aâ]mara|presid[eê]ncia da c[aâ]mara", re.I)

log = robo.log
RELATORIO = []


def registrar(item, destino, detalhe=""):
    RELATORIO.append({"hora": datetime.now(FUSO_SP).strftime("%H:%M"), "link": item.get("link", ""), "titulo": (item.get("titulo_original") or item.get("titulo") or "")[:120],
                      "fonte": item.get("fonte_nome", ""), "categoria": item.get("categoria", ""), "destino": destino, "detalhe": detalhe[:200]})


def ler_pagina(fonte):
    """Página de notícias sem RSS: pega os links que casam com o padrão da fonte."""
    url, padrao = fonte["url"], fonte.get("padrao_link", "")
    try:
        pagina = robo.baixar(url)
    except Exception as e:
        log(f"  Erro ao ler {url}: {e}")
        return []
    itens, vistos = [], set()
    for href, texto in re.findall(r'<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', pagina, flags=re.S | re.I):
        link = urljoin(url, html.unescape(href))
        titulo = re.sub(r"\s+", " ", robo.decodificar(re.sub(r"<[^>]+>", " ", texto))).strip()
        if len(titulo) < 25:  # site que só tem foto no link: o título sai do endereço (ex.: /noticia/123/titulo-da-materia)
            pedaco = urlparse(link).path.rstrip("/").split("/")[-1]
            if pedaco.count("-") >= 4:
                titulo = pedaco.replace("-", " ").capitalize()
        if padrao and padrao not in link:
            continue
        if link in vistos or len(titulo) < 25 or urlparse(link).netloc != urlparse(url).netloc:
            continue
        vistos.add(link)
        itens.append({"titulo": titulo, "link": link, "data": None, "imagem": "", "descricao": ""})
    return itens[:25]


RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
PASTA_FOTOS_IG = os.path.join(AQUI, "materias", "instagram")


def ler_instagram(fonte):
    """Perfil comercial do Instagram (15/12/2026, pedido do Washington): lê os últimos posts pela consulta oficial
    business_discovery da Meta. Resolve os sites que bloqueiam o robô fora do Brasil (Prefeitura de Araraquara)."""
    import urllib.parse
    import urllib.request
    token, ig = os.environ.get("META_USER_TOKEN", ""), os.environ.get("IG_USER_ID", "")
    if not token or not ig:
        log(f"  Instagram {fonte.get('usuario')}: sem a chave da Meta neste robô.")
        return []
    def campos_de(com_capa):
        extra = "thumbnail_url," if com_capa else ""
        return (f"business_discovery.username({fonte['usuario']}){{media.limit(8){{caption,media_type,media_url,{extra}"
                f"permalink,timestamp,children{{media_type,media_url}}}}}}")
    dados = None
    for com_capa in (True, False):   # 29/12/2026 (Washington): vídeo de fonte policial entra com a capa; se a Meta recusar o campo, lê como antes
        url = f"https://graph.facebook.com/v21.0/{ig}?fields={urllib.parse.quote(campos_de(com_capa))}&access_token={urllib.parse.quote(token)}"
        try:
            dados = json.loads(urllib.request.urlopen(url, timeout=60).read())
            break
        except Exception as e:
            log(f"  Erro ao ler o Instagram @{fonte['usuario']}{' (com capa)' if com_capa else ''}: {str(e)[:150]}")
    if dados is None:
        return []
    itens = []
    for m in ((dados.get("business_discovery") or {}).get("media") or {}).get("data", []):
        legenda = (m.get("caption") or "").strip()
        if not legenda or not m.get("permalink"):
            continue
        if m.get("media_type") == "VIDEO":
            # regra do Washington (15/12/2026): vídeo de fonte não entra. 29/12/2026 (Washington, fontes policiais):
            # o texto do post é reescrito e a capa do vídeo vira a foto da matéria.
            capa = m.get("thumbnail_url")
            if fonte.get("categoria") == "policial" and capa:
                itens.append({"titulo": re.sub(r"\s+", " ", re.sub(r"[^\w\s.,;:!?()'\"%/\-–—ºª°$]", "", legenda.split("\n")[0])).strip()[:160] or legenda[:120],
                              "link": m["permalink"], "data": None, "imagem": capa, "descricao": legenda,
                              "ig": {"legenda": legenda, "fotos": [capa], "credito": fonte.get("credito") or "Divulgação"}})
                try:
                    itens[-1]["data"] = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
                except Exception:
                    pass
            continue
        linha1 = re.sub(r"[^\w\s.,;:!?()'\"%/\-–—ºª°$]", "", legenda.split("\n")[0]).strip()
        titulo = re.sub(r"\s+", " ", linha1)[:160] or legenda[:120]
        fotos = []
        for it in ((m.get("children") or {}).get("data") or [m]):
            if it.get("media_type") == "IMAGE" and it.get("media_url"):   # vídeo dentro de carrossel também fica de fora
                fotos.append(it["media_url"])
        if not fotos:
            continue
        try:
            data = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        except Exception:
            data = None
        itens.append({"titulo": titulo, "link": m["permalink"], "data": data, "imagem": fotos[0] if fotos else "",
                      "descricao": legenda, "ig": {"legenda": legenda, "fotos": fotos[:7],
                                                   "credito": fonte.get("credito") or "Divulgação"}})
    return itens


def fotos_instagram(link, fotos):
    """Copia as fotos do post para o repositório (o endereço do Instagram expira em poucos dias). Devolve os endereços."""
    import urllib.request
    codigo = re.sub(r"[^A-Za-z0-9_-]", "", link.rstrip("/").split("/")[-1]) or "post"
    pasta_rel = f"araraquara/materias/instagram/{datetime.now(FUSO_SP):%Y-%m-%d}-{codigo}"
    os.makedirs(os.path.join(os.path.dirname(AQUI), pasta_rel), exist_ok=True)
    urls = []
    for i, u in enumerate(fotos, 1):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            dados = urllib.request.urlopen(req, timeout=60).read()
            if len(dados) < 5000:
                continue
            with open(os.path.join(os.path.dirname(AQUI), pasta_rel, f"foto-{i}.jpg"), "wb") as f:
                f.write(dados)
            urls.append(RAW + pasta_rel + f"/foto-{i}.jpg")
        except Exception as e:
            log(f"  Foto {i} do Instagram não baixou: {str(e)[:100]}")
    return urls


# Araraquara Agora não é fonte nem entra por busca (Washington, 26/12/2026): fora de tudo, como se não existisse.
VEICULO_EXCLUIDO = re.compile(r"araraquara\s*agora|araraquaraagora", re.I)
ESPORTE_TEXTO = re.compile(r"sócio[- ]torcedor|s[oó]cio locomotiva|futebol|campeonato|paulist[aã]o|\bgol\b|partida|\bjogos?\b|atacante|zagueiro|goleiro", re.I)


# Tragédia fura qualquer filtro nas fontes de esporte (Washington, 30/12/2026, caso Diógenes)
TRAGEDIA = re.compile(r"\bmorr[ei]|\bmort[eoa]s?\b|desaparec|trag[eé]dia|acidente|naufr[aá]g|sobreviv|sepultad|vel[oó]rio|lancha", re.I)


def ler_fonte(fonte, rodada):
    livre = (lambda i: bool(TRAGEDIA.search(i["titulo"]))) if fonte.get("categoria") == "esporte" else (lambda i: False)
    if fonte.get("tipo") == "instagram":
        itens = ler_instagram(fonte)
    elif fonte.get("tipo") == "pagina":
        itens = ler_pagina(fonte)
    else:
        itens = robo.ler_fonte(fonte, rodada)
    if fonte.get("excluir"):  # ex.: coluna "História de Araraquara" do Araraquara Agora não entra
        r = re.compile(fonte["excluir"], re.I)
        for i in itens:
            if r.search(i["titulo"] + " " + i["link"]) and not livre(i):
                registrar(dict(i, fonte_nome=fonte.get("nome", "")), "filtro da fonte", "palavra excluída pela fonte")
        itens = [i for i in itens if livre(i) or not r.search(i["titulo"] + " " + i["link"])]
    if fonte.get("exigir"):
        r = re.compile(fonte["exigir"], re.I)
        for i in itens:
            if not livre(i) and not r.search(i["titulo"] + " " + i.get("descricao", "")):
                registrar(dict(i, fonte_nome=fonte.get("nome", "")), "filtro da fonte", "sem palavra exigida pela fonte")
        itens = [i for i in itens if livre(i) or r.search(i["titulo"] + " " + i.get("descricao", ""))]
    if fonte.get("categoria") != "esporte":  # esporte só das nossas fontes de esporte (Washington, 26/12/2026)
        itens = [i for i in itens if not ESPORTE_TEXTO.search(i["titulo"] + " " + i.get("descricao", ""))]
    itens = [i for i in itens if not VEICULO_EXCLUIDO.search(json.dumps({k: v for k, v in i.items() if k != "descricao"}, ensure_ascii=False, default=str))]
    return itens


# ---------------- Claude ----------------
FERRAMENTA_EDITOR = {
    "name": "avaliar_noticias",
    "description": "Registra a avaliação do editor-chefe para cada notícia nova.",
    "input_schema": {"type": "object", "properties": {"avaliacoes": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"},
        "nota": {"type": "integer", "minimum": 0, "maximum": 10},
        "categoria": {"type": "string", "enum": CATEGORIAS},
        "prioridade": {"type": "string", "enum": PRIORIDADES},
        "repetida": {"type": "boolean"},
        "motivo": {"type": "string"},
    }, "required": ["id", "nota", "categoria", "prioridade", "repetida", "motivo"]}}}, "required": ["avaliacoes"]},
}

FERRAMENTA_REDATOR = {
    "name": "entregar_materia",
    "description": "Entrega a matéria reescrita (ou a recusa).",
    "input_schema": {"type": "object", "properties": {
        "aprovada": {"type": "boolean"},
        "motivo": {"type": "string"},
        "titulo": {"type": "string", "description": "até 60 caracteres"},
        "linha_fina": {"type": "string", "description": "até 350 caracteres"},
        "corpo_html": {"type": "string", "description": "HTML só com h2, p, strong e a href dos links úteis; sem crédito ao site de origem; sem chamada \"mais informações\" para outro site"},
        "tema_foto": {"type": "string", "enum": TEMAS_FOTO, "description": "tema da foto de reserva, caso a foto original não possa ser usada"},
        "cidade_do_fato": {"type": "string", "description": "cidade onde o fato aconteceu, exatamente como no texto original (ex.: São Carlos, Araraquara, Corumbataí)"},
    }, "required": ["aprovada", "motivo"]},
}

INSTRUCAO_EDITOR = """

## Sua função agora: EDITOR-CHEFE do Araraquara News (decide, não escreve)
Para cada notícia nova (título e resumo), dê nota de 0 a 10 pela régua da linha editorial acima, a categoria,
a prioridade e diga se é repetida (mesmo fato de outra notícia da lista ou de matéria do portal dos últimos 3 dias;
só não é repetida se trouxer fato novo de verdade). CRIME vai SEMPRE para policial, de qualquer cidade (o título diz a cidade):
assalto, roubo, furto, homicídio, facada, tiro, violência contra a mulher, tráfico, prisão, operação policial.
ACIDENTE NÃO É CASO DE POLÍCIA: acidente em rodovia ou estrada vai para regiao; acidente dentro de Araraquara vai para cotidiano
(só vai para policial se envolver crime, como motorista embriagado preso ou fuga sem socorro, e só em Araraquara);
acidente em outra cidade vai para regiao. Os outros fatos de fora de Araraquara vão para regiao (nunca cotidiano, politica ou cultura);
esporte mantém a categoria esporte. Notícias marcadas [SEMPRE] são da Câmara ou da Prefeitura de
Araraquara: entram sempre, nota mínima 7. Notícias marcadas [REGIÃO-OFICIAL] vêm de prefeituras e
câmaras das outras cidades: filtre pela seção "Prefeituras e câmaras da região". Notícias marcadas [SÓ FATOS] (ex.: GCM Araraquara)
só entram se forem CASO FACTUAL: ocorrência, prisão, flagrante, apreensão, resgate, atendimento de emergência, operação.
Campanha, conscientização, palestra, data comemorativa, homenagem, dica, orientação, divulgação institucional ou balanço
genérico = nota 0. Notícias marcadas [CLUBE] são dos quatro grandes de São Paulo (perfil oficial do clube ou busca):
só entra FATO: resultado, placar, próximo jogo (data, horário, adversário, escalação, onde assistir), contratação, negociação de contratação (operação, proposta, acerto; 29/12/2026, Washington) ou
renovação anunciada, saída confirmada, título, lesão grave de titular. Meme, propaganda, produto, camisa, aniversário, homenagem,
campanha, sorteio, bastidor, rumor, "interesse", opinião e política interna do clube = nota 0.
ESPORTE, REGRAS QUE NÃO PODEM FALHAR (30/12/2026, Washington): 1) esporte dos quatro grandes NÃO precisa ter ligação com Araraquara:
nunca dê nota 0 por isso. 2) A fonte NÃO precisa ser o perfil oficial do clube: jornal ou site de esporte serve, desde que o título
traga fato confirmado ("anuncia", "contrata", "renova", "recusa proposta", "acerta a venda", "vence", "empata"). 3) FERROVIÁRIA e Guerreiras Grenás: contratação,
empréstimo, renovação, saída, jogo, resultado, convocação e tabela valem nota 8, venha de onde vier. 4) Futebol FEMININO dos quatro grandes vale igual
ao masculino. 5) Só estes clubes entram: Ferroviária, Corinthians, Palmeiras, Santos e São Paulo; ex-jogador deles em outro clube não entra.
TRAGÉDIA COM JOGADOR, TÉCNICO OU ATLETA DE QUALQUER TIME OU ESPORTE, do Brasil ou de fora (morte, desaparecimento ou acidente grave dele ou da família; profissional, feminino, base ou ex-jogador conhecido):
nota 9, prioridade breaking, categoria esporte, aconteça onde acontecer (caso Diógenes, do Santos, 29/12/2026). Não é bastidor nem vida pessoal. TRAGÉDIA FURA QUALQUER REGRA de clube ou de cidade.
Com cuidado: só fato confirmado por polícia, bombeiros, hospital, clube ou família; "morte" em sentido figurado, briga, lesão comum e aniversário de morte não são tragédia.
Fato novo do mesmo caso (jogador encontrado, prisão, velório) entra de novo; reação de famoso e repercussão, não.
POLÍCIA, REGRA QUE NÃO PODE FALHAR: prisão, apreensão, furto, roubo, agressão, arma, droga ou morte violenta em Araraquara vale no mínimo 8; em cidade da
região de governo, no mínimo 7. Não baixe a nota por ser caso pequeno. Atenção a cidades de mesmo nome em outro estado (Santa Lúcia em Alagoas): essas são nota 0.
6) Se várias notícias da lista contam o mesmo fato, UMA tem de entrar (a de título mais completo) e só as outras são repetidas. Use a ferramenta avaliar_noticias."""

# Fim de semana (Washington, 19/12/2026): sábado e domingo o site e o app ficam mais leves, com mais espaço para
# esporte, cultura, cinema e música, para manter o volume diário. Urgência (acidente grave, falecimento) não muda.
NOTA_MINIMA_FIM_DE_SEMANA = 5
CATEGORIAS_FIM_DE_SEMANA = {"esporte", "cultura"}
AVISO_FIM_DE_SEMANA = (" (FIM DE SEMANA: dê espaço maior a esporte, cultura, cinema e música; esporte e cultura úteis entram com nota 5 ou mais."
                       " Fofoca, bastidor e rumor continuam nota 0. Acidente grave e falecimento seguem com a urgência de sempre.)")


def fim_de_semana():
    return datetime.now(FUSO_SP).weekday() >= 5

INSTRUCAO_REDATOR = """

## Sua função agora: REDATOR do Araraquara News
Reescreva a notícia original seguindo a linha editorial acima à risca: factual, útil, local, antirracista.
A decisão de publicar já foi tomada. ESPORTE da Ferroviária, Corinthians, Palmeiras, Santos e São Paulo (masculino e feminino) é
pauta do portal e NÃO precisa ter ligação com Araraquara: nunca recuse por isso (30/12/2026). Também não recuse porque a página
traz chamadas de outras notícias, bastidor junto ou valor convertido de moeda: escreva só o fato confirmado e deixe o resto de fora.
Negociação, acerto ou empréstimo ainda sem anúncio oficial TAMBÉM É PUBLICADO (regra do Washington, 29/12/2026): não recuse; diga no título
ou na linha fina que falta o anúncio oficial e não afirme como concluído. Recuse somente se o texto original não tiver informação suficiente
(o quê, quem, onde, quando), se for publicidade ou artigo de opinião. Não invente nada. Confira os limites
(título 60, linha fina 350, corpo 3.500 caracteres). Escolha tema_foto: policia, educacao, saude, prefeitura,
regiao, emprego, cidade ou nenhum (esporte e cultura = nenhum).
NUNCA troque a cidade do fato: se o original fala de São Carlos, a matéria é de São Carlos. Não escreva "Araraquara"
se o fato não aconteceu em Araraquara. Informe a cidade em cidade_do_fato.
tema_foto: policia só para crime, prisão ou ação policial; acidente de trânsito, rodovia, estrada interditada = transito
(serve para qualquer cidade); cidade, prefeitura,
saude, educacao e emprego só para fatos em Araraquara; fato de outra cidade = nenhum.
NUNCA copie frases nem trechos do texto original: reescreva tudo com as suas palavras, no formato do Araraquara News (pirâmide invertida, linguagem de jornal local, serviço no fim). Texto copiado na íntegra é recusado.
Não termine a matéria com rodapé ou chamada tipo "Quer mais informações? Acesse o site da Câmara", "site oficial", "leia mais no site" ou "para saber mais, acesse". Fonte e link só dentro do texto, quando for indispensável (ex.: link de inscrição, ingresso ou documento). Nunca mande o leitor para outro site no fim da matéria; o texto precisa estar completo sem isso.
NUNCA copie o rodapé do site de origem (privacidade, cookies, "site de origem", "leia mais em") nem ponha link para o site de origem: o leitor fica no Araraquara News.
A linha fina é obrigatória: uma ou duas frases completas (80 a 350 caracteres) com a informação mais útil que não coube no título. Entregue com a ferramenta entregar_materia."""


# Notas que não dependem da opinião da IA (Washington, 30/12/2026): ela dava 0 a renovação do Palmeiras e nota boa a contratação do Grêmio.
_CLUBES = r"(?:ferrovi[aá]ria|guerreiras gren[aá]s?|corinthians|palmeiras|santos|s[aã]o paulo)"
_FATO = r"(?:anuncia|oficializa|contrata|renova|acerta|vende|empresta|vence|empata|perde|goleia|confirma|recusa)"
_CLUBE_FAZ = re.compile(rf"^\W*(?:o\s+|a\s+)?{_CLUBES}(?:\s+fc)?\b.{{0,30}}?\b(?:{_FATO}|fecha a contrata[cç][aã]o)\b", re.I)
_COM_CLUBE = re.compile(rf"\b(?:renova|acerta|assina)\b.{{0,25}}?\b(?:com|pelo)\s+(?:o\s+|a\s+)?{_CLUBES}\b", re.I)
_MERCADO = re.compile(r"\b(?:anuncia|contrata|renova|acerta|oficializa|refor[cç]o)\b", re.I)
_CLUBE_ATUAL = re.compile(rf"(?<!ex-)(?<!ex )\b{_CLUBES}\b", re.I)
_NAO_ESPORTE_FATO = re.compile(r"ingresso|s[oó]cio|avanti|retrospectiva|basquete|nbb|nbl|futsal|camis|patroc|elei[cç][aã]o|presidente|dire[cç]|departament|"
                               r"comiss[aã]o|superintendente|preparador|mudan[cç]as|enquete|opini|2008|prefeitura|governo|estado de|\bpm\b|pol[ií]cia|xar[aá]", re.I)
_CIDADE_CRIME = re.compile(r"am[eé]rico brasiliense|boa esperan[cç]a do sul|borborema|dobrada|gavi[aã]o peixoto|ibitinga|it[aá]polis|mat[aã]o|motuca|"
                           r"nova europa|rinc[aã]o|tabatinga|taquaritinga|trabiju|ibat[eé]", re.I)
_NAO_CRIME = re.compile(r"campanha|palestra|balan[cç]o|sa[ií]da (?:tempor[aá]ria|de fim)|autoriza|loteria|nota de|\bSC\b|\bAL\b|\bPA\b", re.I)


def nota_certa(titulo, categoria, nota):
    """Devolve (nota, categoria, motivo) com o piso das regras fixas; motivo vazio = ficou a nota do editor."""
    t = titulo or ""
    if categoria == "esporte" and not TRAGEDIA.search(t) and not _NAO_ESPORTE_FATO.search(t):
        if _CLUBE_FAZ.search(t) or _COM_CLUBE.search(t):
            piso = 8 if re.search(r"ferrovi|guerreira", t, re.I) else 6
            if nota < piso:
                return piso, categoria, "fato confirmado de clube nosso"
        elif _MERCADO.search(t) and not _CLUBE_ATUAL.search(t) and nota and not re.search(r"araraquara|\baba\b|sesi|uniara", t, re.I):
            return 0, categoria, "mercado de clube que não é nosso"
    if CRIME.search(t) and not _NAO_CRIME.search(t):
        piso = 8 if re.search(r"araraquara", t, re.I) else 7 if _CIDADE_CRIME.search(t) else 0
        if nota < piso:
            return piso, "policial", "crime em Araraquara ou na região"
    return nota, categoria, ""


def editor_chefe(linha, noticias, recentes):
    lista = "\n".join(f"{n['id']}. {'[SEMPRE] ' if n.get('sempre') else ''}{'[REGIÃO-OFICIAL] ' if n.get('regional') else ''}{'[SÓ FATOS] ' if n.get('so_fatos') else ''}{'[CLUBE] ' if n.get('clube') else ''}{n['titulo']} | {n.get('descricao', '')[:250]}" for n in noticias)
    portal = "\n".join(f"- {r.get('titulo_original') or r.get('titulo')}" for r in recentes[-120:]) or "nenhuma"
    aviso = AVISO_FIM_DE_SEMANA if fim_de_semana() else ""
    pedido = (f"DATA DE HOJE: {datetime.now(FUSO_SP):%d/%m/%Y %H:%M}{aviso}\n\nNOTÍCIAS NOVAS:\n{lista}\n\n"
              f"MATÉRIAS DO PORTAL NOS ÚLTIMOS 3 DIAS:\n{portal}")
    r = robo.enviar_claude(INSTRUCAO_EDITOR, pedido, FERRAMENTA_EDITOR, fixo=linha)
    return {a.get("id"): a for a in r.get("avaliacoes", []) if isinstance(a, dict)}


def sobreposicao_copia(texto_novo, texto_original, n=8):
    """Parte das sequências de n palavras do texto novo que já aparecem igual no original (0 a 1)."""
    def palavras(t):
        return re.findall(r"\w+", re.sub(r"<[^>]+>", " ", t or "").lower())
    a, b = palavras(texto_novo), palavras(texto_original)
    if len(a) < n or len(b) < n:
        return 0.0
    gramas_b = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    iguais = sum(1 for i in range(len(a) - n + 1) if tuple(a[i:i + n]) in gramas_b)
    return iguais / max(1, len(a) - n + 1)


def sem_aspas(t):
    """Fala entre aspas e nome próprio de programa têm de sair iguais: não contam como cópia (30/12/2026)."""
    return re.sub(r"[\"“][^\"”]{0,600}[\"”]", " ", html.unescape(re.sub(r"<[^>]+>", " ", t or "")))


def trechos_copiados(texto_novo, texto_original, n=8):
    """Frases do texto novo que repetem a fonte, para o redator saber o que refazer."""
    fora = []
    for f in re.split(r"(?<=[.!?])\s+|\n+", sem_aspas(texto_novo)):
        if sobreposicao_copia(f, texto_original, n) > 0:
            fora.append(re.sub(r"\s+", " ", f).strip()[:300])
    return fora[:12]


def redator(linha, noticia, refazer=None):
    pedido = (f"Veículo de origem: {noticia['veiculo']}\nLink: {noticia['link']}\nData: {noticia['data_texto']}\n"
              f"Título original: {noticia['titulo']}\nLinks úteis: {json.dumps(noticia['links_uteis'], ensure_ascii=False)}\n\n"
              f"Texto original:\n{noticia['texto'][:10000]}")
    if refazer:
        pedido += ("\n\nSUA VERSÃO ANTERIOR FOI RECUSADA porque estas frases repetem a fonte quase palavra por palavra:\n- " + "\n- ".join(refazer) +
                   "\nEscreva a matéria de novo, inteira: mude a construção das frases e a ordem das informações. Mantenha todos os fatos, "
                   "nomes, datas, horários, endereços e valores exatos. Fala de pessoa entre aspas fica igual.")
    return robo.enviar_claude(INSTRUCAO_REDATOR, pedido, FERRAMENTA_REDATOR, fixo=linha)


# ---------------- Fotos ----------------
def foto_proibida(credito, link, imagem, categoria=""):
    if not imagem:
        return "sem foto"
    c = credito or ""
    if robo.PALAVRAS_IA.search(c):
        return "foto feita ou mexida por inteligência artificial"
    if VEICULO_EXCLUIDO.search(imagem + " " + (link or "") + " " + c):
        return "foto do Araraquara Agora (fora de tudo)"
    if categoria == "falecimento" and not CREDITO_PROPRIO_JORNAL.search(c):
        return ""  # nota de falecimento: a foto vem da família ou da funerária
    if "portalmorada" in urlparse(link or "").netloc.lower() and not (CREDITO_LIBERADO.search(c) and not CREDITO_PROPRIO_JORNAL.search(re.sub(CREDITO_LIBERADO, "", c))):
        return "foto de matéria do Portal Morada sem crédito de divulgação ou rede social (Washington, 26/12)"
    if CREDITO_ILUSTRATIVA.search(c):
        return f"foto ilustrativa ({c})"
    if CREDITO_LIBERADO.search(c) and not CREDITO_PROPRIO_JORNAL.search(re.sub(CREDITO_LIBERADO, "", c)):
        return ""  # divulgação, rede social, colaboração, órgão público: pode usar
    if CREDITO_PROPRIO_JORNAL.search(c):
        return f"foto do próprio jornal ({c})"
    dominio = urlparse(link).netloc.lower()
    if dominio.endswith("gov.br") or dominio.endswith("leg.br"):
        return ""
    if not c.strip() and "araraquaraagora.com" in urlparse(link).netloc:
        return "foto sem crédito do Araraquara Agora (é do próprio site)"
    if not c.strip() and "falaararaquara.com" in (dominio + " " + urlparse(imagem).netloc.lower()):      # Washington, 28/12/2026
        return "foto sem crédito do Fala Araraquara (pode ser do próprio site)"
    # 10/12/2026 (Washington, caso do acidente no Parque Delta): foto sem crédito hospedada no próprio jornal é do jornal
    # (São Carlos Agora, Portal Morada, Araraquara Agora, g1/Globo, EPTV): não usa e nunca vira "Divulgação"
    host_foto = urlparse(imagem).netloc.lower()
    if not c.strip() and re.search(r"saocarlosagora|portalmorada|araraquaraagora|globo|g1\.|eptv|tvtem", host_foto):
        return f"foto sem crédito hospedada no próprio jornal ({host_foto})"
    if not c.strip():
        # Sem crédito pode usar (Washington, 10/12/2026), MENOS foto de arquivo do próprio site: quando o endereço
        # da foto tem uma data mais de 30 dias antes da matéria (ex.: São Carlos Agora reaproveita foto de setembro).
        dm = re.search(r"/(20\d{2})/(\d{1,2})/", imagem)
        dl = re.search(r"/(20\d{2})/(\d{1,2})/(\d{1,2})/", link) or re.search(r"/(20\d{2})/(\d{1,2})/", link)
        if dm:
            foto_mes = int(dm.group(1)) * 12 + int(dm.group(2))
            ref = (int(dl.group(1)) * 12 + int(dl.group(2))) if dl else (datetime.now(FUSO_SP).year * 12 + datetime.now(FUSO_SP).month)
            if ref - foto_mes >= 2 or (ref - foto_mes == 1 and not dl):
                return "foto de arquivo do próprio site (sem crédito e antiga)"
        return ""
    return robo.foto_nao_pode(c, "", link, False, imagem)


CIDADES_CONHECIDAS = ["araraquara", "sao carlos", "matao", "americo", "ibate", "ibitinga", "itapolis", "taquaritinga", "bueno de andrada",
                      "rincao", "motuca", "dobrada", "trabiju", "borborema", "tabatinga", "gaviao", "nova europa", "boa esperanca",
                      "santa lucia", "santa ernestina", "fernando prestes", "candido rodrigues"]


def _sem_acento(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")


def fotos_do_banco(tema, agora):
    """Lista as fotos (endereço e nome do arquivo) das pastas do Drive do tema ('qualquer pessoa com o link')."""
    cache = robo.ler_json(ARQ_BANCO_CACHE, {})
    if tema in cache and cache[tema].get("dia") == agora.date().isoformat() and cache[tema]["fotos"] \
            and isinstance(cache[tema]["fotos"][0], dict):
        return cache[tema]["fotos"]
    fotos = []
    extras = []
    try:
        import drive_an
        if drive_an.pastas_biblioteca().get(tema):
            extras = [drive_an.pastas_biblioteca()[tema]]
    except Exception:
        pass
    for pasta in robo.ler_json(ARQ_BANCO, {}).get(tema, []) + extras:
        try:
            pagina = robo.baixar(f"https://drive.google.com/embeddedfolderview?id={pasta}#grid")
            achados = re.findall(r'id="entry-([A-Za-z0-9_-]{20,})".*?flip-entry-title">(.*?)<', pagina, re.S)
            if not achados:
                achados = [(i, "") for i in dict.fromkeys(re.findall(r"/file/d/([A-Za-z0-9_-]{20,})", pagina))]
            fotos += [{"url": f"https://lh3.googleusercontent.com/d/{i}", "nome": html.unescape(n)} for i, n in achados]
        except Exception as e:
            log(f"  Banco de fotos ({tema}) não abriu: {e}")
    if fotos:
        cache[tema] = {"dia": agora.date().isoformat(), "fotos": fotos}
        robo.salvar_json(ARQ_BANCO_CACHE, cache)
    else:
        log(f"  Banco de fotos ({tema}): nenhuma foto encontrada na pasta.")
    return fotos


def imagem_abre(url):
    """Confere se o endereço da foto abre de verdade (o site não aceita foto quebrada)."""
    if not url.startswith("http"):
        return False
    try:
        req = robo.urllib.request.Request(url, headers={"User-Agent": robo.NAVEGADORES[0]}, method="GET")
        with robo.urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200 and r.headers.get("content-type", "").startswith("image")
    except Exception:
        return False


ARQ_BIBLIOTECA = os.path.join(AQUI, "biblioteca", "indice.json")
TEMAS_BIBLIOTECA = ("prefeitura", "saude", "educacao", "cidade", "emprego", "regiao")  # lugares e serviços; nunca crime ou acidente
MAX_POR_ASSUNTO = 30


def guardar_na_biblioteca(m):
    """Regra (Washington, 10/12/2026): toda foto liberada de matéria nova entra na biblioteca do Araraquara News,
    separada por tema e cidade, para termos sempre fotos novas e atualizadas."""
    if not m.get("imagem") or "googleusercontent.com/d/" in m["imagem"] or m.get("credito_imagem") == "Arquivo Araraquara News":
        return
    if m.get("tema_foto") in ("policia", "transito") or m.get("categoria") == "policial":
        return  # foto de crime e de acidente não é gravada (Washington, 10/12/2026)
    bib = robo.ler_json(ARQ_BIBLIOTECA, {"regras": "Fotos liberadas das matérias do Araraquara News, por tema e cidade. "
                                         "Foto de crime e de acidente não é gravada.", "itens": {}})
    tema = m.get("tema_foto") or "nenhum"
    cidade = m.get("cidade_do_fato") or ""
    chave = f"{tema}|{_sem_acento(cidade) or 'sem-cidade'}"
    lista = bib["itens"].setdefault(chave, [])
    # 23/12/2026 (Washington): guardar TODAS as fotos da matéria, sem limite; só as repetidas ficam de fora
    fotos = [m["imagem"]] + [f for f in (m.get("fotos") or []) if f != m["imagem"]]
    for url in fotos:
        if not url or any(f["url"] == url for f in lista):
            continue
        lista.append({"url": url, "credito": m.get("credito_imagem", ""), "titulo": m.get("titulo", ""),
                      "link": m.get("link", ""), "data": m.get("publicado_em", "")[:10]})
        # cópia no Drive, pasta "Biblioteca Araraquara News/<tema>", com cidade e assunto no nome do arquivo
        try:
            import drive_an
            nome = re.sub(r"[^a-z0-9]+", "-", _sem_acento(f"{tema} {cidade} {m.get('titulo', '')} {len(lista)}")).strip("-")
            if drive_an.gravar_foto(url, tema, nome):
                log(f"  Foto guardada no Drive (Biblioteca Araraquara News/{tema}).")
        except Exception as e:
            log(f"  Drive: não guardou a foto ({str(e)[:80]}).")
    os.makedirs(os.path.dirname(ARQ_BIBLIOTECA), exist_ok=True)
    robo.salvar_json(ARQ_BIBLIOTECA, bib)


def foto_da_biblioteca(tema, cidade, usadas, titulo=""):
    if tema not in TEMAS_BIBLIOTECA or not cidade:
        return None
    bib = robo.ler_json(ARQ_BIBLIOTECA, {"itens": {}})
    livres = [f for f in reversed(bib["itens"].get(f"{tema}|{_sem_acento(cidade)}", []))
              if f["url"] not in usadas and not (tema == "emprego" and "araraquaraagora" in f["url"])  # regra de 17/12/2026
              and imagem_abre(f["url"])][:6]
    if livres and titulo:   # 22/12/2026: olha as fotos e só usa se combinar com a matéria
        escolhida = olho.melhor_foto(titulo, [f["url"] for f in livres])
        if escolhida is not None:
            livres = [f for f in livres if f["url"] == escolhida]
    return (livres[0]["url"], livres[0].get("credito") or "Arquivo Araraquara News") if livres else None


def tema_pelo_titulo(titulo, tema, categoria):
    """O redator às vezes devolve "nenhum" numa matéria que tem foto no banco (carreta em chamas, esfaqueado): o título decide (30/12/2026)."""
    if tema not in ("nenhum", None, "") or categoria in ("esporte", "cultura"):
        return tema
    if re.search(r"acidente|colis|carreta|caminh|capot|atropel|rodovia|SP-\d|BR-\d|interdit|tr[aâ]nsito", titulo or "", re.I):
        return "transito"
    if CRIME.search(titulo or "") or categoria == "policial":
        return "policia"
    if re.search(r"sa[uú]de|hospital|vacin|dengue|UPA\b", titulo or "", re.I):
        return "saude"
    if re.search(r"escola|aluno|matr[ií]cula|creche", titulo or "", re.I):
        return "educacao"
    return "regiao" if categoria == "regiao" else "cidade"


def foto_reserva(tema, usadas, agora, cidade="", titulo=""):
    """Escolhe a foto do banco: nunca uma com nome de outra cidade; prefere a que tem palavras do título no nome."""
    if tema not in TEMAS_FOTO or tema == "nenhum":
        return ""
    cid = _sem_acento(cidade)
    palavras = {w for w in re.findall(r"[a-z]{4,}", _sem_acento(titulo))}
    boas = []
    catalogo = robo.ler_json(os.path.join(AQUI, "biblioteca", "catalogo.json"), {}).get(tema, {})
    for f in fotos_do_banco(tema, agora):
        if catalogo.get(f["url"].rsplit("/", 1)[-1], {}).get("serve") is False:
            continue  # reprovada na limpeza do banco (araraquara/limpar_banco.py)
        nome = _sem_acento(f["nome"]).replace("-", " ").replace("_", " ")
        if any(c in nome and c not in cid for c in CIDADES_CONHECIDAS):
            continue  # foto com nome de outra cidade (ex.: pedágio de Bueno de Andrada num acidente em São Carlos)
        pontos = len(palavras & set(re.findall(r"[a-z]{4,}", nome))) + (2 if cid and cid in nome else 0)
        boas.append((pontos, f["url"] not in usadas, random.random(), f["url"]))
    abertas = [b[3] for b in sorted(boas, reverse=True)[:24] if imagem_abre(b[3])]  # pula o que não é foto ou não abre
    if titulo:   # 22/12/2026: olha as fotos em vez de sortear; até quatro grupos de seis
        for grupo in (abertas[:6], abertas[6:12], abertas[12:18], abertas[18:24]):
            escolhida = olho.melhor_foto(titulo, grupo) if grupo else ""
            if escolhida is None:
                return abertas[0]
            if escolhida:
                return escolhida
        return ""
    return abertas[0] if abertas else ""


# ---------------- Ajuste final (17/12/2026, Washington) ----------------
# 1) Crime vai SEMPRE para policial, de qualquer cidade (o editor às vezes manda para região).
# 2) Nada de rodapé do site de origem no texto: privacidade, cookies, "site de origem", "leia mais em", links para a fonte.
CRIME = re.compile(r"\b(pres[oa]s?|prende[mu]?|pris[ãa]o|tr[áa]fico|traficante|assalt\w*|roub\w*|furt\w*|homic[íi]dio|assassin\w*|"
                   r"esfaque\w*|facada|baleado|tiros?|opera[çc][ãa]o policial|apreendid\w*|flagrante|estupro|"
                   r"viol[êe]ncia dom[ée]stica|medida protetiva|mandado de pris[ãa]o|latroc[íi]nio)\b", re.I)
RODAPE = re.compile(r"privacidade|cookies|site de origem|termos de uso|leia (mais|tamb[ée]m) (em|no)|publicado originalmente|"
                    r"com informa[çc][õo]es d[eo] site|reprodu[çc][ãa]o (do|da) site", re.I)


# Vídeo do parceiro (Washington, 17/12/2026: "sempre faça isso"): matéria de jogo da Ferroviária usa como capa
# a foto da capa do vídeo da equipe De Bate e Pronto (canal @debateepronto, parceiro que transmite os jogos)
# e põe o vídeo em destaque logo depois do primeiro parágrafo. Sem vídeo do jogo no canal, segue a foto normal.
CANAL_PARCEIRO = "https://www.youtube.com/@debateepronto"
ARQ_CANAL_PARCEIRO = os.path.join(PASTA_ESTADO, "canal-parceiro.json")
PALAVRAS_FRACAS = {"ferroviaria", "ferroviario", "guerreiras", "grenas", "locomotiva", "araraquara", "contra",
                   "final", "feminino", "feminina", "paulista", "paulistao", "empate", "empatam", "vence", "vitoria",
                   "derrota", "perde", "jogo", "decide", "decidem", "titulo", "campeonato", "partida", "domingo"}


def video_do_parceiro(m):
    texto = _sem_acento(f"{m.get('titulo', '')} {m.get('linha_fina', '')}").lower()
    if m.get("categoria") != "esporte" or "ferrovi" not in texto or "youtube.com/embed" in (m.get("corpo_html") or ""):
        return None
    try:
        canal = robo.ler_json(ARQ_CANAL_PARCEIRO, {}).get("channel_id")
        if not canal:
            achado = re.search(r'"(?:channelId|externalId)":"(UC[\w-]{22})"', robo.baixar(CANAL_PARCEIRO))
            if not achado:
                return None
            canal = achado.group(1)
            robo.salvar_json(ARQ_CANAL_PARCEIRO, {"channel_id": canal, "handle": "@debateepronto"})
        xml = robo.baixar(f"https://www.youtube.com/feeds/videos.xml?channel_id={canal}")
    except Exception as e:
        log(f"  Vídeo do parceiro: canal não abriu ({e}).")
        return None
    chave = {w for w in re.findall(r"[a-z]{5,}", texto) if w not in PALAVRAS_FRACAS}
    limite = datetime.now(timezone.utc) - timedelta(days=4)
    for bloco in xml.split("<entry>")[1:]:
        vid = re.search(r"<yt:videoId>([\w-]{11})</yt:videoId>", bloco)
        tit = re.search(r"<title>(.*?)</title>", bloco, re.S)
        pub = re.search(r"<published>(.*?)</published>", bloco)
        if not (vid and tit and pub):
            continue
        if datetime.fromisoformat(pub.group(1).replace("Z", "+00:00")) < limite:
            continue
        t_video = _sem_acento(html.unescape(tit.group(1))).lower()
        if "ferrovi" in t_video and chave & set(re.findall(r"[a-z]{5,}", t_video)):
            return vid.group(1), html.unescape(tit.group(1)).strip()
    return None


def guardar_capa_video(vid):
    """O site não aceita a foto direto do YouTube (17/12/2026: matéria saiu sem imagem). Baixa a capa do vídeo,
    guarda no repositório e devolve o endereço do GitHub, que o site já aceita (como as fotos das pautas)."""
    pasta = os.path.join(AQUI, "materias", "capas-video")
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, f"{vid}.jpg")
    if not os.path.exists(destino):
        for nome in ("maxresdefault", "hqdefault"):
            try:
                req = robo.urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/{nome}.jpg", headers={"User-Agent": robo.NAVEGADORES[0]})
                with robo.urllib.request.urlopen(req, timeout=30) as r:
                    dados = r.read()
                if len(dados) > 5000:
                    open(destino, "wb").write(dados)
                    break
            except Exception:
                continue
        else:
            return ""
    return f"https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/materias/capas-video/{vid}.jpg"


# 23/12/2026 (Washington): vídeos dos canais da TV Ferroviária e das Guerreiras Grenás entram do mesmo jeito
# (matéria com o vídeo incorporado e a capa do vídeo). Só matérias de futebol da Ferroviária ou das Guerreiras.
CANAIS_TV = [
    {"handle": "https://www.youtube.com/@tvferroviaria", "arq": os.path.join(PASTA_ESTADO, "canal-tvferroviaria.json"),
     "credito": "Reprodução / TV Ferroviária", "nome": "TV Ferroviária"},
    {"handle": "https://www.youtube.com/@GuerreirasTV", "arq": os.path.join(PASTA_ESTADO, "canal-guerreirastv.json"),
     "credito": "Reprodução / Guerreiras TV", "nome": "Guerreiras TV"},
]


def video_de_canal(m, canal_cfg):
    texto = _sem_acento(f"{m.get('titulo', '')} {m.get('linha_fina', '')}").lower()
    if m.get("categoria") != "esporte" or not re.search(r"ferrovi|guerreira", texto) or "youtube.com/embed" in (m.get("corpo_html") or ""):
        return None
    try:
        canal = robo.ler_json(canal_cfg["arq"], {}).get("channel_id")
        if not canal:
            achado = re.search(r'"(?:channelId|externalId)":"(UC[\w-]{22})"', robo.baixar(canal_cfg["handle"]))
            if not achado:
                return None
            canal = achado.group(1)
            robo.salvar_json(canal_cfg["arq"], {"channel_id": canal, "handle": canal_cfg["handle"]})
        xml = robo.baixar(f"https://www.youtube.com/feeds/videos.xml?channel_id={canal}")
    except Exception as e:
        log(f"  Vídeo de {canal_cfg['nome']}: canal não abriu ({e}).")
        return None
    chave = {w for w in re.findall(r"[a-z]{5,}", texto) if w not in PALAVRAS_FRACAS}
    limite = datetime.now(timezone.utc) - timedelta(days=4)
    for bloco in xml.split("<entry>")[1:]:
        vid = re.search(r"<yt:videoId>([\w-]{11})</yt:videoId>", bloco)
        tit = re.search(r"<title>(.*?)</title>", bloco, re.S)
        pub = re.search(r"<published>(.*?)</published>", bloco)
        if not (vid and tit and pub):
            continue
        if datetime.fromisoformat(pub.group(1).replace("Z", "+00:00")) < limite:
            continue
        t_video = _sem_acento(html.unescape(tit.group(1))).lower()
        if chave & set(re.findall(r"[a-z]{5,}", t_video)):
            return vid.group(1), html.unescape(tit.group(1)).strip()
    return None


def aplicar_video_parceiro(m):
    achado = video_do_parceiro(m)
    credito, nome = "Reprodução / De Bate e Pronto", "De Bate e Pronto"
    if not achado:
        for canal in CANAIS_TV:
            achado = video_de_canal(m, canal)
            if achado:
                credito, nome = canal["credito"], canal["nome"]
                break
    if not achado:
        return m
    vid, titulo_video = achado
    capa = guardar_capa_video(vid)
    if not capa:
        log("  Vídeo do parceiro: capa não baixou; segue a foto normal, mas com o vídeo dentro.")
    iframe = (f'<p><iframe width="560" height="315" src="https://www.youtube.com/embed/{vid}" '
              f'title="{html.escape(titulo_video, quote=True)}" frameborder="0" allow="accelerometer; autoplay; '
              'clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></p>'
              f'<p><em>Vídeo: {nome}.</em></p>')
    corpo = m.get("corpo_html") or ""
    corpo = corpo.replace("</p>", "</p>" + iframe, 1) if "</p>" in corpo else iframe + corpo
    log(f"  Vídeo de {nome} na matéria (capa do vídeo): {titulo_video[:60]}")
    if not capa:
        return dict(m, corpo_html=corpo)
    return dict(m, imagem=capa, credito_imagem=credito, corpo_html=corpo)


# 22/12/2026 (Washington): o texto só fala em "vídeo mostra" / "veja o vídeo" se a matéria tiver o vídeo dentro dela.
TEM_VIDEO = re.compile(r"<iframe|<video|youtube\.com/embed|youtu\.be/", re.I)
CITA_VIDEO = re.compile(r"\b(v[íi]deos?|imagens|grava[çc](?:[ãa]o|[õo]es))\s+(que\s+)?(mostra\w*|registra\w*|flagra\w*|exibe\w*|revela\w*)|"
                        r"\b(veja|assista|confira)\b[^.<]{0,30}\bv[íi]deo|\bn[oe]s?t?e? v[íi]deo\b|\bv[íi]deo abaixo\b", re.I)


def tirar_video_ausente(m):
    corpo = m.get("corpo_html") or ""
    if TEM_VIDEO.search(corpo):
        return m
    def limpa(t):
        frases = re.split(r"(?<=[.!?])\s+", t)
        ficam = [f for f in frases if not CITA_VIDEO.search(re.sub(r"<[^>]+>", "", f))]
        return " ".join(ficam)
    novo = re.sub(r"<p>(.*?)</p>", lambda x: (lambda t: f"<p>{t}</p>" if re.sub(r"<[^>]+>", "", t).strip() else "")(limpa(x.group(1))), corpo, flags=re.S)
    if len(re.sub(r"<[^>]+>", "", novo)) < 0.6 * len(re.sub(r"<[^>]+>", "", corpo)):
        novo = corpo      # tiraria texto demais: mantém o corpo e só acerta título e linha fina
    titulo = re.sub(r"^(v[íi]deo|imagens)\s+(mostram?|registram?|flagram?)\s+", "", m.get("titulo", ""), flags=re.I)
    titulo = re.sub(r"[;,:]?\s*\(?(veja|assista|confira)( ao| o)? v[íi]deo\)?\s*$", "", titulo, flags=re.I).strip()
    titulo = titulo[:1].upper() + titulo[1:]
    linha = limpa(m.get("linha_fina", "")) or m.get("linha_fina", "")
    if (novo, titulo, linha) != (corpo, m.get("titulo", ""), m.get("linha_fina", "")):
        log("  Texto citava vídeo que não está na matéria: trecho retirado.")
    return dict(m, corpo_html=novo, titulo=titulo, linha_fina=linha)


def ajuste_final(m):
    texto = f"{m.get('titulo', '')} {m.get('linha_fina', '')}"
    if m.get("categoria") != "policial" and CRIME.search(texto) and not re.search(r"acidente|colis[ãa]o|capot", texto, re.I):
        log(f"  Crime: vai para policial (o editor tinha posto em {m.get('categoria')}).")
        m = dict(m, categoria="policial")
    corpo = m.get("corpo_html") or ""
    corpo = re.sub(r"<p>(?:(?!</p>).)*?</p>", lambda x: "" if RODAPE.search(x.group(0)) else x.group(0), corpo, flags=re.S)
    dominio = re.sub(r"^https?://(www\.)?", "", (m.get("link") or "")).split("/")[0]
    if dominio:
        corpo = re.sub(r'<a [^>]*href="https?://(www\.)?' + re.escape(dominio) + r'[^"]*"[^>]*>(.*?)</a>', r"\2", corpo, flags=re.S)
    return frase_quebrada.limpar_materia(tirar_video_ausente(dict(m, corpo_html=corpo)), log)


# ---------------- RSS ----------------
def montar_rss(m):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
<title>Araraquara News</title>
<link>{SITE}</link>
<description>Araraquara News</description>
<language>pt-br</language>
<item>
<title><![CDATA[{robo.cdata(m['titulo'])}]]></title>
<link>{html.escape(m['link'], quote=False)}</link>
<guid isPermaLink="true">{html.escape(m['link'], quote=False)}</guid>
<description><![CDATA[{robo.cdata(m['linha_fina'])}]]></description>
<content:encoded><![CDATA[{robo.cdata(m['corpo_html'])}]]></content:encoded>
<category>{m['categoria']}</category>
<media:content url="{html.escape(m['imagem'] or '', quote=True)}" medium="image" />

<media:description type="plain">
{html.escape(m['credito_imagem'] or 'Divulgação', quote=False)}
</media:description>

<pubDate>{robo.data_rss(datetime.now(timezone.utc))}</pubDate>
</item>
</channel>
</rss>"""


RSS_VAZIO = f"""<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Araraquara News</title>
<link>{SITE}</link><description>Sem postagens no momento</description><language>pt-br</language></channel></rss>"""


def garantir_linha_fina(linha_fina, corpo):
    """Linha fina é obrigatória no site: se vier vazia ou curta demais, sai do primeiro parágrafo do texto."""
    lf = (linha_fina or "").strip()
    if len(lf) >= 40:
        return robo.cortar_linha_fina(lf)
    texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (corpo or "").split("</p>")[0])).strip()
    return robo.cortar_linha_fina(texto)


def publicar(mf, linha, agora, usadas):
    if mf.get("pronta"):    # veio pronta do e-mail ou do guia do Sesc: só confere a foto
        imagem, credito = mf.get("imagem") or "", mf.get("credito_imagem") or ""
        if imagem and not imagem_abre(imagem):
            return "esperar_foto"      # foto ainda subindo para o GitHub; tenta na próxima rodada
        if not imagem:
            cidade = (mf.get("cidade_do_fato") or "").strip().lower()
            achada = foto_da_biblioteca(mf.get("tema_foto"), cidade, usadas, mf["titulo"])
            if not achada and mf.get("tema_foto") not in ("nenhum", "", None) and ("araraquara" in cidade or mf.get("tema_foto") == "transito"):
                url = foto_reserva(mf.get("tema_foto"), usadas, agora, cidade, mf["titulo"])
                achada = (url, "Arquivo Araraquara News") if url else None
            if not achada:
                return "esperar_foto"
            imagem, credito = achada
        return dict(mf, imagem=imagem, credito_imagem=credito or "Divulgação",
                    linha_fina=garantir_linha_fina(mf.get("linha_fina"), mf["corpo_html"]), publicado_em=agora.isoformat())
    if mf.get("rascunho"):  # já reescrita, esperando foto do banco: não gasta o Claude de novo
        rs = mf["rascunho"]
        imagem = foto_reserva(rs["tema_foto"], usadas, agora, rs.get("cidade", ""), rs["titulo"])
        if not imagem:
            return "esperar_foto"
        return dict(mf, titulo=rs["titulo"], linha_fina=garantir_linha_fina(rs["linha_fina"], rs["corpo_html"]), corpo_html=rs["corpo_html"], imagem=imagem,
                    credito_imagem="Arquivo Araraquara News", veiculo=rs.get("veiculo", ""), publicado_em=agora.isoformat())
    if "news.google.com" in mf["link"]:
        real = robo.link_real_google(mf["link"])
        if not real:
            registrar(mf, "não abriu", "link do Google Notícias")
            return None
        if VEICULO_EXCLUIDO.search(real):
            registrar(mf, "fora", "veículo excluído (Araraquara Agora)")
            return None
        mf["link"] = real
    ig = mf.get("ig")
    if ig:   # post do Instagram: o texto é a legenda e as fotos são as do próprio post
        original = {"texto": ig["legenda"], "veiculo": mf.get("fonte_nome", ""), "links_uteis": [], "imagem": "", "credito_foto": ig["credito"], "fotos_corpo": []}
        if len(original["texto"]) < 150:
            registrar(mf, "não abriu", "legenda do Instagram curta demais para matéria")
            return None
    else:
        original = feed_completo.materia(mf["link"]) if feed_completo.serve(mf["link"]) else None      # Prefeitura: texto e fotos do XML
        original = original or robo.extrair_materia(mf["link"], mf["titulo_original"], mf.get("descricao", ""))
    if not ig and len(original["texto"]) < 400:
        registrar(mf, "não abriu", "texto original curto ou bloqueado")
        return None
    data = datetime.fromisoformat(mf["data_original"])
    noticia = {"titulo": mf["titulo_original"], "link": mf["link"], "veiculo": original["veiculo"], "texto": original["texto"],
               "links_uteis": original["links_uteis"], "data_texto": data.astimezone(FUSO_SP).strftime("%d/%m/%Y %H:%M")}
    if mf.get("observacao"):
        noticia["texto"] += "\n\n[Observação da redação, siga: " + mf["observacao"] + "]"
    try:
        r = redator(linha, noticia)
    except robo.ErroAPI:
        raise
    except Exception as e:
        log(f"  Resposta inválida do redator: {e}")
        return "tentar_de_novo"
    if not r.get("aprovada"):
        registrar(mf, "recusada pelo redator", r.get("motivo", ""))
        return None
    # 30/12/2026 (Washington, Negocia Araraquara e Cozinhalimento): texto parecido com a fonte não derruba mais a matéria;
    # o robô diz ao redator quais frases repetiram e pede de novo, até 4 vezes, e fica com a versão mais diferente.
    copia = sobreposicao_copia(sem_aspas(r.get("corpo_html")), original["texto"])
    for _ in range(4):
        if copia <= 0.15:
            break
        log(f"  Texto {copia:.0%} parecido com a fonte: pedindo para reescrever.")
        try:
            r2 = redator(linha, noticia, trechos_copiados(r.get("corpo_html"), original["texto"]))
        except robo.ErroAPI:
            raise
        except Exception:
            break
        c2 = sobreposicao_copia(sem_aspas(r2.get("corpo_html")), original["texto"])
        if r2.get("aprovada") and r2.get("corpo_html") and c2 < copia:
            r, copia = r2, c2
    corpo = robo.limpar_html(re.sub(r"(?i)\s*<br\s*/?>\s*", "</p><p>", r.get("corpo_html") or ""), [l["url"] for l in original["links_uteis"]])
    def pos_araraquara():
        novo = re.sub(r"(?i)araraquara\s+news", "", corpo + " " + (r.get("titulo") or "") + " " + (r.get("linha_fina") or ""))
        return ("araraquara" not in original["texto"].lower() and "araraquara" not in mf["titulo_original"].lower()
                and "ferrovi" not in mf["titulo_original"].lower() and "araraquara" in novo.lower())
    if pos_araraquara():  # 30/12/2026: reescreve sem a cidade em vez de descartar
        noticia["texto"] += "\n\n[Observação da redação, siga: o fato não é de Araraquara. Não escreva a palavra Araraquara em lugar nenhum da matéria.]"
        r2 = redator(linha, noticia)
        c2 = sobreposicao_copia(sem_aspas(r2.get("corpo_html")), original["texto"])
        if r2.get("aprovada") and r2.get("corpo_html") and c2 <= max(copia, 0.15):
            r, copia = r2, c2
            corpo = robo.limpar_html(re.sub(r"(?i)\s*<br\s*/?>\s*", "</p><p>", r.get("corpo_html") or ""), [l["url"] for l in original["links_uteis"]])
    if pos_araraquara():
        registrar(mf, "recusada", "o texto reescrito pôs Araraquara num fato de outra cidade")
        log("  Recusada: a reescrita pôs Araraquara num fato de outra cidade.")
        return None
    oficial = re.search(r"\.(?:gov|leg)\.br$", urlparse(mf["link"]).netloc.lower()) or ig      # nota de órgão público: divulgação
    if copia > (0.35 if oficial else 0.15):  # Washington, 26/12: nada de copiar o texto da fonte
        # 30/12/2026 (Washington): não joga matéria fora; fica na fila e tenta de novo na próxima rodada
        registrar(mf, "reescrever de novo", f"{copia:.0%} parecido com a fonte: continua na fila para nova reescrita")
        log("  Ainda parecido com o original: continua na fila para nova reescrita.")
        return "reescrever"
    titulo = robo.decodificar(r.get("titulo"))
    if not titulo or not corpo:
        return "tentar_de_novo"
    imagem = original["imagem"] or mf.get("imagem_rss", "")
    credito = original["credito_foto"]
    if ig:
        urls = fotos_instagram(mf["link"], ig.get("fotos") or [])
        if urls:
            extras = [{"url": u, "credito": ig["credito"], "legenda": ""} for u in urls[1:]]
            corpo = robo.inserir_fotos(corpo, extras[:3])
            for f in extras[3:]:
                corpo += (f'<figure><img src="{html.escape(f["url"], quote=True)}" alt="Foto da matéria" style="max-width:100%;height:auto;" />'
                          f'<figcaption>Foto: {html.escape(f["credito"], quote=False)}</figcaption></figure>')
            categoria = mf["categoria"]
            cidade_fato = (r.get("cidade_do_fato") or "").strip()
            if cidade_fato and "araraquara" not in cidade_fato.lower() and categoria in ("cotidiano", "politica", "cultura"):
                categoria = "regiao"
            return dict(mf, categoria=categoria, cidade_do_fato=cidade_fato, tema_foto=r.get("tema_foto", ""), titulo=titulo,
                        linha_fina=garantir_linha_fina(robo.decodificar(r.get("linha_fina")), corpo), corpo_html=corpo, imagem=urls[0],
                        credito_imagem=ig["credito"], veiculo=original["veiculo"], publicado_em=agora.isoformat(), ig=None)
        imagem = ""   # sem foto baixada: segue a regra normal (biblioteca do Araraquara News)
    # Câmara de Araraquara: o site publica a foto como "http://www.camara-arq.sp.gov.br83/...", que não abre;
    # o endereço certo é sem o 83 e com https. A foto padrão do site (imagem-facebook) não é foto da matéria.
    imagem = re.sub(r"^https?://(www\.)?camara-arq\.sp\.gov\.br(:?\d{2,5})?/", "https://www.camara-arq.sp.gov.br/", imagem or "")
    if "imagem-facebook" in imagem:
        imagem = ""
    if "camara-arq.sp.gov.br" in imagem and not credito:
        credito = "Câmara Municipal de Araraquara"
    if not (credito or "").strip():
        for host, nome in CREDITO_PARCEIROS.items():
            if host in urlparse(imagem or "").netloc.lower() or host in urlparse(mf["link"]).netloc.lower():
                credito = nome
    motivo = foto_proibida(credito, mf["link"], imagem, mf["categoria"]) or ("" if imagem_abre(imagem) else "a foto não abre")
    # Emprego (Washington, 17/12/2026): matéria de emprego vinda do Araraquara Agora nunca usa a foto dele;
    # vai direto para o nosso banco de imagens (biblioteca do Araraquara News ou banco do Drive).
    emprego_agora = r.get("tema_foto") == "emprego" and ("araraquaraagora" in urlparse(mf["link"]).netloc.lower()
                                                           or "araraquaraagora" in urlparse(imagem or "").netloc.lower())
    if emprego_agora:
        cidade = (r.get("cidade_do_fato") or "").strip().lower()
        achada = foto_da_biblioteca("emprego", cidade, usadas, titulo)
        if achada:
            imagem, credito = achada
        else:
            imagem, credito = foto_reserva("emprego", usadas, agora, cidade or "araraquara", titulo), "Arquivo Araraquara News"
        log("  Emprego do Araraquara Agora: foto do nosso banco de imagens.")
        motivo = "" if imagem else "sem foto de emprego no banco"
        if not imagem:
            registrar(mf, "sem foto", "emprego: banco de imagens sem foto adequada")
            return None
    if motivo:
        log(f"  Foto trocada: {motivo}.")
        do_corpo = next((f for f in original.get("fotos_corpo", []) if not foto_proibida(f["credito"], mf["link"], f["url"]) and imagem_abre(f["url"])), None)
        outra = None
        if not do_corpo:
            try:
                outra = robo.foto_outra_cobertura(mf["titulo_original"], mf["link"])
                if outra and foto_proibida(outra[1], "", outra[0], mf["categoria"]):  # 30/12/2026: a regra de foto do Araraquara News vale aqui também
                    outra = None
                if not outra and titulo != mf["titulo_original"]:   # segunda busca, com o nosso título
                    outra = robo.foto_outra_cobertura(titulo, mf["link"])
                    if outra and foto_proibida(outra[1], "", outra[0], mf["categoria"]):
                        outra = None
            except Exception as e:
                log(f"  Busca de foto em outra cobertura falhou: {e}")
        if "portalmorada" in urlparse(mf["link"]).netloc.lower():  # Portal Morada: sem foto de outra cobertura, vai ao nosso banco (Washington, 26/12)
            do_corpo, outra = None, None
        cidade = (r.get("cidade_do_fato") or "").strip().lower()
        r["tema_foto"] = tema_pelo_titulo(titulo, r.get("tema_foto"), mf["categoria"])
        if do_corpo:
            imagem, credito = do_corpo["url"], do_corpo["credito"]
        elif outra:
            imagem, credito = outra
        elif (da_bib := foto_da_biblioteca(r.get("tema_foto"), cidade, usadas, titulo)):
            imagem, credito = da_bib
            log("  Foto da biblioteca do Araraquara News (mesmo tema e mesma cidade).")
        elif r.get("tema_foto") in ("transito", "policia", "regiao") or ("araraquara" in cidade and r.get("tema_foto") not in ("nenhum", None, "")):
            imagem, credito = foto_reserva(r.get("tema_foto"), usadas, agora, cidade, titulo), "Arquivo Araraquara News"
            if not imagem:   # nenhuma foto do banco combina: melhor não publicar do que sair com foto errada
                registrar(mf, "sem foto", f"nenhuma foto do banco combina (tema {r.get('tema_foto')}); continua na fila")
                return "sem_foto"
        else:
            registrar(mf, "sem foto", f"sem foto liberada e sem foto de banco adequada ({cidade or 'cidade?'}, tema {r.get('tema_foto')}); continua na fila")
            return "sem_foto"   # 30/12/2026: tenta de novo nas próximas rodadas, enquanto a matéria valer
            if not imagem:
                mf["rascunho"] = {"titulo": titulo, "linha_fina": robo.cortar_linha_fina(robo.decodificar(r.get("linha_fina"))),
                                  "corpo_html": corpo, "tema_foto": r.get("tema_foto", "cidade"), "veiculo": original["veiculo"]}
                registrar(mf, "esperando foto", "foto original proibida e banco de fotos do Drive fechado")
                return "esperar_foto"
    categoria = mf["categoria"]
    cidade_fato = (r.get("cidade_do_fato") or "").strip()
    if cidade_fato and "araraquara" not in cidade_fato.lower() and categoria in ("cotidiano", "politica", "cultura"):
        log(f"  Fato de {cidade_fato}: vai para o RSS de Região (não {categoria}).")
        categoria = "regiao"
    mf = dict(mf, categoria=categoria, cidade_do_fato=cidade_fato, tema_foto=r.get("tema_foto", ""))
    return dict(mf, titulo=titulo, linha_fina=garantir_linha_fina(robo.decodificar(r.get("linha_fina")), corpo),
                corpo_html=corpo, imagem=imagem, credito_imagem=credito or "Divulgação", veiculo=original["veiculo"],
                publicado_em=agora.isoformat())


def main():
    agora = datetime.now(timezone.utc)
    agora_sp = agora.astimezone(FUSO_SP)
    os.makedirs(PASTA_ESTADO, exist_ok=True)
    os.makedirs(PASTA_FEEDS, exist_ok=True)
    for c in CATEGORIAS:
        arq = os.path.join(PASTA_FEEDS, f"{c}.xml")
        if not os.path.exists(arq):
            open(arq, "w", encoding="utf-8").write(RSS_VAZIO)
    linha = open(ARQ_LINHA, encoding="utf-8").read()
    fontes = robo.ler_json(ARQ_FONTES, [])
    fila = robo.ler_json(ARQ_FILA, [])
    vistos = robo.ler_json(ARQ_VISTOS, [])
    publicadas = robo.ler_json(ARQ_PUBLICADAS, [])
    primeira = robo.ler_json(ARQ_PRIMEIRA, {"fontes_iniciadas": [], "links": {}})
    vistos_set = set(vistos)
    rodada = int(agora.timestamp() // 900)

    def marcar(link):
        if link not in vistos_set:
            vistos_set.add(link)
            vistos.append(link)

    limite = (agora - timedelta(hours=VALIDADE_HORAS)).isoformat()
    limite_24 = (agora - timedelta(hours=24)).isoformat()
    fila = [m for m in fila if m.get("data_original", "") >= limite or (m.get("recuperada") and m.get("criado_em", "") >= limite_24) or (m.get("semente") and m.get("data_original", "") >= limite_24)]
    recentes = [m for m in fila + publicadas if m.get("data_original", "") >= (agora - timedelta(days=3)).isoformat()]

    feitas_prontas = robo.ler_json(ARQ_PRONTAS_FEITAS, [])
    ids_feitos = set(feitas_prontas)
    lim_pronta = (agora - timedelta(days=VALIDADE_PRONTA_DIAS)).isoformat()
    agora_txt = agora.astimezone(FUSO_SP).strftime("%Y-%m-%d %H:%M")
    for arq in ARQS_PRONTAS:
        for p in robo.ler_json(arq, []):
            if not isinstance(p, dict) or p.get("id") in ids_feitos or (p.get("criado_em") or "") < lim_pronta:
                continue
            if p.get("publicar_em") and p["publicar_em"] > agora_txt:
                continue        # matéria com dia certo (ex.: show 2 a 3 dias antes)
            fila.append(dict(p, pronta=True, data_original=p.get("criado_em"), prioridade=p.get("prioridade") if p.get("prioridade") in PRIORIDADES else "alta"))

    vazias = set()
    for c in CATEGORIAS:
        try:
            if "<item>" not in open(os.path.join(PASTA_FEEDS, f"{c}.xml"), encoding="utf-8").read():
                vazias.add(c)
        except Exception:
            vazias.add(c)
    if vazias:
        log(f"RSS ainda sem matéria: {', '.join(sorted(vazias))} (janela de 24 horas para essas fontes).")
    ja_publicados = {m.get("link") for m in publicadas} | {m.get("link") for m in fila}
    revistos = set(robo.ler_json(os.path.join(PASTA_ESTADO, "revistos.json"), []))  # já reavaliados para RSS vazio

    # A: buscar
    candidatas = []
    LOGADOS = {x.get("link") for x in robo.ler_json(os.path.join(PASTA_ESTADO, "decisoes.json"), []) if x.get("link")}  # 29/12/2026: registra cada "já visto" só uma vez
    for fonte in fontes:
        if fonte.get("pausada"):
            continue
        nome = fonte.get("nome", "")
        itens = ler_fonte(fonte, rodada)
        sem_data = [i for i in itens if not i["data"]]
        if sem_data and nome not in primeira["fontes_iniciadas"] and not fonte.get("primeira_leitura_publica"):
            forcados = 0
            for i in sem_data:
                if FORCAR_PRIMEIRA_VEZ.search(i["titulo"]):
                    forcados += 1
                    continue
                marcar(i["link"])
            primeira["fontes_iniciadas"].append(nome)
            log(f"Fonte nova sem data ({nome}): {len(sem_data) - forcados} antigas anotadas, {forcados} prioritária(s) mantida(s).")
        for item in itens:
            semente = fonte.get("categoria") in vazias
            if item["link"] in vistos_set and not semente and item["link"] not in LOGADOS and item.get("data") \
                    and agora - item["data"] <= timedelta(hours=fonte.get("janela_horas", JANELA_HORAS)):
                registrar(dict(item, fonte_nome=nome), "já visto", "estava marcada como vista numa rodada anterior, dentro da janela")
                LOGADOS.add(item["link"])
            if item["link"] in ja_publicados or (semente and item["link"] in revistos) or \
                    (item["link"] in vistos_set and not semente) or \
                    any(c["link"] == item["link"] for c in candidatas):
                continue
            if not item["data"]:
                item["data"] = datetime.fromisoformat(primeira["links"].setdefault(item["link"], agora.isoformat()))
            if agora - item["data"] > timedelta(hours=24 if semente else fonte.get("janela_horas", JANELA_HORAS)):
                horas = round((agora - item["data"]).total_seconds() / 3600, 1)
                registrar(dict(item, fonte_nome=nome), "velha", f"publicada há {horas} h; janela de {JANELA_HORAS} h (marcada como vista)")
                marcar(item["link"])
                continue
            if any(robo.mesmo_fato_palavras(item["titulo"], m.get("titulo_original") or "") for m in recentes) or \
                    robo.mesmo_fato(item["titulo"], recentes, 0.85) or robo.mesmo_fato(item["titulo"], candidatas, 0.62):
                registrar(dict(item, fonte_nome=nome), "repetida", "título quase igual")
                marcar(item["link"])
                continue
            if semente:
                revistos.add(item["link"])
            candidatas.append(dict(item, titulo_original=item["titulo"], fonte_nome=nome,
                                   categoria_fonte=fonte.get("categoria", ""), sempre=bool(fonte.get("sempre")), regional=bool(fonte.get("regional")),
                                   so_fatos=bool(fonte.get("so_fatos")), clube=bool(fonte.get("clube"))))
    candidatas.sort(key=lambda i: (not i["sempre"], i["data"]))
    candidatas = candidatas[:MAX_TRIAGEM]
    log(f"Araraquara News: {len(candidatas)} notícias novas para avaliar.")

    # B: editor-chefe
    if candidatas:
        for n, c in enumerate(candidatas, 1):
            c["id"] = n
        try:
            av = editor_chefe(linha, candidatas, recentes)
        except Exception as e:
            log(f"Editor-chefe não respondeu ({e}); tenta na próxima rodada.")
            av = None
        for c in candidatas if av is not None else []:
            a = av.get(c["id"])
            if not a:
                continue
            marcar(c["link"])
            nota = a.get("nota") or 0
            if c["sempre"]:
                nota = max(nota, 7)
            if not a.get("repetida"):
                nota, a["categoria"], fixo = nota_certa(c["titulo"], a.get("categoria"), nota)
                if fixo:
                    a["motivo"] = f"regra fixa: {fixo}"
            if a.get("repetida") and not c["sempre"]:
                registrar(c, "repetida", a.get("motivo", ""))
                continue
            minima = NOTA_MINIMA_FIM_DE_SEMANA if fim_de_semana() and a.get("categoria") in CATEGORIAS_FIM_DE_SEMANA else NOTA_MINIMA
            if nota < minima:
                registrar(dict(c, categoria=a.get("categoria", "")), "nota baixa", f"{nota}: {a.get('motivo', '')}")
                continue
            categoria = a.get("categoria") if a.get("categoria") in CATEGORIAS else c["categoria_fonte"]
            if categoria not in CATEGORIAS:
                continue
            fila.append({"link": c["link"], "titulo_original": c["titulo"], "descricao": c.get("descricao", ""),
                         "imagem_rss": c.get("imagem", ""), "fonte_nome": c["fonte_nome"], "categoria": categoria, "ig": c.get("ig"),
                         "prioridade": a.get("prioridade") if a.get("prioridade") in PRIORIDADES else "media",
                         "nota": nota, "data_original": c["data"].astimezone(timezone.utc).isoformat(), "criado_em": agora.isoformat(),
                         "semente": categoria in vazias})
            registrar(fila[-1], "na fila", f"nota {nota}: {a.get('motivo', '')}")

    # C: publicar (uma por categoria por rodada)
    hoje = agora_sp.date().isoformat()
    do_dia = [m for m in publicadas if datetime.fromisoformat(m["publicado_em"]).astimezone(FUSO_SP).date().isoformat() == hoje]
    no_teto = sum(1 for m in do_dia if m.get("prioridade") != "breaking")
    ultima_hora = sum(1 for m in do_dia if agora - datetime.fromisoformat(m["publicado_em"]) < timedelta(hours=1))
    pode = (agora_sp.minute - MINUTO_PARTIDA) % 15 <= MINUTOS_PARA_PUBLICAR
    usadas = {m.get("imagem") for m in publicadas[-100:]}
    if not pode:
        log("Fora da janela de publicação: publica na próxima rodada.")

    def cidade_araraquara(m):
        """Matéria da cidade: Araraquara aparece no título ou no resumo (30/12/2026)."""
        return "araraquara" in (str(m.get("titulo_original", "")) + " " + str(m.get("descricao", ""))).lower()

    def servico_regiao(m):
        """Serviço local de cidade da região (IPTU, concurso, prefeitura, coleta etc.) não entra (30/12/2026)."""
        texto = str(m.get("titulo_original", "")) + " " + str(m.get("descricao", ""))[:400]
        if re.search(r"guarda|gcm", texto, re.I) and re.search(r"vaga", texto, re.I):
            return False  # concurso da GCM com vagas entra (30/12/2026, Washington)
        return bool(re.search(r"iptu|ipva|tributo|\\btaxa|concurso|inscri|refis|matr[ií]cula|atendimento|prefeitura|c[aâ]mara|vereador|licita|agendamento|coleta|descarte|poda", texto, re.I))

    def ordem(m):
        # 30/12/2026: urgência primeiro, depois a cidade de Araraquara, depois o resto da região (polícia, cultura, tragédia)
        return (not m.get("agora"), PRIORIDADES.index(m["prioridade"]) if m["prioridade"] in PRIORIDADES else len(PRIORIDADES), not cidade_araraquara(m), -(m.get("nota") or 0), m["data_original"])

    def recente_demais(cat):
        """Não sobrescreve matéria que entrou no RSS há menos de 20 minutos: o site precisa ler antes (caso Sesc, 10/12)."""
        try:
            txt = open(os.path.join(PASTA_FEEDS, f"{cat}.xml"), encoding="utf-8").read()
            m = re.search(r"<pubDate>(.*?)</pubDate>", txt.split("<item>", 1)[1]) if "<item>" in txt else None
            from email.utils import parsedate_to_datetime
            return bool(m) and agora - parsedate_to_datetime(m.group(1)) < timedelta(minutes=20)
        except Exception:
            return False

    feitas = 0
    reservado_tempo = agora_sp.hour == 19 and agora_sp.minute >= 30  # a previsão do tempo sai no RSS de Cidade às 19h30
    for categoria in CATEGORIAS:
        if reservado_tempo and categoria == "cotidiano":
            continue
        if recente_demais(categoria):
            continue
        if not pode:
            break
        for mf in sorted([m for m in fila if m["categoria"] == categoria and m.get("foto_depois", "") <= agora.isoformat()], key=ordem)[:3]:
            breaking = mf["prioridade"] == "breaking"
            if not breaking and not mf.get("agora") and not cidade_araraquara(mf) and servico_regiao(mf):
                registrar(mf, "nota baixa", "serviço local de cidade da região: fora do escopo")
                fila.remove(mf)
                continue
            fora_teto = breaking or categoria in vazias or bool(mf.get("agora"))  # "agora": Washington mandou publicar já (30/12/2026) # RSS vazio ganha a primeira matéria logo
            if not fora_teto and (agora_sp.hour < HORA_INICIO or no_teto >= TETO_DIA or ultima_hora >= TETO_HORA):
                break
            # Protocolo anti-repetição v2 (17/12/2026), trava 1: mesma pessoa, mesmo fato ou mesma foto nos últimos
            # 3 dias, contando também o que entrou direto no site (assessorias, funerárias). Antes de gastar com o redator.
            ultimas = anti_repeticao.com_site([m for m in publicadas if m.get("publicado_em", "") >= (agora - timedelta(days=anti_repeticao.DIAS_JANELA)).isoformat()], RSS_GERAL_AN)
            # séries fixas (agendas culturais e cinema do fim de semana) repetem assunto por natureza (19/12/2026)
            rep, antiga = (False, {}) if mf.get("serie_fixa") else anti_repeticao.repetida(mf, ultimas)
            if rep:
                log(f"  Repetida (mesmo fato de \"{antiga.get('titulo', '')[:60]}\"): {mf['titulo_original'][:70]}")
                registrar(mf, "repetida", f"mesmo fato já publicado: {antiga.get('titulo', '')}")
                fila.remove(mf)
                if mf.get("pronta"):
                    feitas_prontas.append(mf["id"])
                continue
            if rep is None:
                log("  Suspeita de repetida e não deu para conferir agora: fica na fila para a próxima rodada.")
                continue
            try:
                pronta = publicar(mf, linha, agora, usadas)
            except robo.ErroAPI as e:
                log(f"Claude indisponível ({e}); a matéria continua na fila.")
                pode = False
                break
            if pronta == "sem_foto":   # 30/12/2026: procura foto de novo de hora em hora, até 4 vezes; depois vai para a revisão e o painel
                mf["sem_foto"] = mf.get("sem_foto", 0) + 1
                mf["foto_depois"] = (agora + timedelta(minutes=55)).isoformat()
                if mf["sem_foto"] >= 4:
                    fila.remove(mf)
                    registrar(mf, "sem foto", "quatro tentativas sem foto que possa ser usada")
                continue
            if pronta == "esperar_foto":
                continue  # fica na fila até o banco de fotos abrir (ou vencer em 6 horas)
            if pronta == "reescrever":
                continue  # 30/12/2026: nunca descartada por texto parecido; sai na próxima rodada
            if pronta == "tentar_de_novo":
                mf["tentativas"] = mf.get("tentativas", 0) + 1
                if mf["tentativas"] >= 2:
                    fila.remove(mf)
                    if mf.get("pronta"):
                        feitas_prontas.append(mf["id"])
                continue
            fila.remove(mf)
            if mf.get("pronta"):
                feitas_prontas.append(mf["id"])
            if not pronta:
                continue
            # trava 1b: confere de novo com o título e a linha fina já escritos
            rep, antiga = (False, {}) if mf.get("serie_fixa") else anti_repeticao.repetida(pronta, ultimas)
            if rep is not False:
                motivo = (f"mesmo fato já publicado: {antiga.get('titulo', '')}" if rep
                          else "suspeita de repetida sem conferência possível: não publicada por segurança")
                log(f"  Não publicada ({motivo[:90]}): {pronta.get('titulo', '')[:70]}")
                registrar(mf, "repetida", motivo)
                continue
            virada = anti_repeticao.ULTIMO_VEREDITO[0] == "DESDOBRAMENTO"
            # trava da foto: a mesma foto não é capa de duas matérias em 24 horas (troca pela biblioteca)
            um_dia = (agora - timedelta(hours=24)).isoformat()
            do_dia_fotos = [m for m in ultimas if (m.get("publicado_em") or "") >= um_dia]
            dona = anti_repeticao.foto_repetida(pronta.get("imagem"), do_dia_fotos)
            if dona:
                usadas_mais = set(usadas) | {m.get("imagem") for m in do_dia_fotos}
                outra = foto_da_biblioteca(pronta.get("tema_foto"), pronta.get("cidade_do_fato") or "Araraquara", usadas_mais, pronta["titulo"])
                if not outra:
                    reserva = foto_reserva(pronta.get("tema_foto"), usadas_mais, agora, pronta.get("cidade_do_fato") or "", pronta["titulo"])
                    outra = (reserva, "Arquivo Araraquara News") if reserva else None
                if outra and not anti_repeticao.foto_repetida(outra[0], do_dia_fotos):
                    log(f"  Foto já usada em \"{dona.get('titulo', '')[:50]}\": trocada por foto da biblioteca.")
                    pronta["imagem"], pronta["credito_imagem"] = outra
                elif not virada:
                    log(f"  Não publicada: foto já usada hoje em \"{dona.get('titulo', '')[:60]}\" e sem outra foto.")
                    registrar(mf, "repetida", f"mesma foto de: {dona.get('titulo', '')}")
                    continue
            pronta = aplicar_video_parceiro(pronta)
            pronta = ajuste_final(pronta)
            open(os.path.join(PASTA_FEEDS, f"{pronta['categoria']}.xml"), "w", encoding="utf-8").write(montar_rss(pronta))
            try:
                feed_app.gravar(pronta)  # feed do app acumula as últimas; o feed do site segue com 1 item
            except Exception as e:
                log(f"  Feed do app não gravou: {str(e)[:100]}")
            publicadas.append(pronta)
            try:
                guardar_na_biblioteca(pronta)
            except Exception as e:
                log(f"  Biblioteca: não guardou a foto ({e}).")
            usadas.add(pronta["imagem"])
            registrar(pronta, "publicada", pronta["titulo"])
            log(f"  RSS {pronta['categoria']} (Araraquara News): {pronta['titulo']}")
            feitas += 1
            ultima_hora += 1
            if not fora_teto:
                no_teto += 1
            break

    vistos_fila = set()
    fila = [m for m in fila if not (m["link"] in vistos_fila or vistos_fila.add(m["link"]))]  # sem duplicadas
    robo.salvar_json(ARQ_FILA, [m for m in fila if not m.get("pronta")])
    robo.salvar_json(ARQ_PRONTAS_FEITAS, feitas_prontas[-1000:])
    robo.salvar_json(os.path.join(PASTA_ESTADO, "revistos.json"), list(revistos)[-3000:])
    robo.salvar_json(ARQ_VISTOS, vistos[-5000:])
    robo.salvar_json(ARQ_PUBLICADAS, publicadas[-500:])
    lim = (agora - timedelta(days=3)).isoformat()
    primeira["links"] = {l: d for l, d in primeira["links"].items() if d >= lim}
    robo.salvar_json(ARQ_PRIMEIRA, primeira)
    rel = robo.ler_json(ARQ_RELATORIO, {})
    if rel.get("dia") != hoje:
        rel = {"dia": hoje, "itens": []}
    rel["itens"] = (rel["itens"] + RELATORIO)[-1500:]
    rel["resumo"] = dict(Counter(i["destino"] for i in rel["itens"]))
    robo.salvar_json(ARQ_RELATORIO, rel)
    ARQ_DECISOES = os.path.join(PASTA_ESTADO, "decisoes.json")   # 29/12/2026: histórico por item (não zera por dia)
    decisoes = robo.ler_json(ARQ_DECISOES, [])
    decisoes = (decisoes + [dict(i, dia_rodada=hoje) for i in RELATORIO])[-2000:]
    robo.salvar_json(ARQ_DECISOES, decisoes)
    log(f"Fim Araraquara News: {feitas} publicada(s) nesta rodada, {no_teto} hoje, {len(fila)} na fila. "
        f"Uso do Claude: {robo.USO['input_tokens']} entrada, {robo.USO['cache_read_input_tokens']} cache, {robo.USO['output_tokens']} saída.")


if __name__ == "__main__":
    main()
