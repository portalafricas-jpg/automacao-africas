"""Araraquara News: as agendas culturais de TODA a cultura da cidade e da região (19/12/2026, pedido do Washington).

Séries (todas às 7h, categoria cultura):
  - segunda: "Agenda cultural"   (a semana, de segunda a domingo)
  - sexta:   "Sextou"            (o que tem na sexta)
  - sábado:  "Sábado cultural"   (o que tem no sábado)
  - domingo: "Domingo cultural"  (o que tem no domingo)

De onde vem a programação (nunca só do Sesc):
  1) as matérias de cultura e de região que já saíram no site nos últimos 30 dias (Prefeituras, Sesc, Sesi, Uniara,
     Teatro Municipal, Matão, Ibaté...), que já vieram de e-mail, Instagram oficial e sites das fontes;
  2) o guia mensal do Sesc (PDF que chega por e-mail).
Fotos: as fotos das próprias matérias de cada evento e as do guia do Sesc. Cada foto é conferida com o SEU evento
(regra foto × nome), nunca uma foto contra a agenda inteira. Fotos de jornal proibido (g1, São Carlos Agora, Portal
Morada, Araraquara Agora) ficam de fora. Cada evento entra com a sua foto no corpo: o robô das redes transforma isso
em carrossel (capa com título + uma tela por evento + tela do APP). Nunca sai só texto: sem 2 fotos, não publica.

Trava (erro de 18/12/2026): a agenda só fica marcada como feita quando a matéria entra na fila de publicação.
Se não sair, tenta de novo na rodada seguinte (no máximo 6 tentativas no dia, para não gastar).
Teste sem publicar:  python araraquara/agenda_cultural.py teste sabado
"""
import json
import os
import re
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
sys.path.insert(0, PASTA)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import robo  # noqa: E402
import triagem_an as TA  # noqa: E402

SP = timezone(timedelta(hours=-3))
ARQ_FEITOS = os.path.join(AQUI, "estado", "agenda-cultural-feitos.json")
ARQ_FILA = os.path.join(AQUI, "estado", "fila-pronta-sesc.json")
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
SERIES = {0: ("semana", "Agenda cultural", 7), 4: ("sextou", "Sextou", 1), 5: ("sabado", "Sábado cultural", 1),
          6: ("domingo", "Domingo cultural", 1)}
MAX_TENTATIVAS = 6
FOTO_PROIBIDA = re.compile(r"glbimg|g1\.globo|saocarlosagora|portalmorada|araraquaraagora|regi[aã]o ?(em)? ?destake|wikimedia|wikipedia", re.I)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}

FERRAMENTA = {"name": "agenda_cultural", "description": "Monta a agenda cultural do Araraquara News.",
    "input_schema": {"type": "object", "properties": {
        "titulo": {"type": "string", "description": "Começa com o nome da série e dois-pontos (ex.: 'Sextou: samba, Natal e teatro em Araraquara'). Até 90 caracteres. Sem data."},
        "linha_fina": {"type": "string", "description": "Uma frase convidativa, até 200 caracteres."},
        "abertura": {"type": "string", "description": "1 parágrafo curto de abertura (texto puro), animado e útil."},
        "eventos": {"type": "array", "description": "TODOS os eventos que acontecem nos dias pedidos (até 10), os mais fortes primeiro: festivais, shows em praça e programações grandes vêm antes das atividades pequenas.",
            "items": {"type": "object", "properties": {
                "nome": {"type": "string", "description": "Nome do evento ou atração."},
                "quando": {"type": "string", "description": "Dia e horário, como está na fonte (ex.: 'sábado (20), às 20h')."},
                "onde": {"type": "string", "description": "Local e cidade."},
                "preco": {"type": "string", "description": "Grátis, valor ou 'não informado'."},
                "texto": {"type": "string", "description": "1 ou 2 frases sobre o evento, sem inventar nada."},
                "fonte": {"type": "string", "description": "'m<N>' se veio da matéria N, 'i<N>' se veio do post N do Instagram, ou 'guia' se veio do guia do Sesc."},
                "foto_post": {"type": "string", "description": "'i<N>' do post do Instagram oficial que é DESTE evento (para a foto), se houver; senão vazio."},
                "no_periodo": {"type": "boolean", "description": "true só se o evento acontece em um dos dias pedidos."},
                "quem_aparece": {"type": "string", "description": "Quem ou o que a foto deve mostrar (artista, grupo, espetáculo, local)."},
                "link_inscricao": {"type": "string", "description": "Link de ingresso ou inscrição, se a fonte trouxer; senão vazio."},
                "arrobas": {"type": "array", "items": {"type": "string"}, "description": "@ oficiais citados na fonte (Sesc, artista, prefeitura)."}},
                "required": ["nome", "quando", "onde", "texto", "fonte", "quem_aparece", "no_periodo"]}}},
        "required": ["titulo", "linha_fina", "abertura", "eventos"]}}

