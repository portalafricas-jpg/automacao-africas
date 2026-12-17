"""Araraquara News: pautas que chegam por e-mail (10/12/2026, pedido do Washington).

Chamado pelo robô da triagem (ferramentas/triagem_auto.py) a cada 15 minutos, para todo e-mail que é do Araraquara News
(enviado ao contato@araraquaranews, encaminhado pelo Washington ou com assunto de Araraquara e região).

Regras (Washington, 10/12/2026):
  - NÃO responde nada a ninguém. Só captura a pauta quando é relevante e publica no site.
  - Release e assessoria entram direto, sem prévia, na linha editorial do Araraquara News (linha-editorial.md).
  - Sesc, Sesi, Moviecom, Uniara, prefeituras e câmaras: automático (o que antes era feito à mão na conversa).
  - Uniara: só o relevante, nunca a propaganda dos cursos. Resultado preliminar e prazo de recurso não entram.
  - Governo do Estado, Defensoria e afins: só quando citam Araraquara ou a região, ou mexem com a vida do morador daqui.
  - Títulos pelo assunto, não pela marca, em séries ("Agenda cultural", "Cinema em Araraquara").
  - Moviecom (toda semana): matéria "Cinema em Araraquara" e matéria própria do lançamento da semana, com trailer.
  - Guia mensal do Sesc (PDF): é guardado; as matérias saem pelo agenda_sesc.py (segunda, sexta e shows 2 a 3 dias antes).
  - Fotos do e-mail passam pela conferência foto × nome; sem foto que passe, a matéria usa a biblioteca ou espera.

A matéria pronta vai para araraquara/estado/fila-pronta-email.json; o robô do Araraquara News (robo_an.py) publica no
RSS da categoria respeitando o espaço de 20 minutos entre matérias da mesma categoria.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
sys.path.insert(0, PASTA)
sys.path.insert(0, AQUI)
import robo  # noqa: E402

SP = timezone(timedelta(hours=-3))
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
SITE = "https://www.araraquaranews.com.br"
ARQ_LINHA = os.path.join(AQUI, "linha-editorial.md")
ARQ_FILA = os.path.join(AQUI, "estado", "fila-pronta-email.json")
ARQ_PUBLICADAS = os.path.join(AQUI, "estado", "publicadas.json")
PASTA_GUIAS = os.path.join(AQUI, "guias")
PASTA_MATERIAS = os.path.join(AQUI, "materias")
PASTA_RESP = os.path.join(AQUI, "estado", "respostas-esperando")   # agradecimentos com link, esperando a matéria entrar no site
RSS_SITE = "https://www.araraquaranews.com.br/noticias.xml"
CATEGORIAS = ["cotidiano", "esporte", "policial", "cultura", "politica", "regiao"]
TEMAS_FOTO = ["policia", "transito", "educacao", "saude", "prefeitura", "regiao", "emprego", "cidade", "nenhum"]
NOTA_MINIMA = 6
CIDADES_REGIAO = re.compile(
    r"araraquara|s[aã]o carlos|mat[aã]o|am[eé]rico brasiliense|ibat[eé]|ibitinga|it[aá]polis|taquaritinga|bueno de andrada|"
    r"santa l[uú]cia|rinc[aã]o|motuca|gavi[aã]o peixoto|nova europa|boa esperan[cç]a do sul|tabatinga|dobrada|"
    r"santa ernestina|tr[aâ]br[aá]s|c[aâ]ndido rodrigues|uniara|ferrovi[aá]ria|guerreiras gren[aá]s", re.I)

# @ fixos para marcar (Washington, 10/12/2026): vão no fim da linha fina, como no Áfricas
ARROBAS_FIXOS = [(re.compile(r"\bsesc\b", re.I), "@sescararaquara"), (re.compile(r"\buniara\b", re.I), "@uniara")]


def agora():
    return datetime.now(SP)


def slug(t, n=60):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n].strip("-") or "materia"


def ler(c, p):
    try:
        return json.load(open(c, encoding="utf-8"))
    except Exception:
        return p


def gravar(c, d):
    os.makedirs(os.path.dirname(c), exist_ok=True)
    with open(c, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def e_da_regiao(texto):
    """Filtro grátis antes do Claude: o e-mail cita Araraquara ou alguma cidade da região?"""
    return bool(CIDADES_REGIAO.search(texto or ""))


# ---------------------------------------------------------------- guia do Sesc
def guia_do_sesc(msg, de, assunto):
    """Se o e-mail traz o guia mensal do Sesc em PDF, guarda o texto (por página) e as fotos. Devolve o nome ou ''."""
    for parte in msg.walk():
        nome = parte.get_filename() or ""
        try:
            from email.header import decode_header, make_header
            nome = str(make_header(decode_header(nome)))
        except Exception:
            pass
        if not nome.lower().endswith(".pdf") or "guia" not in nome.lower():
            continue
        if "sesc" not in (de + " " + assunto + " " + nome).lower():
            continue
        dados = parte.get_payload(decode=True) or b""
        base = slug(os.path.splitext(nome)[0], 40)
        destino = os.path.join(PASTA_GUIAS, base)
        os.makedirs(destino, exist_ok=True)
        from pypdf import PdfReader
        import io
        leitor = PdfReader(io.BytesIO(dados))
        paginas, fotos = [], []
        for i, pg in enumerate(leitor.pages, 1):
            paginas.append({"pagina": i, "texto": (pg.extract_text() or "").strip()})
            try:
                for k, im in enumerate(pg.images):
                    if len(im.data) < 60_000:
                        continue
                    arq = f"p{i:02d}-{k}.jpg"
                    try:
                        from PIL import Image
                        img = Image.open(io.BytesIO(im.data)).convert("RGB")
                        if min(img.size) < 600:
                            continue
                        img.thumbnail((1600, 1600))
                        img.save(os.path.join(destino, arq), "JPEG", quality=85)
                        fotos.append({"arquivo": arq, "pagina": i})
                    except Exception:
                        continue
            except Exception:
                pass
        gravar(os.path.join(destino, "guia.json"), {"nome": nome, "recebido_em": agora().isoformat(timespec="seconds"),
                                                     "de": de, "paginas": paginas, "fotos": fotos})
        # aponta o guia do mês atual para o agenda_sesc.py
        gravar(os.path.join(PASTA_GUIAS, "atual.json"), {"pasta": base, "nome": nome, "recebido_em": agora().isoformat(timespec="seconds")})
        print(f"  Araraquara News: guia do Sesc guardado ({nome}, {len(paginas)} páginas, {len(fotos)} fotos).")
        return nome
    return ""


# ---------------------------------------------------------------- Claude
FERRAMENTA = {
    "name": "pautas_araraquara_news",
    "description": "Decide se o e-mail vira matéria do Araraquara News e entrega as matérias prontas.",
    "input_schema": {"type": "object", "properties": {
        "relevante": {"type": "boolean"},
        "nota": {"type": "integer", "minimum": 0, "maximum": 10},
        "motivo": {"type": "string"},
        "repetida": {"type": "boolean", "description": "true se o fato já está nas matérias recentes do portal (lista abaixo)"},
        "materias": {"type": "array", "maxItems": 3, "items": {"type": "object", "properties": {
            "titulo": {"type": "string", "description": "até 60 caracteres, pelo assunto, não pela marca"},
            "linha_fina": {"type": "string", "description": "80 a 350 caracteres, frase completa"},
            "corpo_html": {"type": "string", "description": "HTML só com h2, p, strong e a href; até 3.500 caracteres"},
            "categoria": {"type": "string", "enum": CATEGORIAS},
            "prioridade": {"type": "string", "enum": ["breaking", "alta", "media"]},
            "tema_foto": {"type": "string", "enum": TEMAS_FOTO},
            "cidade_do_fato": {"type": "string"},
            "quem_aparece": {"type": "string", "description": "pessoa, grupo, filme ou lugar que a foto de capa deve mostrar"},
            "trailer": {"type": "string", "description": "só para filme: nome do filme para buscar o trailer oficial no YouTube; vazio se não for filme"},
            "publicar_em": {"type": "string", "description": "AAAA-MM-DD HH:MM se a matéria deve sair num dia certo (ex.: show 2 a 3 dias antes); vazio = já"},
            "arrobas": {"type": "array", "items": {"type": "string"}, "description": "@ do Instagram citados no e-mail (artista, grupo, local, instituição)"},
            "link_fonte": {"type": "string", "description": "link oficial do e-mail para saber mais (ingresso, inscrição, página do evento); vazio se não houver"},
        }, "required": ["titulo", "linha_fina", "corpo_html", "categoria", "prioridade", "tema_foto", "cidade_do_fato"]}},
    }, "required": ["relevante", "nota", "motivo", "repetida", "materias"]},
}

INSTRUCAO = """

