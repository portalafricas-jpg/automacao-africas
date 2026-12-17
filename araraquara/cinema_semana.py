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
    if est.get("dia") == f"{hoje:%Y-%m-%d}" or hoje.hour < 7:
        return
    with urllib.request.urlopen(urllib.request.Request(API, headers={"User-Agent": "robo-araraquara"}), timeout=60) as r:
        dados = json.load(r)
    filmes = dados.get("filmes") or []
    if not filmes or "site do cinema" not in (dados.get("fonte") or ""):
        print("  Cinema: programação do Moviecom ainda não lida hoje; tento na próxima rodada.")
        return
    semana = f"{hoje:%G-%V}"
    novos = [f for f in filmes if f["id"] not in est["vistos"]]
    quinta = hoje.weekday() == 3 and est.get("semana") != semana
    pedidos = []
    if quinta:
        pedidos.append(("semana", None, "Escreva UMA matéria da série \"Cinema em Araraquara\" com os filmes em cartaz nesta semana "
                        "no Moviecom do Shopping Jaraguá (estreias primeiro), com classificação e os horários de hoje. Categoria cultura, "
                        "publicar_em vazio. Preencha trailer com o nome do principal filme.\n\n" + "\n\n".join(programacao(f) for f in filmes)))
    for f in novos[:3]:
        pedidos.append(("filme", f, f"Escreva UMA matéria própria sobre o filme {f['nome']}, que entrou em cartaz no Moviecom do Shopping "
                        f"Jaraguá: a história (pela sinopse oficial), por que vale ver, classificação e os horários de hoje. Categoria cultura, "
                        f"publicar_em vazio. Não invente elenco nem informação que não esteja aqui.\n\n{programacao(f)}"))
    import html as _h
    for nv in [n for n in (dados.get("novidades") or []) if n["link"] not in est["novidades"]][:2]:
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
        fotos = [(alvo["cartaz"].replace("-204x300", "").replace("-205x300", ""), "")] if alvo.get("cartaz") else []
        pronta = t.montar(m, fotos, "Divulgação/Moviecom", trailer, f"moviecom-{semana}-{alvo['id']}", m["link_fonte"])
        pronta["veiculo"], pronta["fonte_nome"] = "site", "Moviecom (programação do site)"
        if any(x["id"] == pronta["id"] for x in fila):
            continue
        pasta = f"araraquara/materias/{hoje:%Y-%m-%d}-moviecom-{'semana' if tipo == 'semana' else alvo['id']}"
        t.gravar(os.path.join(t.PASTA, pasta, "materia.json"), pronta)
        fila.append(pronta)
        print(f"  Cinema: matéria pronta na fila: {pronta['titulo']}")
    t.gravar(t.ARQ_FILA, fila[-300:])
    est.update({"dia": f"{hoje:%Y-%m-%d}", "vistos": sorted(set(est["vistos"]) | {f["id"] for f in filmes}),
                "novidades": (est["novidades"] + [n["link"] for n in (dados.get("novidades") or []) if n["link"] not in est["novidades"]][:2])[-60:]})
    if quinta:
        est["semana"] = semana
    t.gravar(ESTADO, est)


if __name__ == "__main__":
    main()