INSTRUCAO = """Você é editor de cultura do Araraquara News (jornal de Araraquara e região, SP). Monte a agenda cultural
da série pedida com TODA a programação cultural (shows, teatro, cinema, exposições, feiras, festas, Natal, oficinas,
eventos de rua), não só de um lugar. Use SÓ o que está nas matérias e no guia que você recebe: não invente evento,
horário, preço nem local. Entra só o que acontece nos dias pedidos (evento de vários dias entra se um dos dias cair
no período). Araraquara primeiro; depois as cidades da região (Matão, Ibaté, Américo Brasiliense, Santa Lúcia,
Rincão, Gavião Peixoto, Motuca, Boa Esperança do Sul, Trabiju, Nova Europa, Itápolis, Tabatinga). Eventos já
passados ficam de fora. Nada de publicidade de curso. Linguagem simples, próxima e animada, sem exagero.
Eventos fora dos dias pedidos NÃO entram na lista (nem com aviso). Quando houver post do Instagram oficial do
mesmo evento, indique-o em foto_post. Título: começa com o nome da série e dois-pontos, diz o que tem de mais forte e não leva data. Se não houver pelo
menos 3 eventos nos dias pedidos, devolva a lista de eventos vazia."""


def ler_url(url, limite=3_000_000):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read(limite)


MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def menciona(texto, ini, dias, recente):
    """O texto fala de algum dos dias da agenda? (data, '(19)', '19 de dezembro', intervalo 'de 18 a 20' ou, se a
    matéria/post é desta semana, o nome do dia). Corta o resto antes de mandar ao Claude (o modelo se perde com muito texto)."""
    t = (texto or "").lower()
    for k in range(dias):
        d = ini + timedelta(days=k)
        if re.search(rf"\b0?{d.day}/0?{d.month}\b|\(0?{d.day}\)|\b0?{d.day} de {MESES[d.month - 1]}|\bdia 0?{d.day}\b", t):
            return True
        for a, b in re.findall(r"\b(?:de|entre) (\d{1,2})(?:/\d{1,2})? (?:a|e|até) (\d{1,2})\b", t):
            if int(a) <= d.day <= int(b):
                return True
        if recente and re.search(rf"\b{['segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado', 'domingo'][d.weekday()]}|fim de semana", t):
            return True
    return False


def links_do_site():
    """Título da matéria -> endereço dela no nosso site (RSS geral), para a agenda levar o leitor para as nossas matérias."""
    try:
        x = ler_url(TA.RSS_SITE).decode("utf-8", "ignore")
    except Exception:
        return {}
    saida = {}
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
        l = re.search(r"<link>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</link>", it, re.S)
        if t and l:
            saida[TA._norm(t.group(1))] = l.group(1).strip()
    return saida