## Sua função agora: EDITOR E REDATOR do Araraquara News para pautas que chegam POR E-MAIL
Você recebe um e-mail (release, programação, aviso de assessoria, encaminhamento do editor-chefe). Decida pela régua da
linha editorial acima se ele vira matéria (nota de 0 a 10; abaixo de 6 não entra) e, se virar, escreva a matéria pronta.
Ninguém vai responder o e-mail: o trabalho é só aproveitar o conteúdo relevante.

Regras para e-mails:
- Factual, útil, local. Não invente nada: só o que está no e-mail. Data, horário, local, preço e como participar sempre que houver.
- Título pelo ASSUNTO, não pela marca: "Sesc", "Moviecom", "Prefeitura" e "Uniara" vão no texto, não no começo do título.
  Use séries quando couber: "Agenda cultural: ..." e "Cinema em Araraquara: ...".
- Uniara: só o que é notícia (pesquisa, evento aberto ao público, serviço à comunidade, conquista). Propaganda de curso,
  vestibular, matrícula e bolsa com cara de anúncio NÃO entram (nota 0).
- Resultado preliminar, prazo de recurso, lista de classificação e edital burocrático: nota 0.
- Governo do Estado, Defensoria, sindicatos, empresas e assessorias de fora: só entra se citar Araraquara ou a região,
  ou se for serviço útil para o morador daqui (vacinação, concurso com vagas na região, alerta). Senão, nota 0.
