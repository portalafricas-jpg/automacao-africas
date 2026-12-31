# Narrador Diego Souza (@narradordiegosouza): cada matéria de Esporte do Araraquara News vira Story e Reels,
# com o mesmo texto da legenda do Instagram do Araraquara News. Sem post de feed (pedido do Washington, 31/12/2026).
# Roda dentro do an-redes.yml, depois das redes do Araraquara News. Só olha o RSS geral do site.
import json
import os
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
sys.path.insert(0, PASTA)
sys.path.insert(0, os.path.join(PASTA, "reels"))
sys.path.insert(0, RAIZ)

import requests                      # noqa: E402
import redes_an as R                 # noqa: E402  (RSS, legenda, imagem, envio de Story e Reels)
import gerar_auto                    # noqa: E402  (narração e montagem do Reels)

CONFIG = os.path.join(PASTA, "narrador-esporte-config.json")
ESTADO = os.path.join(PASTA, "estado", "narrador-esporte.json")
CONTA = "narradordiegosouza"
CATEGORIA = "esporte"
VOZ = "masculina"                    # Esporte é narrado com voz masculina (criterio.py, 31/12/2026)
TAG = "ESPORTE"
POR_RODADA = 2                       # no máximo 2 matérias por rodada (a cada 15 min)
SP = timezone(timedelta(hours=-3))


def log(t):
    print(t, flush=True)


def ler(arq, padrao):
    if os.path.exists(arq):
        return json.load(open(arq, encoding="utf-8"))
    return padrao


def gravar(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    json.dump(dados, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def conta_narrador():
    """Instagram @narradordiegosouza e o token da página ligada a ele, pela chave da Meta (META_USER_TOKEN)."""
    u = (os.environ.get("META_USER_TOKEN") or "").strip()
    d = requests.get(R.API + "me/accounts", timeout=60, params={
        "access_token": u, "limit": 100,
        "fields": "id,name,access_token,instagram_business_account{id,username}"}).json().get("data", [])
    for p in d:
        ig = p.get("instagram_business_account") or {}
        if (ig.get("username") or "").lower() == CONTA:
            return ig["id"], p["access_token"]
    return None


def baixar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"})
    open(destino, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return destino


def texto_da_narracao(m):
    base = m["titulo"].rstrip(".")
    return base + ". " + (m["resumo"][:200].rstrip(".") + "." if m["resumo"] else "")


def legenda_da(m):
    """Mesma legenda do Instagram do Araraquara News. Se o Claude falhar, tenta uma vez mais."""
    textos, origem = R.chamadas(m)
    if origem.startswith("Claude falhou"):
        textos, origem = R.chamadas(m)
    if origem.startswith("Claude falhou"):
        return None, origem
    return textos["instagram"], origem


def reels(m, legenda, ig, tok):
    """Reels com narração (voz masculina, tag ESPORTE). Devolve o id da mídia ou levanta erro."""
    pasta = tempfile.mkdtemp()
    foto = baixar(m["foto"], os.path.join(pasta, "foto.jpg"))
    video = gerar_auto.montar(m["titulo"], foto, texto_da_narracao(m), VOZ, TAG, os.path.join(pasta, "saida"))
    return R.ig_filme(ig, tok, video, legenda, None)


def story(story_url, ig, tok):
    if not story_url:
        return "pendente: sem imagem"
    try:
        sid = R.ig_story(ig, tok, story_url)
        log(f"   stories: publicado ({sid})")
        return sid
    except Exception as e:
        log(f"   stories: ERRO {e}")
        return f"erro: {str(e)[:150]}"


def main():
    cfg = ler(CONFIG, {"modo": "publicar"})
    modo = cfg.get("modo", "publicar")
    estado = ler(ESTADO, {})
    feitas = estado.setdefault("feitas", {})
    if modo == "desligado":
        log("Narrador do esporte desligado (araraquara/narrador-esporte-config.json).")
        return
    itens, _ = R.ler_rss()
    por_link = {m["link"]: m for m in itens}
    esportes = [m for m in reversed(itens) if m["link"] and (m["categoria"] or "").lower() == CATEGORIA]
    if not estado.get("inicio"):
        # primeira rodada: o que já está no RSS é antigo e não vai para o narrador
        estado["inicio"] = datetime.now(SP).isoformat()
        for m in esportes:
            feitas[m["link"]] = {"titulo": m["titulo"], "antiga": True}
        gravar(ESTADO, estado)
        log(f"Primeira rodada: {len(esportes)} matérias de esporte marcadas como antigas.")
        return
    acesso = conta_narrador()
    if not acesso:
        log("A conta @narradordiegosouza não apareceu na chave da Meta; tenta na próxima rodada.")
        return
    ig, tok = acesso
    limite = (datetime.now(SP) - timedelta(hours=6)).isoformat()

    # 1) Reels que falhou nas últimas 6 horas: tenta de novo só o Reels (o Story já saiu e não repete)
    for link, ficha in feitas.items():
        r = ficha.get("redes", {})
        if ficha.get("antiga") or not str(r.get("reels", "")).startswith("erro") or ficha.get("visto_em", "") < limite:
            continue
        m = por_link.get(link)
        if not m:
            continue
        legenda, origem = (ficha.get("legenda"), "guardada") if ficha.get("legenda") else legenda_da(m)
        log(f"\n== Tentativa do Reels: {m['titulo']}")
        if not legenda:
            r["reels"] = f"erro: legenda do Claude indisponível ({origem})"
        else:
            try:
                r["reels"] = reels(m, legenda, ig, tok)
                ficha["legenda"] = legenda
                log(f"   reels: publicado ({r['reels']})")
            except Exception as e:
                r["reels"] = f"erro: {str(e)[:150]}"
                log(f"   reels: ERRO {e}")
        gravar(ESTADO, estado)
        break   # uma tentativa por rodada

    # 2) Matérias novas: Story e Reels, mesmo texto da legenda do AN
    novas = [m for m in esportes if m["link"] not in feitas]
    log(f"Esporte no RSS: {len(esportes)}; novas para o narrador: {len(novas)}.")
    for m in novas[:POR_RODADA]:
        log(f"\n== {m['titulo']}\n   {m['link']}")
        feed, story_img, motivo = R.imagens_post(m)
        legenda, origem = legenda_da(m)
        log(f"   imagem: {motivo}; legenda: {origem}")
        if legenda:
            try:
                reels_id = reels(m, legenda, ig, tok)
                log(f"   reels: publicado ({reels_id})")
            except Exception as e:
                reels_id = f"erro: {str(e)[:150]}"
                log(f"   reels: ERRO {e}")
        else:
            reels_id = f"erro: legenda do Claude indisponível ({origem})"
            log("   reels: não sai sem a legenda do AN")
        feitas[m["link"]] = {"titulo": m["titulo"], "link": m["link"], "visto_em": datetime.now(SP).isoformat(),
                             "imagem": motivo, "legenda": legenda,
                             "redes": {"stories": story(story_img or m["foto"], ig, tok), "reels": reels_id}}
        gravar(ESTADO, estado)      # grava a cada matéria: se a rodada cair, não repete o que já saiu
    log("Narrador do esporte: rodada concluída.")


if __name__ == "__main__":
    main()