def materias_candidatas():
    pub = TA.ler(TA.ARQ_PUBLICADAS, [])
    lim = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    cult = re.compile(r"show|teatro|cinema|filme|exposi|feira|festa|festival|natal|natalin|cantata|coral|samba|m[uú]sic|"
                      r"dan[çc]a|espet[aá]culo|oficina|cultur|sesc|sesi|circo|apresenta|parada|papai noel|bazar|carnaval", re.I)
    lista = []
    for m in pub:
        if (m.get("publicado_em") or "") < lim:
            continue
        cat = (m.get("categoria") or "").lower()
        texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.get("corpo_html") or "")).strip()
        if cat == "cultura" or (cat in ("regiao", "cotidiano") and cult.search(m.get("titulo", "") + " " + texto[:600])):
            if re.match(r"(Agenda cultural|Sextou|S[aá]bado cultural|Domingo cultural)\b", m.get("titulo", ""), re.I):
                continue    # não recicla agenda antiga
            lista.append(dict(m, _texto=texto, _cult=cat == "cultura"))
    cultura = [m for m in lista if m["_cult"]][-45:]
    outras = [m for m in lista if not m["_cult"]][-35:]
    return cultura + outras


FONTES_IG = ["sescararaquara", "sesisp.araraquara", "prefeituradeararaquara", "prefeituradematao", "moviecomcinemas"]


def posts_instagram():
    """Últimos posts de foto dos perfis oficiais de cultura (mesma consulta oficial da Meta do robô do site)."""
    try:
        import robo_an
    except Exception as e:
        print(f"  Instagram das fontes indisponível ({type(e).__name__}).")
        return []
    saida = []
    for u in FONTES_IG:
        try:
            for it in robo_an.ler_instagram({"usuario": u, "credito": f"Divulgação / @{u}"}):
                if it.get("data") and it["data"] < datetime.now(timezone.utc) - timedelta(days=20):
                    continue
                saida.append({"perfil": u, "legenda": it["descricao"][:900], "fotos": it["ig"]["fotos"], "link": it["link"]})
        except Exception as e:
            print(f"  Instagram @{u}: {type(e).__name__}")
    return saida[:40]


def fotos_da_materia(m):
    urls = [m.get("imagem") or ""] + re.findall(r'<img[^>]+src="([^"]+)"', m.get("corpo_html") or "")
    return [u for u in dict.fromkeys(urls) if u.startswith("http") and not FOTO_PROIBIDA.search(u + " " + (m.get("credito_imagem") or ""))][:4]


def baixar(url, pasta, nome):
    try:
        dados = ler_url(url)
        if len(dados) < 8000:
            return None
        cam = os.path.join(pasta, nome)
        open(cam, "wb").write(dados)
        from PIL import Image
        Image.open(cam).convert("RGB").save(cam, "JPEG", quality=90)
        return cam
    except Exception:
        return None


