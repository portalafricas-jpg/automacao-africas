# Protocolo anti-repetição.
# Versão 1 (27/11/2026): 2 ou mais nomes próprios em comum nos últimos 3 dias = suspeita; o Claude confere.
# Versão 2 (17/12/2026, aprovada por Washington): erro diário de pauta, pessoa e foto repetidas no Áfricas e no
# Araraquara News. Mudanças:
#   - a MESMA PESSOA (ou nome próprio forte) citada uma vez já basta para conferir;
#   - a MESMA FOTO já basta para conferir;
#   - nomes no começo do título contam (antes "Jorge Macedo deixa..." x "...saída de Jorge Macedo" escapava);
#   - "Macedo" bate com "Jorge Macedo";
#   - teste da virada: só é fato novo se o estado mudou (internado -> morreu, preso -> solto, concorria -> venceu,
#     marcado -> cancelado). Horário, nome do hospital, "segundo o hospital", outra fonte ou nova declaração
#     dizendo a mesma coisa = MESMO fato (não publica);
#   - compara também com o RSS geral do site (pega o que assessorias e funerárias digitam direto no site).
# Usado pelo robô do portal, pelo robô das redes, pelo robô do Araraquara News, pelas redes do AN e pelo alarme.
# Versão 3 (22/12/2026): notícia sem nome próprio também repete (ex.: "GCM prende motorista embriagado" x "GCM aborda motorista
# suspeito de dirigir embriagado", 20/12). Agora o ASSUNTO parecido (palavras importantes em comum) também manda conferir, e as
# conferências começam pela mais parecida, não pela mais recente.
import json
import math
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

ULTIMO_ERRO = [""]

MODELO = "claude-haiku-5-5"
MAX_CONFERENCIAS = 6  # no máximo 6 perguntas ao Claude por matéria (as suspeitas mais recentes)
LIGACOES = {"de", "da", "do", "das", "dos", "e"}
# nomes comuns demais para indicar o mesmo fato (não contam nunca)
GENERICOS = {
    "rio", "brasil", "sao paulo", "rio de janeiro", "salvador", "bahia", "recife", "belo horizonte", "bh",
    "brasilia", "pt", "stf", "governo", "governo federal", "senado", "camara", "a camara", "a camara dos deputados",
    "camara dos deputados", "sus", "negro", "negra", "mulheres", "sexta", "sabado", "domingo", "segunda", "terca",
    "quarta", "quinta", "novembro negro", "consciencia negra", "dia da consciencia negra", "igualdade racial",
    "semana da consciencia negra", "o", "a", "os", "as", "em", "no", "na", "para", "com", "o iphan", "levantamento",
    "natal", "ano novo", "janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto", "setembro",
    "outubro", "novembro", "dezembro", "instagram", "youtube", "spotify", "tiktok", "facebook", "whatsapp",
    "policia", "policia militar", "policia civil", "prefeitura", "camara municipal", "justica", "ministerio",
}
# nomes que aparecem em muitas matérias diferentes: sozinhos não bastam (só contam junto com outro nome)
FRACOS = {
    "araraquara", "matao", "ibate", "sao carlos", "americo brasiliense", "santa lucia", "rincao", "motuca",
    "gaviao peixoto", "nova europa", "boa esperanca do sul", "trabiju", "tabatinga", "dobrada", "bueno de andrada",
    "ferroviaria", "palmeiras", "corinthians", "santos", "flamengo", "vasco", "botafogo", "fluminense",
    "prefeitura de araraquara", "camara de araraquara", "sesc", "sesc araraquara", "sesi", "uniara", "unesp",
    "moviecom", "sp", "ce", "ba", "rj", "mg", "pe", "ma", "pa", "es", "go", "df", "to", "ma", "rs", "sc", "pr",
    "africa", "angola", "nigeria", "africa do sul", "estados unidos", "eua", "portugal", "carnaval",
    "carnaval 2027", "beija flor", "mangueira", "portela", "salgueiro", "olodum", "ile aiye", "governo lula", "lula",
    "ministerio da igualdade racial", "mir", "anielle franco", "fortaleza", "manaus", "belem", "porto alegre",
    "curitiba", "goiania", "vitoria", "sao luis", "natal rn", "lauro de freitas",
}


