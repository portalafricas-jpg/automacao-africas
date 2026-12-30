"""Revisão das notícias recusadas (Washington, 30/12/2026, caso Diógenes): das 6h às 23h59, a cada duas horas.

Roda junto com cada robô (africas ou araraquara), sem agendador novo. Junta o que foi recusado desde a última revisão,
faz UMA consulta ao Claude e: o que caiu por engano volta para a fila; o que é importante e o robô não consegue resolver
sozinho (sem foto, página que não abre, dúvida) aparece no painel, na aba Hoje, sem e-mail e sem tocar o celular.
Cada notícia é revista uma vez só. Uso: python ferramentas/revisao_recusadas.py araraquara|africas [--agora] [--teste]
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import robo

HORA_INICIO, INTERVALO, MAX_TITULOS, MAX_VOLTAM, MAX_PAINEL = 6, 2, 100, 6, 6
AN = "africas" not in sys.argv[1:2]
TESTE = "--teste" in sys.argv
if AN:
    import robo_an as R
    ESTADO, LINHA, NOME = R.PASTA_ESTADO, R.ARQ_LINHA, "Araraquara News"
    CATEGORIAS, FILA, PUBLICADAS = R.CATEGORIAS, R.ARQ_FILA, R.ARQ_PUBLICADAS
else:
    ESTADO, LINHA, NOME = os.path.join(RAIZ, "estado"), os.path.join(RAIZ, "linha-editorial.md"), "Áfricas"
    CATEGORIAS, FILA, PUBLICADAS = robo.CATEGORIAS, robo.ARQ_FILA, robo.ARQ_PUBLICADAS
CONTROLE = os.path.join(ESTADO, "revisao-recusadas.json")
PAINEL = os.path.join(RAIZ, "estado", "painel", "fila", f"revisao-{'araraquara' if AN else 'africas'}.json")
SP = timezone(timedelta(hours=-3))
SEM_SAIDA = {"sem foto", "sem foto adequada", "não abriu", "não abriu o texto"}
REVISTAS = SEM_SAIDA | {"nota baixa", "recusada", "recusada pelo redator", "repetida", "venceu na fila"}

FERRAMENTA = {"name": "revisar", "description": "Registra a revisão das notícias recusadas.", "input_schema": {
    "type": "object", "properties": {"itens": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "decisao": {"type": "string", "enum": ["voltar", "mostrar"]},
        "nota": {"type": "integer", "minimum": 0, "maximum": 10}, "categoria": {"type": "string", "enum": list(CATEGORIAS)},
        "prioridade": {"type": "string", "enum": ["breaking", "alta", "media"]}, "motivo": {"type": "string"}},
        "required": ["id", "decisao", "nota", "categoria", "prioridade", "motivo"]}}}, "required": ["itens"]}}
INSTRUCAO = f"""

