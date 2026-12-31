"""Melhores horários para postar no Instagram (30/12/2026, pedido do Washington): lê a métrica online_followers
(seguidores online por hora, da própria Meta) das duas contas. Só lê, não publica."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import comentarios as c
import comentarios_an as an


def ler(nome, token, ig_id):
    import requests
    r = requests.get(f"{c.API}{ig_id}/insights", params={"metric": "online_followers", "period": "lifetime", "access_token": token}, timeout=60)
    print(f"@@@ {nome} status {r.status_code}")
    if r.status_code != 200:
        print("@@@ erro", r.text[:300]); return
    valores = r.json()["data"][0]["values"]
    dados = valores[-1]["value"] if valores else {}
    # a Meta devolve a hora em UTC; Brasília é UTC-3
    por_hora_sp = {}
    for h, n in dados.items():
        por_hora_sp[(int(h) - 3) % 24] = n
    total = sum(por_hora_sp.values()) or 1
    print(f"@@@ {nome} por hora (Brasília):")
    for h in range(24):
        n = por_hora_sp.get(h, 0)
        print(f"@@@   {h:02d}h {n:6d} {round(100*n/total,1)}%")
    top = sorted(por_hora_sp.items(), key=lambda x: -x[1])[:5]
    print(f"@@@ {nome} top 5 horas: {[f'{h:02d}h' for h, _ in top]}")


ler("Áfricas", c.TOKEN, c.IG)
try:
    tok_an, _pag, ig_an = an.chave_da_conta()
    ler("Araraquara News", tok_an, ig_an)
except SystemExit as e:
    print("@@@ AN sem chave:", e)
