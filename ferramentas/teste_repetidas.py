"""Passa as matérias já publicadas pela trava de repetição e mostra o que ela seguraria. Não altera nada."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ]
import mesmo_fato as f
for nome, arq in (("AN", "araraquara/estado/publicadas.json"), ("AFRICAS", "estado/publicadas.json")):
    l = sorted((m for m in json.load(open(os.path.join(RAIZ, arq))) if m.get("publicado_em") and m.get("titulo")), key=lambda m: m["publicado_em"])
    alvo = [m for m in l if m["publicado_em"] >= "2026-12-17T12" and not (m.get("serie_fixa") or "Previsão:" in m["titulo"] or m.get("fonte_nome") == "site")]
    def ver(m):
        ini = (datetime.fromisoformat(m["publicado_em"]) - timedelta(days=5)).isoformat()
        ant = [x for x in l if ini <= x["publicado_em"] < m["publicado_em"]]
        return m, len(f.suspeitas(m, ant)), f.repetida(m, ant)
    with ThreadPoolExecutor(6) as p:
        res = list(p.map(ver, alvo))
    print(f"@@@ {nome}: {len(alvo)} matérias, {sum(n for _, n, _ in res)} suspeitas, {sum(r[0] is None for *_, r in res)} sem conferir")
    for m, n, (r, a) in res:
        if r:
            print(f"@@@ {m['publicado_em'][5:16]} {m['titulo']}  <==  {a['publicado_em'][5:16]} {a['titulo']}")
