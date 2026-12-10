"""Prévia da linha equilibrada do Instagram (aprovada por Washington em 10/12/2026). Não publica nada.

Pega o que entrou no site nas últimas 24 horas (matérias do robô em estado/publicadas.json e matérias de
assessoria, equipe ou coluna do RSS do site), pede ao Claude (Haiku, 1 chamada) o pilar de cada matéria do robô,
com a mesma régua do editor-chefe, e simula o feed de um dia com as cotas do redes.py.
Relatório em estado/relatorios/previa-pilares.md.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import redes  # noqa: E402  (só usa funções de leitura e as cotas)

ARQ_MD = os.path.join(RAIZ, "estado", "relatorios", "previa-pilares.md")
PILARES = ["base", "fe_ancestralidade", "gente_historia", "justica", "pop_leve", "agenda", "noticia_dura"]
NOMES = {"base": "Nossa base", "fe_ancestralidade": "Fé e ancestralidade", "gente_historia": "Gente com história",
         "justica": "Justiça e direitos", "pop_leve": "Pop e leve", "agenda": "Agenda (fica fora)",
         "noticia_dura": "Notícia dura (fica fora)", "parceiro": "Assessoria/equipe (base)", "breaking": "Urgente"}

REGUA = """Classifique cada matéria em UM pilar do Instagram:
base = cultura de base e comunidade: carnaval visto por dentro (fantasia, ensaio, barracão), cultura popular e local
  (maracatu, jongo, capoeira, sarau, cinema na periferia, festa de comunidade), artista independente, quilombo, coletivo;
fe_ancestralidade = religiões de matriz africana, datas dos orixás, terreiros, ancestralidade, história negra resgatada;
gente_historia = pessoa (famosa ou anônima) com história, emoção, reflexão ou superação: o foco é a pessoa e o que ela
  vive ou pensa, não a agenda dela;
justica = denúncia de racismo, direitos, decisão da Justiça ou do Congresso, política pública, sempre com gente concreta;
pop_leve = cultura pop negra (cinema, séries, música global), entretenimento leve, humor;
agenda = anúncio de show, turnê, lançamento de disco, single ou clipe, prêmio, indicação, ranking, programação de evento,
  sem história humana por trás;
noticia_dura = o resto (política geral, economia, violência sem rosto, notícia internacional sem personagem).
Na dúvida entre agenda e gente_historia: se o texto só anuncia data, local ou lançamento, é agenda.
Responda SÓ com JSON: {"pilares": {"<id>": "<pilar>", ...}}"""


def classificar(itens):
    """Uma chamada ao Haiku, com ferramenta obrigatória (resposta sempre estruturada)."""
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    texto = "\n".join(f"{i}: {m['titulo']} — {(m.get('linha_fina') or '')[:200]}" for i, m in enumerate(itens))
    ferramenta = {"name": "pilares", "description": "Registra o pilar de cada matéria.",
                  "input_schema": {"type": "object", "properties": {"itens": {"type": "array", "items": {
                      "type": "object", "properties": {"id": {"type": "integer"},
                                                       "pilar": {"type": "string", "enum": PILARES}},
                      "required": ["id", "pilar"]}}}, "required": ["itens"]}}
    corpo = {"model": "claude-haiku-5-5", "max_tokens": 4000, "system": REGUA.split("Responda SÓ")[0],
             "tools": [ferramenta], "tool_choice": {"type": "tool", "name": "pilares"},
             "messages": [{"role": "user", "content": texto}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=json.dumps(corpo).encode(),
                                 headers={"x-api-key": chave, "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    for b in r.get("content", []):
        if b.get("type") == "tool_use":
            return {int(x["id"]): x["pilar"] for x in b["input"].get("itens", [])}
    print("Resposta sem pilares:", json.dumps(r)[:500])
    return {}


def main():
    agora = datetime.now(timezone.utc)
    limite = agora - timedelta(hours=24)
    robo = [m for m in redes.ler_json(os.path.join(RAIZ, "estado", "publicadas.json"), [])
            if m.get("publicado_em") and datetime.fromisoformat(m["publicado_em"]) >= limite]
    pilares = classificar(robo) if robo else {}
    registro = {redes.normalizar(m.get("titulo", "")) for m in robo}
    parceiros = []
    try:
        for it in redes.ler_rss_site():
            if it["quando"] and it["quando"] >= limite and redes.normalizar(it["titulo"]) not in registro:
                parceiros.append(it)
    except Exception as e:
        print("RSS do site não abriu:", e)

    linhas = []
    for i, m in enumerate(robo):
        p = "breaking" if m.get("prioridade") == "breaking" else pilares.get(i, "noticia_dura")
        if p not in PILARES and p != "breaking":
            p = "noticia_dura"
        linhas.append({"titulo": m["titulo"], "pilar": p, "nota": m.get("nota") or 0})
    linhas += [{"titulo": it["titulo"], "pilar": "parceiro", "nota": 99} for it in parceiros]

    cotas = dict(redes.COTAS_PILAR)
    feitos = {}
    feed, fora = [], []
    ordem = {"breaking": 0, "parceiro": 1}
    for l in sorted(linhas, key=lambda x: (ordem.get(x["pilar"], 2), -x["nota"])):
        p = l["pilar"]
        chave = "base" if p == "parceiro" else p
        if p in ("breaking", "parceiro") or (chave in cotas and feitos.get(chave, 0) < cotas[chave]):
            if len(feed) < redes.FEED_MAXIMO_DIA:
                feed.append(l)
                if chave in cotas:
                    feitos[chave] = feitos.get(chave, 0) + 1
                continue
        fora.append(l)

    md = [f"# Prévia da linha equilibrada — últimas 24 horas (até {datetime.now(redes.FUSO_SP).strftime('%d/%m %H:%M')})", "",
          "Não publica nada. Simula o feed de um dia com as cotas aprovadas.", "",
          f"Entraram no site: {len(robo)} do robô e {len(parceiros)} de assessoria/equipe/coluna.", "",
          f"## Iriam para o feed ({len(feed)} de {redes.FEED_MAXIMO_DIA})", ""]
    md += [f"- [{NOMES.get(l['pilar'], l['pilar'])}] {l['titulo']}" for l in feed]
    md += ["", "Cotas usadas: " + ", ".join(f"{NOMES[k]} {feitos.get(k, 0)}/{v}" for k, v in cotas.items()), "",
           f"## Ficariam só no site e nos stories ({len(fora)})", ""]
    md += [f"- [{NOMES.get(l['pilar'], l['pilar'])}] {l['titulo']}" for l in fora]
    os.makedirs(os.path.dirname(ARQ_MD), exist_ok=True)
    with open(ARQ_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