## Sua função agora: REVISOR do {NOME}
O editor-chefe recusou as notícias abaixo. Procure SÓ as que caíram por ENGANO, comparando com a linha editorial acima.
Na maioria das vezes ele acertou: devolva apenas os erros claros, e lista vazia se não houver nenhum.
- "voltar": a notícia cumpre a linha editorial, o fato está confirmado e ainda não saiu no portal. Volta para a fila.
- Data antiga só vale para balanço, relatório, pesquisa ou recorde; agenda e programa que já passaram, não.
- Samba, pagode, capoeira, rap, funk, bloco afro e religião de matriz africana são cultura preta por natureza: recusa por "falta de recorte racial" nesses casos é ENGANO, devolva.
- A nota segue a régua acima. Nota menor que a mínima do portal: não devolva.
- "mostrar": é importante para o leitor, mas há dúvida real ou o problema é falta de foto ou página que não abre. Vai para o painel do Washington.
Tragédia com atleta, artista ou pessoa pública (ou família) é o erro mais grave: nunca deixe passar.
Não devolva: repetida de verdade (o mesmo fato está em MATÉRIAS DO PORTAL ou já foi devolvida nesta lista: escolha uma só), rumor, opinião, publicidade,
promoção, notícia sem ligação com o portal, veículo excluído, cidade de mesmo nome em outro estado. Não afirme raça por suposição.
Escreva o motivo em português simples, em até 15 palavras. Use a ferramenta revisar."""


def _fortes(t):
    return {w for w in robo.normalizar(robo.sem_acento(t or "")).split() if len(w) >= 5}


def mesmo_fato(titulo, outros):
    """Título com as mesmas palavras fortes de outro: é o mesmo caso, não aparece duas vezes."""
    a = _fortes(titulo)
    return any(len(a & b) >= 3 or (len(a & b) >= 2 and len(a & b) >= 0.4 * min(len(a), len(b))) for b in map(_fortes, outros) if b)


def candidatas(desde, vistos):
    if AN:
        itens = [dict(x, dia=x.get("dia_rodada", "")) for x in robo.ler_json(os.path.join(ESTADO, "decisoes.json"), [])]
    else:
        itens = []
        for d in (desde, datetime.now(SP)):
            dia = d.strftime("%Y-%m-%d")
            if not any(i["dia"] == dia for i in itens):
                itens += [dict(x, dia=dia) for x in robo.ler_json(os.path.join(ESTADO, "relatorios", dia + ".json"), [])]
    # notícia velha não volta: endereço com data antiga ou link que já aparecia nos relatórios há mais de um dia (30/12/2026, caso Novembro Negro)
    velhos = set()
    if not AN:
        for n in range(2, 12):
            dia = (datetime.now(SP) - timedelta(days=n)).strftime("%Y-%m-%d")
            velhos |= {y.get("link") for y in robo.ler_json(os.path.join(ESTADO, "relatorios", dia + ".json"), [])}
    prontos = {m.get("link") for a in (FILA, PUBLICADAS) for m in robo.ler_json(a, [])}
    saida = {}
    for x in itens:
        destino, titulo, link = x.get("destino"), x.get("titulo") or "", x.get("link")
        if not link or ((link in velhos or robo.link_antigo(link)) and not robo.BALANCO.search(titulo)) or link in vistos or link in prontos or len(titulo) < 15 or f"{x['dia']} {x.get('hora', '')}" < desde.strftime("%Y-%m-%d %H:%M"):
            continue
        if AN and R.VEICULO_EXCLUIDO.search(json.dumps(x, ensure_ascii=False)):
            continue
        if destino == "repetida" and "título quase igual" in (x.get("detalhe") or ""):
            continue
        filtrada = AN and destino == "filtro da fonte" and x.get("fonte", "").lower().find("moviecom") < 0 and R.TRAGEDIA.search(titulo)
        if destino in REVISTAS or filtrada:
            saida[link] = x
    ordem = lambda x: (x["destino"] not in SEM_SAIDA, x["destino"] in ("nota baixa", "repetida"), -int(x.get("nota") or (re.match(r"\d+", x.get("detalhe") or "") or [0])[0]))
    return sorted(saida.values(), key=ordem)[:MAX_TITULOS]


def main():
    agora = datetime.now(SP)
    ctl = robo.ler_json(CONTROLE, {})
    vez = agora.strftime("%Y-%m-%d ") + f"{agora.hour - agora.hour % INTERVALO:02d}"
    if "--agora" not in sys.argv and (agora.hour < HORA_INICIO or ctl.get("vez") == vez):
        return
    try:
        desde = datetime.fromisoformat(ctl["ultima"])
    except (KeyError, ValueError):
        desde = agora - timedelta(hours=8)
    desde = max(desde, agora - timedelta(hours=12))
    if "--ontem" in sys.argv:
        desde = (agora - timedelta(days=1)).replace(hour=0, minute=0)
    vistos = set(ctl.get("vistos", []))
    lista = candidatas(desde, vistos)
    voltam, mostrar = [], []
    if lista:
        pub = robo.ler_json(PUBLICADAS, [])
        corte = (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
        portal = "\n".join("- " + (m.get("titulo") or "") for m in pub if (m.get("publicado_em") or "") >= corte)[-9000:]
        fila = robo.ler_json(FILA, [])
        espera = "\n".join("- " + (m.get("titulo_original") or "") for m in fila)[-3000:]
        texto = "\n".join(f"{n}. [{x['destino']}] {x['titulo'][:140]} | {x.get('fonte', '')[:30]} | motivo: {(x.get('detalhe') or '')[:110]}" for n, x in enumerate(lista, 1))
        try:
            r = robo.enviar_claude(INSTRUCAO, f"AGORA: {agora:%d/%m/%Y %H:%M}\n\nRECUSADAS:\n{texto}\n\nMATÉRIAS DO PORTAL (3 dias):\n{portal}\n\nJÁ NA FILA:\n{espera}",
                                   FERRAMENTA, fixo=open(LINHA, encoding="utf-8").read())
        except Exception as e:
            robo.log(f"Revisão das recusadas: não deu para falar com o Claude ({e}). Tenta na próxima rodada.")
            return
        utc = datetime.now(timezone.utc)
        ja = [m.get("titulo") for m in pub if (m.get("publicado_em") or "") >= corte] + [m.get("titulo_original") for m in fila] + [m["titulo"] for m in ctl.get("painel", [])]
        for a in sorted((a for a in r.get("itens", []) if isinstance(a, dict)), key=lambda a: -(a.get("nota") or 0)):
            i = a.get("id")
            if not isinstance(i, int) or not 1 <= i <= len(lista):
                continue
            x = lista[i - 1]
            if (a.get("nota") or 0) < (6 if AN else 7) or mesmo_fato(x["titulo"], ja):
                continue
            ja.append(x["titulo"])
            if a.get("decisao") == "voltar" and x["destino"] not in SEM_SAIDA and len(voltam) < MAX_VOLTAM:
                voltam.append((x, a))
                fila.append({"link": x["link"], "titulo_original": x["titulo"], "descricao": "", "imagem_rss": "", "imagem_banco": False, "imagem_trocar": False,
                             "fonte_nome": x.get("fonte", ""), "fonte_africa": False, "categoria": a["categoria"] if a.get("categoria") in CATEGORIAS else CATEGORIAS[0],
                             "prioridade": a.get("prioridade") if a.get("prioridade") in ("breaking", "alta", "media") else "media", "nota": max(8 if not AN else 6, a.get("nota") or 0),
                             "motivo_nota": "revisão: " + a.get("motivo", ""), "ministerio": False, "excecao_nota7": False, "gente": False, "artista": "", "pilar": "", "ig": None,
                             "data_original": utc.isoformat(), "criado_em": utc.isoformat(), "valido_ate": (utc + timedelta(hours=8)).isoformat(), "semente": False, "recuperada": True})
            elif len(mostrar) < MAX_PAINEL:
                mostrar.append({"hora": agora.strftime("%d/%m %Hh%M"), "titulo": x["titulo"], "fonte": x.get("fonte", ""), "motivo": a.get("motivo", ""), "link": x["link"], "em": agora.isoformat()})
        if voltam and not TESTE:
            robo.salvar_json(FILA, fila)
    for x, a in voltam:
        robo.log(f"  Revisão {NOME}: volta para a fila [{a.get('categoria')} / nota {a.get('nota')}] {x['titulo'][:90]} ({a.get('motivo', '')})")
    for m in mostrar:
        robo.log(f"  Revisão {NOME}: vai para o painel: {m['titulo'][:90]} ({m['motivo']})")
    robo.log(f"Revisão {NOME}: {len(lista)} recusadas revistas, {len(voltam)} de volta à fila, {len(mostrar)} no painel. "
             f"Uso do Claude: {robo.USO['input_tokens']} entrada, {robo.USO['cache_read_input_tokens']} cache lido, {robo.USO['cache_creation_input_tokens']} cache gravado, {robo.USO['output_tokens']} saída.")
    if TESTE:
        return
    abertas = ([m for m in ctl.get("painel", []) if m.get("em", "") >= (agora - timedelta(hours=24)).isoformat()] + mostrar)[-MAX_PAINEL:]
    ctl.update(vez=vez, ultima=agora.isoformat(), vistos=(ctl.get("vistos", []) + [x["link"] for x in lista])[-3000:], painel=abertas,
               historico=(ctl.get("historico", []) + [{"em": agora.isoformat(timespec="minutes"), "revistas": len(lista), "voltaram": [x["titulo"] for x, _ in voltam], "painel": len(mostrar), "uso": dict(robo.USO)}])[-120:])
    robo.salvar_json(CONTROLE, ctl)
    os.makedirs(os.path.dirname(PAINEL), exist_ok=True)
    robo.salvar_json(PAINEL, {"id": os.path.basename(PAINEL)[:-5], "tipo": f"Notícias que ficaram de fora · {NOME}", "fase": "info", "aba": "hoje", "quando": agora.isoformat(timespec="minutes"),
                              "decidido": not abertas, "titulo": f"{len(abertas)} notícia(s) que o robô não resolveu sozinho",
                              "texto": "\n".join(f"{m['hora']} · {m['titulo']} ({m['fonte']}): {m['motivo']}" for m in abertas)})


if __name__ == "__main__":
    main()
