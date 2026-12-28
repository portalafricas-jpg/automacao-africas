"""Cinema em Araraquara pelo site do Moviecom (pedido do Washington em 17/12/2026).

A programação vem do servidor do app (app-araraquara.../api/filmes), que lê o site do Moviecom Jaraguá uma vez por dia,
de manhã. Regras:
  - Quinta-feira (dia de estreia): matéria "Cinema em Araraquara" com os filmes da semana e, para cada estreia nova,
    uma matéria própria do lançamento, com o trailer que o próprio Moviecom usa e o cartaz oficial (crédito Divulgação).
  - Nos outros dias: só se entrar filme novo no meio da semana (vira matéria própria).
  - Novidades do Moviecom (moviecom.com.br/novidades): a matéria de destaque do lançamento sai no site deles na segunda ou
    terça; cada novidade nova dos últimos 7 dias vira matéria nossa antes da estreia (no máximo 2 por dia), com o trailer.
  - O e-mail semanal do Moviecom continua chegando pela triagem; lá a programação do site entra junto para comparar,
    e o que já saiu pelo site é marcado como repetido.
  - Roda uma vez por dia (depois das 7h); o resto do dia sai sem gastar nada.
As matérias vão para a mesma fila das pautas por e-mail (triagem_an), e o robô do Araraquara News publica.
Sábado (19/12/2026, pedido do Washington): "Cinema em Araraquara: filmes do fim de semana", com os filmes do Moviecom
e também os do Sesc (pelo guia mensal), quando houver. Fotos: os BANNERS oficiais (cartazes) de cada filme, do site do
Moviecom, e não a capa do vídeo; viram o carrossel. Trava: a semana e o fim de semana só ficam marcados como feitos
quando a matéria entra na fila (no máximo 6 tentativas no dia).
Pendente: e-mail semanal (quinta) para Carolina Melo, gerente do Moviecom, quando o Washington passar o endereço."""
import json
import os
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import triagem_an as t  # noqa: E402

API = "https://app-araraquara.africasplay.workers.dev/api/filmes"
ESTADO = os.path.join(AQUI, "estado", "cinema.json")
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def programacao(f):
    linhas = [f"FILME: {f['nome']}", f"Classificação: {f.get('classificacao') or 'não informada'} | {f.get('duracao')} minutos | {f.get('genero')}",
              f"Sinopse oficial: {f.get('texto') or ''}"]
    for s in f.get("sessoes") or []:
        linhas.append(f"Sessão de hoje: {s['sala']} {('(' + ('dublado' if s['tipo'] == 'DUB' else 'legendado' if s['tipo'] == 'LEG' else s['tipo']) + ')') if s['tipo'] else ''}: {', '.join(s['horas'])}")
    linhas.append(f"Ingressos: {f.get('comprar')}")
    return "\n".join(linhas)