def normalizar(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", t).strip()


def entidades(texto):
    """Nomes próprios do texto (sequências de palavras com maiúscula).
    A 1ª palavra de cada frase só conta se vier seguida de outra com maiúscula (ex.: "Jorge Macedo deixa...")."""
    saida = set()
    for frase in re.split(r"(?<=[.!?:;])\s+|\s+[—–-]\s+", texto or ""):
        palavras = re.findall(r"[\wÀ-ÿ]+", frase)
        grupos, atual = [], []
        for i, p in enumerate(palavras):
            maiuscula = p[0].isupper() or (p[0].isdigit() and atual)
            if i == 0 and maiuscula and not (len(palavras) > 1 and palavras[1][0].isupper()):
                continue  # 1ª palavra sozinha com maiúscula é só começo de frase
            if maiuscula:
                atual.append(p)
            elif atual and p.lower() in LIGACOES:
                atual.append(p)
            else:
                if atual:
                    grupos.append(atual)
                atual = []
        if atual:
            grupos.append(atual)
        for g in grupos:
            while g and g[-1].lower() in LIGACOES:
                g = g[:-1]
            n = re.sub(r"\s+", " ", normalizar(" ".join(g)))
            if n and n not in GENERICOS and len(n) > 2:
                saida.add(n)
    return saida


def _bate(a, b):
    """Mesmo nome, ou um contido no outro por palavra inteira (Macedo x Jorge Macedo)."""
    if a == b:
        return True
    pa, pb = a.split(), b.split()
    curto, longo = (pa, pb) if len(pa) <= len(pb) else (pb, pa)
    if not curto or sum(len(x) for x in curto) < 5:
        return False
    return all(x in longo for x in curto) and " ".join(curto) not in GENERICOS | FRACOS


def nomes_em_comum(e1, e2):
    """Devolve (fortes, total): quantos nomes batem e quantos deles são fortes (não estão em FRACOS)."""
    fortes = total = 0
    usados = set()
    for a in e1:
        for b in e2:
            if b in usados or not _bate(a, b):
                continue
            usados.add(b)
            total += 1
            if a not in FRACOS and b not in FRACOS:
                fortes += 1
            break
    return fortes, total


def chave_foto(url):
    """Impressão digital simples da foto pelo nome do arquivo, sem tamanho, corte nem parâmetros
    (pega a mesma foto em tamanhos diferentes: foto-1024x768.jpg = foto.jpg = foto-scaled.webp)."""
    if not url:
        return ""
    caminho = urlparse(url).path
    nome = os.path.basename(caminho.rstrip("/")).lower()
    nome = re.sub(r"\.(jpe?g|png|webp|gif|avif)$", "", nome)
    nome = re.sub(r"(-\d{2,4}x\d{2,4}|-scaled|-e\d{9,}|_\d{2,4}x\d{2,4}|-\d{2,4}x0)$", "", nome)
    nome = re.sub(r"\.(\d{2,4}x\d+.*)$", "", nome)
    if len(nome) < 6 or nome in {"foto-1", "image", "imagem", "capa", "foto", "default", "logo"}:
        # nomes genéricos (ex.: foto-1.jpg das pastas do Instagram): usa o caminho inteiro
        nome = caminho.lower()
    return nome


def fotos_de(m):
    lista = [m.get("imagem"), m.get("foto"), m.get("imagem_rss")]
    lista += [f.get("url") if isinstance(f, dict) else f for f in (m.get("fotos_extras") or [])]
    return {chave_foto(u) for u in lista if u} - {""}


def texto_de(m):
    return ". ".join(x for x in (m.get("titulo"), m.get("linha_fina") or m.get("resumo") or m.get("descricao"),
                                 m.get("titulo_original")) if x)


def _quando(m):
    for c in ("publicado_em", "criado_em", "visto_em", "data_original"):
        if m.get(c):
            return str(m[c])
    q = m.get("quando")
    return q.isoformat() if hasattr(q, "isoformat") else ""


PALAVRAS_VAZIAS = set(
    "para com por que uma dos das nos nas seu sua seus suas pela pelo pelas pelos mais entre apos sobre segundo foram sera esta "
    "este essa esse isso como ate sem tem ter foi sao ser estao ainda tambem quando onde ano anos dia dias nesta neste desta deste "
    "noite tarde manha feira segunda terca quarta quinta sexta sabado domingo hoje caso informou disse cidade regiao janeiro "
    "dezembro novembro veja saiba mil milhoes depois antes contra parte primeiro primeira grande novo nova novos novas".split())
SIGLAS = {"gcm", "pat", "iptu", "ipva", "pm", "upa", "daae", "prf", "mst", "pec"}
DIAS_JANELA = 5         # antes eram 3: Raízen, Trabiju e Encantos de Natal voltaram 4 e 5 dias depois
# serviço que volta com dado novo: só é repetida se sair no mesmo dia
RENOVA = re.compile(r"boletim|^\d+ vagas (?:de emprego )?em araraquara|\bpat\b|previs[ãa]o do tempo|^previs[ãa]o:|gira ?feira", re.I)
ASSUNTO_MINIMO = 0.25   # medido em 790 matérias reais dos dois portais


def palavras_do_assunto(m):
    t = normalizar(". ".join(x for x in (m.get("titulo") or m.get("titulo_original"),
                                         m.get("linha_fina") or m.get("resumo") or (m.get("descricao") or "")[:400]) if x))
    return {w if w.isdigit() else w[:6] for w in t.split()
            if w not in PALAVRAS_VAZIAS and not re.fullmatch(r"20[23]\d", w)
            and (len(w) >= 4 or w in SIGLAS or (w.isdigit() and len(w) >= 2))}


def suspeitas(nova, lista):
    """Matérias da lista que podem ser o mesmo fato: mesma foto, mesma pessoa/nome forte, 2 nomes em comum ou assunto
    parecido. Devolve as mais parecidas primeiro, no máximo MAX_CONFERENCIAS."""
    e_nova, f_nova, p_nova = entidades(texto_de(nova)), fotos_de(nova), palavras_do_assunto(nova)
    lista = [m for m in lista if m is not nova and not (nova.get("link") and m.get("link") == nova.get("link"))]
    palavras = [palavras_do_assunto(m) for m in lista]
    vezes = {}
    for p in palavras + [p_nova]:
        for w in p:
            vezes[w] = vezes.get(w, 0) + 1
    peso = {w: math.log((len(lista) + 2) / (v + .5)) for w, v in vezes.items()}   # palavra rara vale mais
    soma = lambda ps: sum(peso[w] for w in ps)
    titulo = nova.get("titulo") or nova.get("titulo_original") or ""
    dia = (_quando(nova) if nova.get("publicado_em") else datetime.now(timezone.utc).isoformat())[:10]
    achadas = []
    for m, p in zip(lista, palavras):
        if RENOVA.search(titulo) and RENOVA.search(m.get("titulo") or "") and _quando(m)[:10] != dia:
            continue
        comuns = p & p_nova
        menor = min(soma(p), soma(p_nova))
        nota = soma(comuns) / menor if menor > 0 else 0
        fortes, total = nomes_em_comum(e_nova, entidades(texto_de(m)))
        foto = bool(f_nova and f_nova & fotos_de(m))
        if fortes >= 1 or total >= 2 or foto or (nota >= ASSUNTO_MINIMO and len(comuns) >= 4):
            achadas.append((nota + foto, _quando(m), m))
    achadas.sort(key=lambda x: x[:2], reverse=True)
    return [m for _, _, m in achadas[:MAX_CONFERENCIAS]]


def conferir(nova, antiga):
    """Pergunta ao Claude. Devolve 'MESMO', 'DESDOBRAMENTO', 'DIFERENTE' ou None (se falhar)."""
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return None
    pedido = (
        "Você é editor de um portal de notícias e não pode deixar sair a mesma notícia duas vezes. "
        "Compare as duas notícias e responda com UMA palavra:\n"
        "MESMO = contam o mesmo fato, mesmo com palavras, fontes, horários ou detalhes diferentes. Também é MESMO "
        "quando a nova só acrescenta detalhe (horário, nome do hospital ou do lugar, 'segundo o hospital', "
        "'a família confirmou', nova declaração dizendo a mesma coisa, outra fonte, placar repetido, mais fotos).\n"
        "DESDOBRAMENTO = o fato MUDOU DE ESTADO e isso é notícia nova sobre a mesma pessoa ou assunto. Exemplos: "
        "estava internado e agora morreu ou teve alta; foi preso e agora foi solto ou condenado; concorria e agora "
        "venceu ou perdeu; evento marcado e agora foi cancelado ou adiado; jogo de ida e agora jogo de volta; "
        "anúncio e agora estreia ou lançamento de fato.\n"
        "DIFERENTE = são fatos diferentes, mesmo envolvendo a mesma pessoa, time ou cidade (ex.: um show e, em "
        "outro assunto, um prêmio; o mesmo tipo de evento em cidades diferentes; dois crimes ou acidentes com vítima, "
        "local ou circunstância diferentes; serviço que se renova, com dados novos: vagas do PAT ou de uma empresa, previsão "
        "do tempo, boletim da dengue, agenda do dia).\n\n"
        f"JÁ PUBLICADA: {texto_de(antiga)[:700]}\n\nNOVA: {texto_de(nova)[:700]}"
    )
    corpo = json.dumps({"model": MODELO, "max_tokens": 1000,
                        "messages": [{"role": "user", "content": pedido}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
        "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    resposta = None
    for tentativa in range(4):  # a API às vezes pede para esperar (muitas consultas seguidas)
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                dados = json.loads(r.read())
            resposta = " ".join(b.get("text", "") for b in dados.get("content", []) if b.get("type") == "text").upper()
            if not resposta:
                ULTIMO_ERRO[0] = f"sem texto ({dados.get('stop_reason')})"
                resposta = None
                continue
            break
        except urllib.error.HTTPError as e:
            ULTIMO_ERRO[0] = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 529):
                time.sleep(5 * (tentativa + 1))
                continue
            return None
        except Exception as e:
            ULTIMO_ERRO[0] = str(e)[:100]
            time.sleep(3)
    if resposta is None:
        return None
    for palavra in ("DESDOBRAMENTO", "DIFERENTE", "MESMO"):
        if palavra in resposta:
            return palavra
    return None


ULTIMO_VEREDITO = [""]  # "DESDOBRAMENTO" quando a nova é a virada de uma já publicada


def repetida(nova, lista):
    """True = mesmo fato já publicado; None = não deu para conferir (segurar); False = pode publicar.
    Devolve (resultado, matéria antiga ou None). Depois de False, ULTIMO_VEREDITO diz se foi virada."""
    ULTIMO_VEREDITO[0] = ""
    for antiga in suspeitas(nova, lista):
        veredito = conferir(nova, antiga)
        if veredito is None:
            return None, antiga
        if veredito == "MESMO":
            return True, antiga
        if veredito == "DESDOBRAMENTO":
            ULTIMO_VEREDITO[0] = "DESDOBRAMENTO"
    return False, None


def foto_repetida(url, lista):
    """Matéria da lista que já usou esta foto (ou None). Regra: a mesma foto não é capa de duas matérias."""
    k = chave_foto(url)
    if not k:
        return None
    for m in lista:
        if k in fotos_de(m):
            return m
    return None


_CACHE_SITE = {}


def do_site(url_rss):
    """Matérias do RSS geral do site (inclui as que assessorias e funerárias digitam direto no painel).
    Lê uma vez por rodada; se o site não responder, devolve lista vazia (o robô segue com o próprio registro)."""
    if url_rss in _CACHE_SITE:
        return _CACHE_SITE[url_rss]
    itens = []
    try:
        req = urllib.request.Request(url_rss, headers={"User-Agent": "Mozilla/5.0 (robo anti-repeticao)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            x = r.read().decode("utf-8", "replace")
        import html as _html
        for it in re.findall(r"<item>(.*?)</item>", x, re.S):
            def campo(nome):
                m = re.search(rf"<{nome}[^>]*>(.*?)</{nome}>", it, re.S)
                v = m.group(1) if m else ""
                v = re.sub(r"^<!\[CDATA\[|\]\]>$", "", v.strip())
                return _html.unescape(re.sub(r"<[^>]+>", " ", v)).strip()
            foto = re.search(r"<media:content[^>]+url=\"([^\"]+)\"", it) or re.search(r"<enclosure[^>]+url=\"([^\"]+)\"", it)
            try:
                quando = parsedate_to_datetime(campo("pubDate"))
            except Exception:
                quando = None
            if quando and datetime.now(timezone.utc) - quando > timedelta(days=DIAS_JANELA):
                continue
            itens.append({"titulo": campo("title"), "linha_fina": campo("description")[:400], "link": campo("link"),
                          "imagem": _html.unescape(foto.group(1)) if foto else "",
                          "publicado_em": quando.isoformat() if quando else "", "do_site": True})
    except Exception as e:
        ULTIMO_ERRO[0] = f"RSS do site: {str(e)[:80]}"
    _CACHE_SITE[url_rss] = itens
    return itens


def com_site(lista, url_rss, links_ja=None):
    """Junta a lista do robô com as matérias do site que o robô não tem (sem repetir pelo link)."""
    links = set(links_ja or ()) | {m.get("link") for m in lista}
    return list(lista) + [m for m in do_site(url_rss) if m.get("link") not in links]