- Programação semanal do cinema (Moviecom, Shopping Jaraguá): entregue DUAS matérias: 1) "Cinema em Araraquara" com os
  destaques da semana (estreias, horários principais, sessões especiais); 2) uma matéria própria do principal lançamento da
  semana, contando a história do filme, elenco e por que vale ver. Preencha "trailer" com o nome do filme nas duas.
- Guia ou programação do Sesc, Sesi ou Prefeitura com vários eventos: uma matéria de agenda (cultura) com os destaques
  dos próximos 7 dias; show grande pode ganhar matéria própria com publicar_em 2 a 3 dias antes, às 08:00.
- Evento que já passou: nota 0. Notícia antiga: nota 0.
- Categoria: siga a seção "Categorias do site" à risca (crime de qualquer cidade = policial; fato de outra cidade = regiao).
- Nunca troque a cidade do fato. Informe cidade_do_fato.
- repetida = true se o mesmo fato já está nas matérias recentes do portal listadas no pedido (aí não escreva matéria).
- Formato jornalístico normal: sem intertítulo em forma de pergunta e sem bloco de perguntas e respostas.
- Linha fina obrigatória (80 a 350 caracteres). Corpo até 3.500 caracteres.
Entregue com a ferramenta pautas_araraquara_news."""


def recentes_do_portal():
    pub = ler(ARQ_PUBLICADAS, [])
    lim = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    titulos = [m.get("titulo") for m in pub if (m.get("publicado_em") or "") >= lim]
    titulos += [m.get("titulo") for m in ler(ARQ_FILA, []) if (m.get("criado_em") or "") >= lim]
    for arq in sorted(os.listdir(PASTA_MATERIAS))[-30:] if os.path.isdir(PASTA_MATERIAS) else []:
        t = ler(os.path.join(PASTA_MATERIAS, arq, "materia.json"), {}).get("titulo")
        if t:
            titulos.append(t)
    return [t for t in titulos if t][-150:]


def pedir_ao_claude(contexto, links):
    linha = open(ARQ_LINHA, encoding="utf-8").read()
    pedido = (f"DATA DE HOJE: {agora():%d/%m/%Y %H:%M} ({['segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado', 'domingo'][agora().weekday()]})\n\n"
              f"MATÉRIAS RECENTES DO PORTAL (últimos 7 dias):\n" + "\n".join(f"- {t}" for t in recentes_do_portal()) +
              f"\n\nLINKS DO E-MAIL:\n" + "\n".join(links[:25]) + f"\n\nE-MAIL:\n{contexto[:14000]}")
    return robo.enviar_claude(INSTRUCAO, pedido, FERRAMENTA, max_tokens=8000, fixo=linha)


# ---------------------------------------------------------------- trailer (YouTube Data API, chaves do canal)
def buscar_trailer(filme):
    if not filme or not os.environ.get("YT_REFRESH_TOKEN"):
        return None
    try:
        import youtube
        tk = youtube.token()
        q = urllib.parse.urlencode({"part": "snippet", "q": f"{filme} trailer oficial dublado", "type": "video",
                                    "maxResults": 1, "regionCode": "BR", "relevanceLanguage": "pt"})
        req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/search?{q}", headers={"Authorization": f"Bearer {tk}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            itens = json.load(r).get("items", [])
        if not itens:
            return None
        vid = itens[0]["id"]["videoId"]
        return {"id": vid, "titulo": itens[0]["snippet"]["title"], "thumb": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"}
    except Exception as e:
        print(f"  Trailer não achado ({type(e).__name__}).")
        return None


# ---------------------------------------------------------------- montar a matéria pronta
def guardar_fotos(pasta_rel, aprovadas):
    """Copia as fotos aprovadas para araraquara/materias/<pasta>/ (o robô publica depois do commit). Devolve URLs."""
    destino = os.path.join(PASTA, pasta_rel)
    os.makedirs(destino, exist_ok=True)
    urls = []
    for i, (cam, legenda) in enumerate(aprovadas[:7], 1):
        arq = f"foto-{i}.jpg"
        shutil.copyfile(cam, os.path.join(destino, arq))
        urls.append((RAW + pasta_rel + "/" + arq, legenda))
    return urls


def foto_da_pagina(url):
    """Foto principal (og:image) da página oficial do release, quando o e-mail traz o link.
    Ordem das fotos no Araraquara News (11/12/2026, caso Arteris): 1) foto real do e-mail ou de dentro do PDF/Word;
    2) foto da página oficial do release; 3) só então a biblioteca do Araraquara News."""
    if not url or not url.startswith("http"):
        return ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"})
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read(400_000).decode("utf-8", "ignore")
        m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html) or \
            re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', html)
        return urllib.parse.urljoin(url, m.group(1)) if m else ""
    except Exception:
        return ""


def montar(m, fotos_url, credito, trailer, origem, link_padrao):
    corpo = m["corpo_html"]
    for url, leg in fotos_url[1:7]:
        corpo += f'<p><img src="{url}" alt="{leg}"></p>' + (f"<p><em>{leg} (Foto: {credito or 'Divulgação'})</em></p>" if leg else "")
    if trailer:
        corpo += (f'<h2>Trailer</h2><p><iframe width="560" height="315" src="https://www.youtube.com/embed/{trailer["id"]}" '
                  f'title="{trailer["titulo"]}" frameborder="0" allowfullscreen></iframe></p>')
    linha_fina = (m.get("linha_fina") or "").strip()
    arrobas = [a if a.startswith("@") else "@" + a for a in (m.get("arrobas") or []) if a and " " not in a.strip()]
    for rx, a in ARROBAS_FIXOS:
        if rx.search(m["titulo"] + " " + corpo) and a not in arrobas:
            arrobas.append(a)
    if arrobas:
        linha_fina = (linha_fina + " " + " ".join(dict.fromkeys(arrobas[:4]))).strip()
    imagem, cred = (fotos_url[0][0], credito or "Divulgação") if fotos_url else ((trailer["thumb"], "Divulgação/Trailer oficial") if trailer else ("", ""))
    ident = hashlib.sha1((m["titulo"] + origem).encode()).hexdigest()[:10]
    link = (m.get("link_fonte") or link_padrao or SITE).strip()
    link += ("&" if "?" in link else "?") + f"an={ident}"     # endereço único por matéria (guid do RSS)
    return {"id": ident, "link": link, "titulo": m["titulo"].strip(), "titulo_original": m["titulo"].strip(),
            "linha_fina": robo.cortar_linha_fina(linha_fina), "corpo_html": corpo, "categoria": m["categoria"],
            "prioridade": m.get("prioridade") or "alta", "nota": max(m.get("nota") or 7, 7), "imagem": imagem,
            "credito_imagem": cred, "tema_foto": m.get("tema_foto") or "nenhum", "cidade_do_fato": m.get("cidade_do_fato") or "",
            "publicar_em": (m.get("publicar_em") or "").strip(), "veiculo": "e-mail", "origem": origem,
            "criado_em": datetime.now(timezone.utc).isoformat(), "fonte_nome": "E-mail"}


# 17/12/2026 (Washington): remetentes que o Araraquara News cobre sempre. A orientação vai junto para o Claude.
REMETENTES_COBRIR = {
    "imprensaedinhosilva@gmail.com": "Imprensa de Edinho Silva, político de Araraquara (ex-prefeito). Ordem do editor-chefe: "
    "temos de cobrir o trabalho dele. É exceção à regra da Câmara dos Deputados: o mandato e as ações dele entram, com nota "
    "mínima 7, na categoria politica, com publicar_em vazio (sai já). Balanço, retrospectiva e prestação de contas do trabalho "
    "dele também entram (nota 7). Só não entra evento que já passou ou notícia velha. As fotos que vêm no e-mail são da "
    "assessoria dele e estão liberadas (crédito Divulgação).",
}


def tratar(msg, de, assunto, contexto, links, fotos_preparadas, conferir_fotos, origem):
    """Chamado pela triagem. Devolve um texto curto com o que aconteceu (vai para o registro da triagem)."""
    if (de or "").lower() in REMETENTES_COBRIR:
        contexto = f"ORIENTAÇÃO DO EDITOR-CHEFE SOBRE ESTE REMETENTE: {REMETENTES_COBRIR[de.lower()]}\n\n{contexto}"
    if guia_do_sesc(msg, de, assunto):
        return "an:guia_sesc"
    # 17/12/2026 (Washington): e-mail do Moviecom é comparado com a programação lida no site do cinema
    if re.search(r"moviecom", f"{de} {assunto}", re.I):
        try:
            with urllib.request.urlopen("https://app-araraquara.africasplay.workers.dev/api/filmes", timeout=40) as rq:
                prog = json.load(rq)
            resumo = "\n".join(f"- {f['nome']} ({f.get('classificacao') or '?'} anos, {f.get('duracao')} min): sessões de hoje "
                                + "; ".join(f"{s['sala']} {', '.join(s['horas'])}" for s in f.get("sessoes") or []) for f in prog.get("filmes") or [])
            contexto = ("PROGRAMAÇÃO DO SITE DO MOVIECOM JARAGUÁ (lida hoje pelo robô). Compare com o e-mail: o que já saiu nas matérias "
                        "recentes pelo site é repetida=true; use o e-mail só para o que for novo ou para corrigir horário.\n" + resumo + "\n\n" + contexto)
        except Exception as e:
            print(f"  Moviecom: programação do site não lida ({type(e).__name__}).")
    try:
        r = pedir_ao_claude(contexto, links)
    except Exception as e:
        raise RuntimeError(f"Claude não respondeu ({e})")
    if r.get("repetida"):
        return "an:repetida"
    # 17/12/2026: remetente de cobertura fixa recusado por régua geral -> pede de novo, sem a opção de recusar
    if (de or "").lower() in REMETENTES_COBRIR and (not r.get("relevante") or not r.get("materias")) \
            and not re.search(r"j[aá] passou|antig|velh", r.get("motivo") or "", re.I):
        try:
            r = pedir_ao_claude("OBRIGATÓRIO: o editor-chefe mandou cobrir este remetente. Responda relevante=true, nota 7, "
                                "e escreva a matéria (a regra da Câmara dos Deputados NÃO vale para ele).\n\n" + contexto, links)
            r["nota"] = max(r.get("nota") or 0, NOTA_MINIMA)
        except Exception as e:
            raise RuntimeError(f"Claude não respondeu ({e})")
    if not r.get("relevante") or (r.get("nota") or 0) < NOTA_MINIMA or not r.get("materias"):
        print(f"  Araraquara News: não entra ({r.get('nota')}: {r.get('motivo', '')[:100]})")
        return "an:nao_relevante"
    fila = ler(ARQ_FILA, [])
    link_padrao = next((l for l in links if not re.search(r"unsubscribe|descadastr|mailchimp|list-manage|facebook\.com/sharer|wa\.me", l, re.I)), "")
    feitas = []
    for m in r["materias"][:3]:
        if not m.get("titulo") or not m.get("corpo_html") or m.get("categoria") not in CATEGORIAS:
            continue
        m["nota"] = r.get("nota")
        aprovadas, credito = ([], "")
        if fotos_preparadas:
            try:
                aprovadas, credito = conferir_fotos(fotos_preparadas, f"Matéria: {m['titulo']}\nA capa deve mostrar: "
                                                    f"{m.get('quem_aparece') or m['titulo']}\n\n{contexto}")
            except Exception as e:
                print(f"  Conferência das fotos falhou ({type(e).__name__}); segue sem as fotos do e-mail.")
        # 17/12/2026: remetente de cobertura fixa (ex.: Edinho Silva): foto mandada pela assessoria está liberada
        if not aprovadas and fotos_preparadas and (de or "").lower() in REMETENTES_COBRIR:
            aprovadas, credito = [(cam, "") for _, cam in fotos_preparadas], "Divulgação"
        pasta_rel = f"araraquara/materias/email-{agora():%Y-%m-%d}-{slug(m['titulo'], 50)}"
        fotos_url = guardar_fotos(pasta_rel, aprovadas) if aprovadas else []
        if not fotos_url:          # 11/12/2026: sem foto no e-mail, usa a foto da página oficial do release (link do próprio e-mail)
            og = foto_da_pagina(m.get("link_fonte") or link_padrao)
            if og:
                fotos_url, credito = [(og, "")], credito or "Divulgação"
        trailer = buscar_trailer(m.get("trailer"))
        pronta = montar(m, fotos_url, credito, trailer, origem, link_padrao)
        if any(x["id"] == pronta["id"] for x in fila):
            continue
        gravar(os.path.join(PASTA, pasta_rel, "materia.json"), pronta)
        fila.append(pronta)
        feitas.append(f"{pronta['categoria']}: {pronta['titulo']}")
        print(f"  Araraquara News: matéria pronta na fila ({pronta['categoria']}{', sai ' + pronta['publicar_em'] if pronta['publicar_em'] else ''}): {pronta['titulo']}")
    gravar(ARQ_FILA, fila[-300:])
    if feitas and de and "araraquaranews" not in de and "africas" not in de:
        # 11/12/2026 (Washington): o Araraquara News agradece com o link quando a matéria entra no ar
        from email.utils import parseaddr
        from email.header import decode_header, make_header
        nome = str(make_header(decode_header(parseaddr(msg.get("From", ""))[0] or "")))
        gravar(os.path.join(PASTA_RESP, f"{agora():%Y%m%d%H%M%S}-{slug(de, 30)}.json"),
               {"de": de, "nome": nome, "assunto": assunto, "responder_a": (msg.get("Message-ID") or "").strip(),
                "titulos": [f.split(": ", 1)[1] for f in feitas], "criado_em": agora().isoformat(timespec="minutes")})
    return "an:publicar " + " | ".join(feitas)[:150] if feitas else "an:sem_materia"


# ---------------------------------------------------------------- agradecimento com o link (11/12/2026)
def _norm(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def responder_publicadas():
    """Quando a matéria da pauta entra no site do Araraquara News, agradece ao remetente com o link (pelo contato@)."""
    import glob, html as H, xml.etree.ElementTree as ET
    esperando = sorted(glob.glob(os.path.join(PASTA_RESP, "*.json")))
    if not esperando:
        return 0
    try:
        req = urllib.request.Request(RSS_SITE, headers={"User-Agent": "Mozilla/5.0"})
        raiz = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
        no_site = {_norm(i.findtext("title")): i.findtext("link") for i in raiz.iter("item")}
    except Exception as e:
        print("RSS do Araraquara News não abriu agora:", e)
        return 0
    sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
    import textos_assessoria as TX
    n = 0
    for arq in esperando:
        e = ler(arq, {})
        links = [(t, no_site.get(_norm(t))) for t in e.get("titulos", [])]
        if not all(l for _, l in links):
            if (datetime.now(timezone.utc) - datetime.fromisoformat(e["criado_em"])).days >= 3:
                os.remove(arq)          # não entrou no site em 3 dias: desiste sem responder
            continue
        nome = (e.get("nome") or "").split()[0].capitalize() if e.get("nome") and "@" not in e.get("nome") else "equipe"
        lista = "\n".join(f"👉 {t}\n{l}" for t, l in links)
        corpo = (f"Olá, {nome}!\n\nObrigado pelo envio. "
                 + ("A matéria já está publicada" if len(links) == 1 else "As matérias já estão publicadas")
                 + f" no Araraquara News:\n\n{lista}\n\nFicamos no aguardo das próximas pautas.\n\n"
                 f"Um abraço,\nRedação Araraquara News\ncontato@araraquaranews.com.br")
        assunto = re.sub(r"\s+", " ", e.get("assunto") or "pauta").strip()
        gravar(os.path.join(PASTA, "emails", "fila-envio", f"an-agradece-{os.path.basename(arq)}"),
               {"para": e["de"], "assunto": assunto if assunto.lower().startswith("re:") else "Re: " + assunto,
                "texto": corpo, "html": TX.para_html(corpo), "assinatura": "Redação Araraquara News",
                "de_endereco": "contato@araraquaranews.com.br", "de_nome": "Araraquara News",
                "responder_a": e.get("responder_a", "")})
        os.remove(arq)
        n += 1
        print(f"  Araraquara News: agradecimento com link para {e['de']}")
    return n