def foto_do_evento(ev, mats, guia, pasta_guia, tmp, i, posts=()):
    """Devolve (caminho, legenda, crédito) da foto conferida para ESTE evento, ou None."""
    import triagem_auto as TAU
    cands, credito_padrao = [], "Divulgação"
    f = ev.get("fonte") or ""
    if f.startswith("m") and f[1:].isdigit() and int(f[1:]) < len(mats):
        # Foto da nossa própria matéria do evento: já passou na conferência quando a matéria saiu (inclusive cartaz ou
        # flyer oficial, que vai inteiro). Usa direto, só barrando jornal proibido (Washington, 19/12/2026: "se você
        # subiu fotos durante a semana, por que não aceitou?").
        m = mats[int(f[1:])]
        for j, u in enumerate(fotos_da_materia(m)):
            cam = baixar(u, tmp, f"ev{i}-{j}.jpg")
            if cam:
                return cam, ev["nome"], m.get("credito_imagem") or "Divulgação"
    for ref in dict.fromkeys([ev.get("foto_post") or "", ev.get("fonte") or ""]):
        # post oficial no Instagram da fonte (Sesc, Sesi, Prefeitura...). Um post de agenda traz várias atrações e uma
        # capa genérica ("agenda cultural"), então as telas passam pela conferência com ESTE evento (19/12/2026).
        if ref.startswith("i") and ref[1:].isdigit() and int(ref[1:]) < len(posts):
            p = posts[int(ref[1:])]
            telas = [(f"ig{j}.jpg", c) for j, u in enumerate(p["fotos"][:7]) if (c := baixar(u, tmp, f"ev{i}-ig{j}.jpg"))]
            if telas:
                try:
                    import triagem_auto as TAU
                    ok, _ = TAU.conferir_fotos(telas, f"Evento da agenda cultural: {ev['nome']}\nA foto deve mostrar: "
                                               f"{ev.get('quem_aparece') or ev['nome']}. Capa genérica de agenda (só texto, sem o "
                                               f"evento) NÃO serve.\nLegenda do post: {p['legenda'][:1500]}")
                except Exception:
                    ok = []
                if ok:
                    return ok[0][0], ev["nome"], f"Divulgação / @{p['perfil']}"
    if guia:
        palavras = re.findall(r"\w{4,}", (ev.get("quem_aparece") or ev["nome"]).lower())[:3]
        pags = {pg["pagina"] for pg in guia["paginas"] if palavras and all(p in pg["texto"].lower() for p in palavras[:2])}
        for g in [g for g in guia["fotos"] if g["pagina"] in pags][:4]:
            cands.append((g["arquivo"], os.path.join(pasta_guia, g["arquivo"])))
        credito_padrao = "Divulgação/Sesc Araraquara"
    if not cands:
        return None
    try:
        aprovadas, credito = TAU.conferir_fotos(cands[:6], f"Evento da agenda cultural: {ev['nome']}\nA foto deve mostrar: "
                                                f"{ev.get('quem_aparece') or ev['nome']}\nLocal: {ev.get('onde', '')}\n{ev.get('texto', '')}")
    except Exception as e:
        print(f"  Conferência da foto de '{ev['nome']}' falhou ({type(e).__name__}).")
        return None
    if not aprovadas:
        return None
    return aprovadas[0][0], ev["nome"], credito_padrao     # foto do guia: crédito sempre do Sesc


