"""Araraquara News: matérias do guia mensal do Sesc Araraquara, sozinhas (10/12/2026, ritmo aprovado pelo Washington).

O guia (PDF) chega por e-mail; a triagem guarda o texto e as fotos em araraquara/guias/<guia>/ (triagem_an.py).
Este robô roda junto do robô do Araraquara News (a cada 15 minutos) e só age nestes momentos:
  (as agendas da semana, Sextou, Sábado cultural e Domingo cultural ficam em agenda_cultural.py desde 19/12/2026)
  - de segunda a quinta, a partir das 20h: matéria própria dos shows e espetáculos que acontecem amanhã (um dia antes; todos os shows do dia seguinte, sem limite). Sexta fica com o Sextou (28/12/2026).
Cinema das terças do Sesc: com o link do trailer. Sempre @sescararaquara e o @ dos artistas, quando o guia trouxer.
As matérias vão para araraquara/estado/fila-pronta-sesc.json; o robo_an.py publica.
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
sys.path.insert(0, PASTA)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
import robo  # noqa: E402
import triagem_an as TA  # noqa: E402

SP = timezone(timedelta(hours=-3))
ARQ_FEITOS = os.path.join(AQUI, "estado", "sesc-feitos.json")
ARQ_FILA = os.path.join(AQUI, "estado", "fila-pronta-sesc.json")
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]

INSTRUCAO = """

