"""Seicho-No-Ie: teste SÓ DE LEITURA (não publica, não apaga, não altera nada na Meta).

Confere: (1) se a chave da Meta alcança o Instagram @seichonoieararaquara; (2) se o perfil oficial
@seichonoieoficial é conta profissional e se a consulta business_discovery consegue ler os posts dele;
(3) o ritmo de postagens do oficial (dias e horários), para saber o melhor horário de replicar.
Grava seicho/estado/teste.json. Sem chave ou token nenhum no arquivo.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

API = "https://graph.facebook.com/v26.0/"
PASTA = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(PASTA, "config.json"), encoding="utf-8"))
SAIDA = os.path.join(PASTA, "estado", "teste.json")
SP = timezone(timedelta(hours=-3))


def pede(caminho, params, token):
    params = dict(params, access_token=token)
    url = API + caminho + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return True, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return False, json.loads(e.read().decode()).get("error", {}).get("message", str(e))[:300]
        except Exception:
            return False, str(e)[:300]


def main():
    token = (os.environ.get("META_USER_TOKEN") or "").strip()
    if not token:
        print("Sem META_USER_TOKEN no robô.")
        sys.exit(1)
    rel = {"quando": datetime.now(SP).strftime("%d/%m/%Y %H:%M"), "origem": CFG["origem"], "destino": CFG["destino"]}

    # 1) Conta de destino: procura o Instagram da unidade entre as páginas que o token alcança
    ok, d = pede("me/accounts", {"fields": "name,instagram_business_account{id,username}", "limit": 100}, token)
    if not ok:
        rel["erro_paginas"] = d
    else:
        achados = []
        for p in d.get("data", []):
            ig = p.get("instagram_business_account") or {}
            achados.append({"pagina": p.get("name"), "instagram": ig.get("username")})
            if (ig.get("username") or "").lower() == CFG["destino"].lower():
                rel["destino_id"] = ig.get("id")
        rel["paginas_alcancadas"] = len(achados)
        rel["destino_encontrado"] = "destino_id" in rel
    destino_id = rel.get("destino_id")
    if not destino_id:
        rel["conclusao"] = "Não achei o Instagram de destino entre as páginas que o token alcança."
        salvar(rel)
        return

    # 2) Perfil oficial, lido pela consulta business_discovery (exige conta profissional)
    campos = (f"business_discovery.username({CFG['origem']}){{username,name,followers_count,media_count,"
              f"media.limit(50){{id,media_type,timestamp,permalink,caption,children{{media_type}}}}}}")
    ok, d = pede(destino_id, {"fields": campos}, token)
    if not ok:
        rel["conclusao"] = f"Não consegui ler o perfil oficial: {d}"
        salvar(rel)
        return
    bd = d.get("business_discovery", {})
    midias = (bd.get("media") or {}).get("data", [])
    rel["oficial"] = {"usuario": bd.get("username"), "nome": bd.get("name"),
                      "seguidores": bd.get("followers_count"), "total_posts": bd.get("media_count"),
                      "lidos_agora": len(midias)}

    # 3) Ritmo: quantos posts por dia e em que horário (Brasília)
    horas, tipos, dias = [], {}, {}
    for m in midias:
        t = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(SP)
        horas.append(t.strftime("%H:%M"))
        dias[t.strftime("%d/%m")] = dias.get(t.strftime("%d/%m"), 0) + 1
        tipos[m.get("media_type")] = tipos.get(m.get("media_type"), 0) + 1
    rel["oficial"]["tipos"] = tipos
    nomes = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
    semana = {}
    for m in midias:
        t = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(SP)
        semana.setdefault(nomes[t.weekday()], []).append(t.strftime("%H:%M"))
    rel["oficial"]["por_dia_da_semana"] = {k: sorted(v) for k, v in semana.items()}
    rel["oficial"]["posts_por_dia"] = dias
    rel["oficial"]["horarios"] = sorted(horas)
    rel["oficial"]["ultimos"] = [{"data": m["timestamp"], "tipo": m.get("media_type"),
                                  "link": m.get("permalink"), "legenda_tem": bool(m.get("caption"))}
                                 for m in midias[:10]]
    rel["conclusao"] = "Leitura OK." if midias else "Leitura funcionou, mas o oficial não tem posts retornados."
    salvar(rel)


def salvar(rel):
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump(rel, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rel, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