def montar_agenda(tipo, serie, ini, dias, teste=False):
    fim0 = ini + timedelta(days=dias - 1)
    uma_semana = (datetime.now(timezone.utc) - timedelta(days=6)).isoformat()
    mats = [m for m in materias_candidatas() if menciona(m["titulo"] + " " + m["_texto"], ini, dias,
                                                         (m.get("publicado_em") or "") >= uma_semana)]
    posts = [p for p in posts_instagram() if menciona(p["legenda"], ini, dias, True)]
    print(f"  {len(mats)} matérias e {len(posts)} posts falam dos dias da agenda.")
    guia, pasta_guia = None, None
    at = TA.ler(os.path.join(TA.PASTA_GUIAS, "atual.json"), None)
    if at:
        pasta_guia = os.path.join(TA.PASTA_GUIAS, at["pasta"])
        guia = TA.ler(os.path.join(pasta_guia, "guia.json"), None)
    fim = ini + timedelta(days=dias - 1)
    periodo = (f"de {ini:%d/%m} ({DIAS[ini.weekday()]}) a {fim:%d/%m} ({DIAS[fim.weekday()]})" if dias > 1
               else f"{ini:%d/%m} ({DIAS[ini.weekday()]})")
    lista = "\n\n".join(f"[m{i}] {m['titulo']} | cidade: {m.get('cidade_do_fato', '')} | publicada em {m.get('publicado_em', '')[:10]}\n"
                        f"{m['_texto'][:1200]}" for i, m in enumerate(mats))
    texto_guia = ("\n\n".join(f"[página {pg['pagina']}]\n{pg['texto']}" for pg in guia["paginas"]))[:40000] if guia else "(sem guia)"
    pedido = (f"ATENÇÃO: liste TODOS os eventos que acontecem em {periodo}, procurando em TODAS as matérias, posts e no guia. "
              f"Evento de vários dias que inclui {periodo} conta. Programação que 'segue' ou 'continua' nesses dias conta.\n\n"
              f"DATA DE HOJE: {datetime.now(SP):%d/%m/%Y} ({DIAS[datetime.now(SP).weekday()]})\n"
              f"SÉRIE: {serie}\nDIAS DA AGENDA: {periodo}\n\nMATÉRIAS DE CULTURA E REGIÃO JÁ PUBLICADAS:\n{lista}\n\n"
              "POSTS DO INSTAGRAM OFICIAL DAS FONTES:\n" + "\n\n".join(f"[i{i}] @{p['perfil']}: {p['legenda']}" for i, p in enumerate(posts)) +
              f"\n\nGUIA DO SESC ARARAQUARA:\n{texto_guia}")
    linha = open(TA.ARQ_LINHA, encoding="utf-8").read()
    r = robo.enviar_claude(INSTRUCAO, pedido, FERRAMENTA, max_tokens=6000, fixo=linha)
    for e in r.get("eventos") or []:
        print(f"    evento: {e.get('nome', '')[:60]} | {e.get('quando', '')[:40]} | fonte {e.get('fonte')} | foto {e.get('foto_post') or '-'} | no dia: {e.get('no_periodo')}")
    eventos = [e for e in (r.get("eventos") or []) if e.get("no_periodo") is not False]
    print(f"  {serie}: {len(eventos)} eventos escolhidos.")
    if len(eventos) < 3:
        return None, "menos de 3 eventos nos dias pedidos"
    if not r.get("titulo", "").lower().startswith(serie.lower()):
        r["titulo"] = f"{serie}: {r.get('titulo', '').split(':', 1)[-1].strip()}"
    links = links_do_site()
    tmp = tempfile.mkdtemp()
    fotos, blocos, arrobas, vistas, nomes_fotos = [], [], set(), set(), []
    for i, ev in enumerate(eventos[:10]):
        foto = foto_do_evento(ev, mats, guia, pasta_guia, tmp, i, posts)
        if foto:      # a mesma foto não aparece em dois eventos
            import hashlib
            h = hashlib.md5(open(foto[0], "rb").read()).hexdigest()
            foto = None if h in vistas else foto
            vistas.add(h)
        f = ev.get("fonte") or ""
        m = mats[int(f[1:])] if f.startswith("m") and f[1:].isdigit() and int(f[1:]) < len(mats) else None
        link_site = links.get(TA._norm(m["titulo"])) if m else ""
        partes = [f"<h2>{ev['nome']}</h2>"]
        if foto:
            fotos.append(foto)
            nomes_fotos.append({"titulo": ev["nome"], "apoio": (ev.get("onde") or "")[:45], "data": (ev.get("quando") or "")[:40]})
            partes.append(f"@@FOTO{len(fotos) - 1}@@")
        info = " | ".join(x for x in [f"<strong>Quando:</strong> {ev['quando']}", f"<strong>Onde:</strong> {ev['onde']}",
                                       f"<strong>Entrada:</strong> {ev['preco']}" if ev.get("preco") and "não informado" not in ev["preco"] else ""] if x)
        partes.append(f"<p>{info}</p><p>{ev['texto']}</p>")
        if ev.get("link_inscricao"):
            partes.append(f'<p><a href="{ev["link_inscricao"]}">Ingressos e inscrições</a></p>')
        if link_site:
            partes.append(f'<p><a href="{link_site}">Leia a matéria completa</a></p>')
        blocos.append("".join(partes))
        arrobas.update(a for a in (ev.get("arrobas") or []) if a)
    if len(fotos) < 2:
        return None, f"só {len(fotos)} foto(s) conferida(s); agenda sem fotos não sai"
    pasta_rel = f"araraquara/materias/agenda-{datetime.now(SP):%Y-%m-%d}-{tipo}"
    urls = TA.guardar_fotos(pasta_rel, [(c, leg) for c, leg, _ in fotos]) if not teste else [(c, leg) for c, leg, _ in fotos]
    corpo = f"<p>{r['abertura']}</p>" + "".join(blocos)
    for k, (u, leg) in enumerate(urls):
        cred = fotos[k][2]
        tag = "" if k == 0 else f'<p><img src="{u}" alt="{leg}"></p><p><em>{leg} (Foto: {cred})</em></p>'
        corpo = corpo.replace(f"@@FOTO{k}@@", tag)
    corpo = re.sub(r"@@FOTO\d+@@", "", corpo)
    m = {"titulo": r["titulo"], "linha_fina": r["linha_fina"], "corpo_html": corpo, "categoria": "cultura",
         "cidade_do_fato": "Araraquara", "tema_foto": "nenhum", "nota": 9, "prioridade": "alta", "publicar_em": "",
         "arrobas": sorted(arrobas)[:4], "link_fonte": TA.SITE}
    pronta = TA.montar(m, urls[:1], fotos[0][2], None, f"agenda-cultural-{tipo}-{ini:%Y-%m-%d}", TA.SITE)
    pronta["fonte_nome"], pronta["veiculo"] = "Agenda cultural do Araraquara News", "site"
    pronta["serie_fixa"] = True
    # nome do evento de cada foto, para a tela do carrossel (Washington, 28/12/2026): o nome vem do próprio evento
    pronta["telas_titulos"] = [{"foto": urls[k][0], **nomes_fotos[k]} for k in range(len(urls))]
    if not teste:
        TA.gravar(os.path.join(PASTA, pasta_rel, "materia.json"), pronta)
    return pronta, f"{len(eventos)} eventos, {len(fotos)} fotos"