## Sua função agora: REDATOR de cultura do Araraquara News, a partir do GUIA MENSAL DO SESC ARARAQUARA
Use só o que está no guia (não invente). Título pelo assunto, não pela marca ("Agenda cultural: ...", nunca "Sesc tem...").
O Sesc vai no texto. Data, dia da semana, horário, local, preço (ou "grátis") e classificação etária sempre.
Formato jornalístico normal, sem perguntas nos intertítulos. Linha fina obrigatória (80 a 350 caracteres). Corpo até 3.500 caracteres.
Categoria sempre "cultura", cidade_do_fato "Araraquara", tema_foto "nenhum".
Em "quem_aparece" diga o artista, grupo ou espetáculo que a foto de capa deve mostrar.
Em "arrobas" ponha os @ do Instagram dos artistas que o guia trouxer (o @sescararaquara entra sozinho).
Filme (cinema das terças): preencha "trailer" com o nome do filme. Use a ferramenta pautas_araraquara_news
(relevante = true, nota 8, repetida = false)."""

PEDIDOS = {
    "semana": "Escreva UMA matéria: a agenda cultural do Sesc Araraquara de {ini} a {fim} (segunda a domingo), com os destaques "
              "por dia (h2 por dia ou por tipo de atividade).",
    "fds": "Escreva UMA matéria: o fim de semana no Sesc Araraquara, de {ini} a {fim} (sexta a domingo), com shows, espetáculos, "
           "atividades para crianças e o que é grátis.",
    "shows": "Escreva uma matéria PRÓPRIA para cada show, espetáculo de teatro, dança ou circo, ou filme das terças, que acontece em "
             "{ini} ou {fim}: uma matéria para CADA um, sem limite de quantidade. Não repita estes já feitos: {feitos}. Se não houver nenhum, "
             "devolva relevante = false.",
}


def guia_atual():
    at = TA.ler(os.path.join(TA.PASTA_GUIAS, "atual.json"), None)
    if not at:
        return None, None
    pasta = os.path.join(TA.PASTA_GUIAS, at["pasta"])
    return TA.ler(os.path.join(pasta, "guia.json"), None), pasta


def fotos_para(guia, pasta, quem):
    """Fotos das páginas do guia onde aparece o nome do artista/espetáculo (para a conferência foto × nome)."""
    palavras = [p for p in re.findall(r"\w{4,}", (quem or "").lower())][:4]
    paginas = {pg["pagina"] for pg in guia["paginas"] if palavras and all(p in pg["texto"].lower() for p in palavras[:2])}
    return [(f["arquivo"], os.path.join(pasta, f["arquivo"])) for f in guia["fotos"] if f["pagina"] in paginas][:8]


def gerar(tipo, ini, fim, guia, pasta, feitos):
    texto = "\n\n".join(f"[página {pg['pagina']}]\n{pg['texto']}" for pg in guia["paginas"])[:70000]
    pedido = (f"DATA DE HOJE: {datetime.now(SP):%d/%m/%Y} ({DIAS[datetime.now(SP).weekday()]})\n\n"
              + PEDIDOS[tipo].format(ini=ini.strftime("%d/%m (%A)"), fim=fim.strftime("%d/%m (%A)"), feitos=", ".join(feitos[-40:]) or "nenhum")
              + f"\n\nGUIA DO SESC ARARAQUARA ({guia['nome']}):\n{texto}")
    linha = open(TA.ARQ_LINHA, encoding="utf-8").read()
    r = robo.enviar_claude(INSTRUCAO, pedido, TA.FERRAMENTA, max_tokens=16000, fixo=linha)
    if not r.get("relevante") or not r.get("materias"):
        return []
    import triagem_auto as TAU
    saida = []
    for m in r["materias"]:   # 28/12/2026 (Washington): todos os shows do dia seguinte, sem limite
        if not m.get("titulo") or not m.get("corpo_html"):
            continue
        m.update({"categoria": "cultura", "cidade_do_fato": "Araraquara", "tema_foto": "nenhum", "nota": 8,
                  "link_fonte": m.get("link_fonte") or "https://www.sescsp.org.br/unidades/araraquara/"})
        candidatas = fotos_para(guia, pasta, m.get("quem_aparece") or m["titulo"]) or \
            [(f["arquivo"], os.path.join(pasta, f["arquivo"])) for f in guia["fotos"]][:8]
        aprovadas, credito = ([], "")
        if candidatas:
            try:
                aprovadas, credito = TAU.conferir_fotos(candidatas, f"Matéria: {m['titulo']}\nA capa deve mostrar: "
                                                        f"{m.get('quem_aparece') or m['titulo']}\n\n{m['corpo_html'][:3000]}")
            except Exception as e:
                print(f"  Conferência das fotos falhou ({type(e).__name__}).")
        pasta_rel = f"araraquara/materias/sesc-{datetime.now(SP):%Y-%m-%d}-{TA.slug(m['titulo'], 50)}"
        fotos_url = TA.guardar_fotos(pasta_rel, aprovadas) if aprovadas else []
        trailer = TA.buscar_trailer(m.get("trailer"))
        if not fotos_url and not trailer:
            print(f"  Sem foto que passe na conferência para '{m['titulo']}': não sai (regra foto × nome).")
            continue
        pronta = TA.montar(m, fotos_url, credito or "Divulgação/Sesc Araraquara", trailer, f"guia do Sesc ({tipo})", "")
        TA.gravar(os.path.join(PASTA, pasta_rel, "materia.json"), pronta)
        saida.append((pronta, m.get("quem_aparece") or m["titulo"]))
    return saida


def main():
    agora = datetime.now(SP)
    guia, pasta = guia_atual()
    if not guia:
        print("Agenda do Sesc: nenhum guia guardado ainda.")
        return
    feitos = TA.ler(ARQ_FEITOS, {"semana": "", "fds": "", "shows": "", "eventos": []})
    semana = agora.strftime("%G-W%V")
    hoje = agora.date()
    tarefas = []
    # 19/12/2026: a agenda da semana e a do fim de semana passaram para agenda_cultural.py (toda a cultura, não só o Sesc).
    # 28/12/2026 (Washington): um dia antes de cada show, de segunda a quinta; sexta já é o Sextou
    if agora.hour >= 20 and agora.weekday() <= 3 and feitos.get("shows") != hoje.isoformat():   # 28/12: campanhas à noite, 20h às 0h
        tarefas.append(("shows", hoje + timedelta(days=1), hoje + timedelta(days=1)))
    if not tarefas:
        return
    fila = TA.ler(ARQ_FILA, [])
    for tipo, ini, fim in tarefas[:1]:          # uma por rodada, para não pesar
        try:
            novas = gerar(tipo, ini, fim, guia, pasta, feitos.get("eventos", []))
        except robo.ErroAPI as e:
            print(f"Agenda do Sesc: Claude indisponível ({e}); tenta na próxima rodada.")
            return
        for pronta, quem in novas:
            fila.append(pronta)
            feitos.setdefault("eventos", []).append(quem)
            print(f"Agenda do Sesc ({tipo}): na fila: {pronta['titulo']}")
        feitos[tipo] = semana if tipo in ("semana", "fds") else hoje.isoformat()
    feitos["eventos"] = feitos.get("eventos", [])[-120:]
    TA.gravar(ARQ_FILA, fila[-100:])
    TA.gravar(ARQ_FEITOS, feitos)


if __name__ == "__main__":
    main()