def main():
    hoje = t.agora()
    est = t.ler(ESTADO, {"dia": "", "semana": "", "vistos": [], "novidades": []})
    est.setdefault("novidades", [])
    dia = f"{hoje:%Y-%m-%d}"
    tent = est.setdefault("tentativas", {})
    fds = hoje.weekday() == 4 and est.get("fds") != dia and tent.get("fds-" + dia, 0) < 6   # 28/12: cinema de fim de semana sai na sexta, 18h30
    quinta_pendente = hoje.weekday() == 3 and est.get("semana") != f"{hoje:%G-%V}" and tent.get("semana-" + dia, 0) < 6
    if fds and (hoje.hour, hoje.minute) < (18, 30):
        return
    if hoje.hour < 18 or (est.get("dia") == dia and not fds and not quinta_pendente):   # quinta às 18h (noite)
        return
    with urllib.request.urlopen(urllib.request.Request(API, headers={"User-Agent": "robo-araraquara"}), timeout=60) as r:
        dados = json.load(r)
    filmes = dados.get("filmes") or []
    if not filmes or "site do cinema" not in (dados.get("fonte") or ""):
        print("  Cinema: programação do Moviecom ainda não lida hoje; tento na próxima rodada.")
        return
    semana = f"{hoje:%G-%V}"
    novos = [f for f in filmes if f["id"] not in est["vistos"]]
    quinta = quinta_pendente
    ja_feito_hoje = est.get("dia") == dia
    if quinta:
        tent["semana-" + dia] = tent.get("semana-" + dia, 0) + 1
    if fds:
        tent["fds-" + dia] = tent.get("fds-" + dia, 0) + 1
    pedidos = []
    if fds:
        pedidos.append(("fds", None, "Escreva UMA matéria da série \"Cinema em Araraquara\" com o título começando por "
                        "\"Cinema em Araraquara: filmes do fim de semana\" (sem data no título). Liste TODOS os filmes em cartaz no "
                        "Moviecom do Shopping Jaraguá neste sábado e domingo (estreias primeiro), com classificação, gênero, uma frase "
                        "sobre a história e os horários de sábado (diga que os de domingo podem mudar e que estão no link de ingressos). "
                        "Se o guia do Sesc abaixo tiver sessão de cinema neste sábado ou domingo, inclua também, com local e horário. "
                        "Categoria cultura, publicar_em vazio. Preencha trailer com o nome do principal filme. É a agenda fixa "
                        "de todo sábado: NÃO é repetida das matérias de cinema da semana.\n\n"
                        + "\n\n".join(programacao(f) for f in filmes) + cinema_do_sesc()))
    if quinta:
        pedidos.append(("semana", None, "Escreva UMA matéria da série \"Cinema em Araraquara\" com os filmes em cartaz nesta semana "
                        "no Moviecom do Shopping Jaraguá (estreias primeiro), com classificação e os horários de hoje. Categoria cultura, "
                        "publicar_em vazio. Preencha trailer com o nome do principal filme.\n\n" + "\n\n".join(programacao(f) for f in filmes)))
    for f in ([] if ja_feito_hoje else novos[:3]):
        pedidos.append(("filme", f, f"Escreva UMA matéria própria sobre o filme {f['nome']}, que entrou em cartaz no Moviecom do Shopping "
                        f"Jaraguá: a história (pela sinopse oficial), por que vale ver, classificação e os horários de hoje. Categoria cultura, "
                        f"publicar_em vazio. Não invente elenco nem informação que não esteja aqui.\n\n{programacao(f)}"))
    import html as _h
    for nv in ([] if ja_feito_hoje else [n for n in (dados.get("novidades") or []) if n["link"] not in est["novidades"]][:2]):
        titulo = _h.unescape(nv.get("titulo") or "")
        filme = next((f for f in filmes if f["nome"].split(":")[0].lower() in titulo.lower()), None)
        extra = ("\n\nEM CARTAZ NO MOVIECOM JARAGUÁ:\n" + programacao(filme)) if filme else ""
        pedidos.append(("novidade", {**(filme or {}), "id": (filme or {}).get("id") or t.slug(titulo, 40), "nome": (filme or {}).get("nome") or titulo,
                        "cartaz": nv.get("imagem", "").replace("-300x188", ""), "trailer": (filme or {}).get("trailer") or "",
                        "comprar": (filme or {}).get("comprar") or nv["link"], "_busca": titulo},
                        f"Escreva UMA matéria para o público de Araraquara a partir desta novidade publicada pelo Moviecom (rede do cinema do "
                        f"Shopping Jaraguá). Reescreva com as nossas palavras, sem copiar frases. Se for ranking de bilheteria nacional "
                        f"ou assunto sem ligação com o cinema daqui, responda relevante=false. Categoria cultura, publicar_em vazio.\n\n"
                        f"TÍTULO: {titulo}\nDATA: {nv['data']}\nTEXTO:\n{_h.unescape(nv.get('texto') or '')[:5000]}{extra}"))
    fila = t.ler(t.ARQ_FILA, [])
    saiu = set()
    for tipo, f, contexto in pedidos:
        try:
            r = t.pedir_ao_claude("PROGRAMAÇÃO OFICIAL DO MOVIECOM (site do cinema, lida hoje). " + contexto, [API])
        except Exception as e:
            print(f"  Cinema: Claude não respondeu ({e}); tento na próxima rodada.")
            return
        if r.get("repetida") or not r.get("materias"):
            print(f"  Cinema: {tipo} não entrou ({r.get('motivo', '')[:80]})")
            continue
        m = r["materias"][0]
        m["nota"], m["categoria"], m["link_fonte"] = max(r.get("nota") or 7, 7), "cultura", (f or filmes[0]).get("comprar") or "https://moviecom.com.br"
        alvo = f or filmes[0]
        trailer = {"id": alvo["trailer"], "titulo": f"Trailer de {alvo['nome']}", "thumb": f"https://i.ytimg.com/vi/{alvo['trailer']}/hqdefault.jpg"} if alvo.get("trailer") \
            else t.buscar_trailer(m.get("trailer") or alvo.get("_busca"))
        if tipo in ("semana", "fds"):      # banners oficiais de todos os filmes (estreias primeiro, como no texto)
            fotos = [(banner(x["cartaz"]), f"Cartaz de {x['nome']}") for x in filmes if x.get("cartaz")][:7]
        else:
            fotos = [(banner(alvo["cartaz"]), "")] if alvo.get("cartaz") else []
        pronta = t.montar(m, fotos, "Divulgação/Moviecom", trailer, f"moviecom-{semana}-{alvo['id']}", m["link_fonte"])
        pronta["veiculo"], pronta["fonte_nome"] = "site", "Moviecom (programação do site)"
        if tipo in ("semana", "fds"):
            pronta["serie_fixa"] = True
        if any(x["id"] == pronta["id"] for x in fila):
            continue
        pasta = f"araraquara/materias/{hoje:%Y-%m-%d}-moviecom-{tipo if tipo in ('semana', 'fds') else alvo['id']}"
        t.gravar(os.path.join(t.PASTA, pasta, "materia.json"), pronta)
        if tipo in ("semana", "fds"):     # 25/12/2026: o RSS do site traz só a capa; os banners ficam na pasta da matéria
            salvar_banners(os.path.join(t.PASTA, pasta), fotos)
        fila.append(pronta)
        saiu.add(tipo)
        print(f"  Cinema: matéria pronta na fila: {pronta['titulo']}")
    t.gravar(t.ARQ_FILA, fila[-300:])
    est.update({"dia": dia, "vistos": sorted(set(est["vistos"]) | {f["id"] for f in filmes}),
                "novidades": (est["novidades"] + [n["link"] for n in (dados.get("novidades") or []) if n["link"] not in est["novidades"]][:2])[-60:]})
    if "semana" in saiu:
        est["semana"] = semana
    if "fds" in saiu:
        est["fds"] = dia
    est["tentativas"] = dict(list(tent.items())[-20:])
    t.gravar(ESTADO, est)


