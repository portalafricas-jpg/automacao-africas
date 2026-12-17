"""Fase 1 dos trailers de streaming (aprovada por Washington em 17/12/2026): conferir os canais oficiais.

Só leitura, custo quase zero (1 unidade da cota do YouTube por @ consultado). Não usa a API do Claude,
não publica nada e não envia e-mail. Para cada marca de araraquara/streaming-canais.json, consulta os @
candidatos e grava o canal achado (id, nome, inscritos, país, vídeos). Resultado em
estado/relatorios/streaming_canais.md e no próprio JSON (campo "achados"), para a conferência humana.
"""
import json
import os
import sys

import requests

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import youtube  # noqa: E402

ARQ = os.path.join(RAIZ, "araraquara", "streaming-canais.json")
REL = os.path.join(RAIZ, "estado", "relatorios", "streaming_canais.md")


def main():
    cfg = json.load(open(ARQ, encoding="utf-8"))
    h = {"Authorization": f"Bearer {youtube.token()}"}
    linhas = ["# Conferência dos canais oficiais de streaming e distribuidoras", ""]
    for c in cfg["canais"]:
        c["achados"] = []
        linhas.append(f"## {c['marca']}")
        for arroba in c["candidatos"]:
            r = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=h, timeout=30,
                             params={"part": "snippet,statistics", "forHandle": arroba})
            itens = r.json().get("items") or []
            if not itens:
                linhas.append(f"- {arroba}: não existe")
                continue
            i = itens[0]
            s, e = i["snippet"], i.get("statistics", {})
            achado = {"arroba": s.get("customUrl") or arroba, "id": i["id"], "nome": s.get("title"),
                      "pais": s.get("country") or "?", "inscritos": int(e.get("subscriberCount") or 0),
                      "videos": int(e.get("videoCount") or 0)}
            if achado["id"] not in [a["id"] for a in c["achados"]]:
                c["achados"].append(achado)
            linhas.append(f"- {arroba}: {achado['nome']} | país {achado['pais']} | {achado['inscritos']:,} inscritos | "
                          f"{achado['videos']} vídeos | id {achado['id']}".replace(",", "."))
        linhas.append("")
    json.dump(cfg, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.makedirs(os.path.dirname(REL), exist_ok=True)
    open(REL, "w", encoding="utf-8").write("\n".join(linhas))
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