def main():
    agora = datetime.now(SP)
    teste = len(sys.argv) > 1 and sys.argv[1] == "teste"
    if teste:
        alvo = {"semana": 0, "sextou": 4, "sabado": 5, "domingo": 6}[sys.argv[2] if len(sys.argv) > 2 else "sabado"]
        ini = agora.date() + timedelta(days=(alvo - agora.weekday()) % 7)
        tipo, serie, dias = SERIES[alvo]
        pronta, motivo = montar_agenda(tipo, serie, ini, dias, teste=True)
        print(json.dumps(pronta, ensure_ascii=False, indent=1)[:6000] if pronta else f"Não sairia: {motivo}")
        return
    # 28/12/2026 (Washington): a Agenda cultural de segunda sai às 20h; as outras séries continuam a partir das 7h
    hora_minima = {0: 20, 4: 18, 5: 9, 6: 9}.get(agora.weekday(), 7)   # 28/12: segunda 20h, sextou 18h, sábado e domingo a partir das 9h
    # Washington (28/12/2026): sem agenda de segunda-feira; a semana começa a sair na terça. Sextou, sábado e domingo seguem.
    if agora.weekday() == 0 or agora.weekday() not in SERIES or agora.hour < hora_minima:
        return
    tipo, serie, dias = SERIES[agora.weekday()]
    chave = f"{tipo}-{agora:%Y-%m-%d}"
    feitos = TA.ler(ARQ_FEITOS, {"feitos": [], "tentativas": {}})
    if chave in feitos["feitos"] or feitos["tentativas"].get(chave, 0) >= MAX_TENTATIVAS:
        return
    feitos["tentativas"][chave] = feitos["tentativas"].get(chave, 0) + 1
    try:
        pronta, motivo = montar_agenda(tipo, serie, agora.date(), dias)
    except robo.ErroAPI as e:
        pronta, motivo = None, f"Claude indisponível ({e})"
    if pronta:
        fila = TA.ler(ARQ_FILA, [])
        fila.append(pronta)
        TA.gravar(ARQ_FILA, fila[-100:])
        feitos["feitos"] = (feitos["feitos"] + [chave])[-60:]
        print(f"{serie}: na fila ({motivo}): {pronta['titulo']}")
    else:
        print(f"{serie}: não saiu nesta rodada ({motivo}); tenta de novo na próxima "
              f"({feitos['tentativas'][chave]} de {MAX_TENTATIVAS}).")
    feitos["tentativas"] = dict(list(feitos["tentativas"].items())[-30:])
    TA.gravar(ARQ_FEITOS, feitos)


if __name__ == "__main__":
    main()