def salvar_banners(pasta, fotos):
    """Grava os cartazes na pasta da matéria (foto-1.jpg, foto-2.jpg...). O carrossel do Araraquara News lê essas fotos."""
    os.makedirs(pasta, exist_ok=True)
    n = 0
    for url, _ in fotos:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "robo-araraquara"})
            with urllib.request.urlopen(req, timeout=40) as r:
                dados_img = r.read()
            if len(dados_img) < 2000:
                print(f"  Cinema: cartaz muito pequeno ({len(dados_img)} bytes): {url[-50:]}")
                continue
            n += 1
            with open(os.path.join(pasta, f"foto-{n}.jpg"), "wb") as f:
                f.write(dados_img)
        except Exception as e:
            print(f"  Cinema: cartaz não baixado ({type(e).__name__}): {url[-40:]}")
    print(f"  Cinema: {n} cartaz(es) salvos na pasta da matéria.")


def banner(url):
    return url.replace("-204x300", "").replace("-205x300", "")


def cinema_do_sesc():
    """Páginas do guia do Sesc que falam de cinema ou filme (para o fim de semana)."""
    at = t.ler(os.path.join(t.PASTA_GUIAS, "atual.json"), None)
    if not at:
        return ""
    guia = t.ler(os.path.join(t.PASTA_GUIAS, at["pasta"], "guia.json"), None) or {}
    pags = [pg for pg in guia.get("paginas", []) if any(w in pg["texto"].lower() for w in ("cinema", "filme", "sessão"))]
    return ("\n\nGUIA DO SESC ARARAQUARA (páginas com cinema):\n" + "\n\n".join(pg["texto"] for pg in pags))[:12000] if pags else ""


def backfill_semana(pasta_nome="2026-12-24-moviecom-semana"):
    """25/12/2026 (pedido do Washington): baixa os cartazes que a matéria da semana já traz (site do Moviecom),
    para o carrossel dela. Não depende da API, que deixou de trazer os cartazes."""
    import re as _re
    pasta = os.path.join(t.PASTA, "araraquara", "materias", pasta_nome)
    mj = os.path.join(pasta, "materia.json")
    if not os.path.isfile(mj):
        print(f"  Cinema: {pasta_nome}/materia.json não existe; nada feito.")
        return
    m = t.ler(mj, {})
    urls = [u for u in _re.findall(r'<img[^>]+src="([^"]+)"', m.get("corpo_html", "")) if "moviecom.com.br" in u]
    fotos = [(u, f"Cartaz {i + 1}") for i, u in enumerate(dict.fromkeys(urls))][:7]
    print(f"  Cinema: {len(fotos)} cartaz(es) na matéria da semana.")
    salvar_banners(pasta, fotos)


if __name__ == "__main__":
    if "--backfill-semana" in sys.argv:
        backfill_semana()
    else:
        main()
