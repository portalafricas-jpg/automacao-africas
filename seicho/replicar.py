"""Seicho-No-Ie Araraquara: replica os posts do perfil oficial (@seichonoieoficial) no Instagram e no Facebook da unidade.

Modos:
  --ensaio   monta a prévia do post mais recente elegível (legenda adaptada + imagem) e NÃO publica.
  (padrão)   publica os posts elegíveis ainda não replicados (no máximo 3 por rodada).

Regras (seicho/config.json): material genérico replica; atividade local de outra cidade não replica;
a legenda é adaptada para Araraquara pelo Claude (Haiku) e recebe o bloco de contato da unidade;
vídeo fica de fora nesta fase (YouTube e podcast entram depois, em outra etapa).
Registro: seicho/estado/replicados.json (nunca repete). Prévia: seicho/previas/previa.json.
"""
import json
import os
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timedelta, timezone

import requests

API = "https://graph.facebook.com/v26.0/"
PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
RAW_MIDIA = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/midia"
CFG = json.load(open(os.path.join(PASTA, "config.json"), encoding="utf-8"))
ARQ_REG = os.path.join(PASTA, "estado", "replicados.json")
ARQ_PREVIA = os.path.join(PASTA, "previas", "previa.json")
SP = timezone(timedelta(hours=-3))

CONTATO = ("Venha nos visitar! A Seicho-No-Ie de Araraquara espera por você.\n\n"
           "📍 Seicho-No-Ie Araraquara: Av. Jorge Haddad, 1150 - Jardim da Estações, Araraquara - SP, 14810-300\n"
           "📞 Telefone / WhatsApp: (16) 3339-4424\n"
           "📘 Agenda e avisos locais: facebook.com/seichonoieararaquara")
HASHTAGS = "#SeichoNoIe #Araraquara #Gratidão #Aprendizado"


class ErroMeta(Exception):
    pass


def log(t):
    print(t, flush=True)


def ler(arq, padrao):
    if os.path.exists(arq):
        return json.load(open(arq, encoding="utf-8"))
    return padrao


def gravar(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    json.dump(dados, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def meta(metodo, caminho, token, dados=None):
    dados = dict(dados or {}, access_token=token)
    r = requests.get(API + caminho, params=dados, timeout=60) if metodo == "GET" \
        else requests.post(API + caminho, data=dados, timeout=60)
    j = r.json()
    if "error" in j:
        raise ErroMeta(j["error"].get("message", "erro")[:200])
    return j


def contas(token):
    """Acha a página do Facebook e o Instagram da unidade pelo nome de usuário do Instagram."""
    d = meta("GET", "me/accounts", token, {"fields": "id,name,access_token,instagram_business_account{id,username}", "limit": 100})
    for p in d.get("data", []):
        ig = p.get("instagram_business_account") or {}
        if (ig.get("username") or "").lower() == CFG["destino"].lower():
            return {"facebook": (p["id"], p["access_token"]), "instagram": (ig["id"], p["access_token"])}
    raise ErroMeta("não achei a página e o Instagram da unidade entre as contas que o token alcança")


def ler_oficial(ig_id, token):
    campos = (f"business_discovery.username({CFG['origem']}){{media.limit(12){{id,media_type,timestamp,permalink,"
              f"caption,media_url,children{{media_type,media_url}}}}}}")
    d = meta("GET", ig_id, token, {"fields": campos})
    posts = ((d.get("business_discovery") or {}).get("media") or {}).get("data", [])
    return sorted(posts, key=lambda m: m["timestamp"])   # mais antigo primeiro


def elegivel(m):
    if m.get("media_type") == "VIDEO":
        return False, "vídeo (fica para a próxima etapa)"
    legenda = (m.get("caption") or "").strip()
    if not legenda:
        return False, "sem legenda"
    baixo = unicodedata.normalize("NFKD", legenda.lower())
    for palavra in CFG.get("bloquear_eventos", []):
        if palavra.lower() in baixo:
            return False, f"evento local de outra cidade ('{palavra}')"
    fotos = [c["media_url"] for c in ((m.get("children") or {}).get("data") or []) if c.get("media_type") == "IMAGE"]
    if m.get("media_type") == "IMAGE" and m.get("media_url"):
        fotos = [m["media_url"]]
    if not fotos:
        return False, "sem foto"
    return True, fotos


def adaptar(legenda):
    """Claude (Haiku) reescreve a legenda para a unidade de Araraquara. Sem chave, devolve erro."""
    chave = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not chave:
        raise ErroMeta("sem ANTHROPIC_API_KEY para adaptar a legenda")
    pedido = ("Adapte esta legenda de Instagram da Seicho-No-Ie para a unidade de Araraquara (SP). Regras: "
              "escreva em português, mantenha a mensagem e o tom; troque referências a lugares de outra cidade "
              "por nenhum lugar; NUNCA diga que uma foto, imagem ou paisagem é de Araraquara ou de outra cidade que não seja a da foto original, "
              "e nunca troque o nome de um lugar mostrado na foto (ex.: não troque Avenida Paulista, MASP, Vila Velha ou Convento da Penha por Araraquara); "
              "se a legenda falar de um lugar da foto, deixe o lugar real ou tire a menção; sem inventar endereço; tire as linhas que mandam procurar "
              "a Seicho-No-Ie na capital ou por site, e qualquer link do site sni.org.br; não coloque hashtags; não use siglas; não coloque datas "
              "de hoje. Responda somente com o texto adaptado.\n\nLEGENDA:\n" + legenda)
    r = requests.post("https://api.anthropic.com/v1/messages", timeout=120,
                      headers={"x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                      json={"model": "claude-haiku-5-5", "max_tokens": 4000, "thinking": {"type": "disabled"},
                            "messages": [{"role": "user", "content": pedido}]})
    j = r.json()
    if "content" not in j or not j["content"]:
        raise ErroMeta(f"Claude não adaptou a legenda: {str(j)[:150]}")
    corpo = "".join(b.get("text", "") for b in j["content"] if b.get("type") == "text").strip()
    if not corpo:
        raise ErroMeta(f"Claude devolveu a legenda vazia (motivo: {j.get('stop_reason')})")
    if j.get("stop_reason") == "max_tokens":
        raise ErroMeta("a legenda ficou cortada pelo limite de texto")
    return f"{corpo}\n\n{CONTATO}\n\n{HASHTAGS}"


def baixar(url, nome):
    rel = f"seicho/capas/{nome}.jpg"
    os.makedirs(os.path.join(RAIZ, os.path.dirname(rel)), exist_ok=True)
    with open(os.path.join(RAIZ, rel), "wb") as f:
        f.write(requests.get(url, timeout=120).content)
    return rel


def hospedar(rel, msg):
    subprocess.run(["bash", os.path.join(RAIZ, "guardar_midia.sh"), msg, rel], check=True, timeout=240, cwd=RAIZ)
    url = f"{RAW_MIDIA}/{rel}"
    for _ in range(12):
        try:
            if requests.head(url, timeout=20).status_code == 200:
                return url
        except Exception:
            pass
        time.sleep(5)
    raise ErroMeta("o endereço público da imagem não respondeu")


def esperar(container, token):
    for _ in range(25):
        st = meta("GET", container, token, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise ErroMeta(f"o Instagram recusou a imagem ({st})")
        time.sleep(4)
    raise ErroMeta("o Instagram demorou demais")


def publicar_ig(ig, token, url, legenda):
    c = meta("POST", f"{ig}/media", token, {"image_url": url, "caption": legenda[:2200]})["id"]
    esperar(c, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]


def publicar_fb(pagina, token, url, legenda):
    return meta("POST", f"{pagina}/photos", token, {"url": url, "message": legenda[:5000]})["id"]


def preparar(m, fotos, dados_contas):
    """Monta o pacote do post: legenda adaptada e imagem hospedada (a primeira foto)."""
    nome = m["id"]
    rel = baixar(fotos[0], nome)
    url = hospedar(rel, f"Seicho-No-Ie: imagem {nome}")
    legenda = adaptar(m["caption"])
    return {"id_origem": m["id"], "link_origem": m.get("permalink"), "data_origem": m["timestamp"],
            "legenda": legenda, "imagem": url}


def data_sp(m):
    return datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(SP).date()


def main():
    modo_ensaio = "--ensaio" in sys.argv
    token = (os.environ.get("META_USER_TOKEN") or "").strip()
    if not token:
        raise ErroMeta("sem META_USER_TOKEN")
    agora = datetime.now(SP)
    hoje = agora.date()
    ontem = hoje - timedelta(days=1)
    dados_contas = contas(token)
    posts = ler_oficial(dados_contas["instagram"][0], token)
    reg = ler(ARQ_REG, {"replicados": [], "semeado": False})

    if not reg.get("semeado") and not modo_ensaio:
        # Primeira rodada: marca como visto tudo de antes de ontem. Ontem e hoje ficam para postar.
        reg["replicados"] = list(set(reg["replicados"]) | {m["id"] for m in posts if data_sp(m) < ontem})
        reg["semeado"] = True
        gravar(ARQ_REG, reg)
        log(f"Histórico anterior a {ontem:%d/%m} marcado como visto.")

    feitos = set(reg["replicados"])
    candidatos = []
    for m in posts:
        if m["id"] in feitos or data_sp(m) < ontem:
            continue
        ok, info = elegivel(m)
        if ok:
            candidatos.append((m, info))
        else:
            log(f"não replica {m['id']} ({data_sp(m):%d/%m}): {info} | {(m.get('caption') or '')[:220]!r}")
            feitos.add(m["id"])   # não tenta de novo
    reg["replicados"] = sorted(feitos | set(reg["replicados"]))
    gravar(ARQ_REG, reg)

    if modo_ensaio:
        if not candidatos:
            log("Nenhum post elegível para a prévia.")
            return
        m, fotos = candidatos[-1]
        pacote = preparar(m, fotos, dados_contas)
        pacote["modo"] = "ensaio"
        pacote["gerado_em"] = agora.strftime("%d/%m/%Y %H:%M")
        gravar(ARQ_PREVIA, pacote)
        log(json.dumps(pacote, ensure_ascii=False, indent=1))
        return

    if not os.environ.get("FORCAR_ID", "").strip() and (CFG.get("modo") != "publicar" or not CFG.get("ligado")):
        log("Robô desligado ou em ensaio: nada publicado.")
        return
    forcar = os.environ.get("FORCAR_ID", "").strip()
    if forcar:
        candidatos = []
        for m in posts:
            if m["id"] == forcar:
                ok, fotos = elegivel(m)
                if ok:
                    candidatos.append((m, fotos))
        if not candidatos:
            log("O post pedido não é elegível.")
            return
    if not candidatos:
        log("Nada novo para publicar.")
        return

    # Até hoje (fim do dia): de hora em hora, 1 post por rodada. Depois: só nos horários fixos do dia.
    inicio_horarios = datetime.strptime(CFG.get("data_horarios", "2099-01-01"), "%Y-%m-%d").date()
    if forcar:
        vezes = 1
    elif hoje < inicio_horarios:
        vezes = 1
    else:
        # Depois de 23/12: só de segunda a sexta, 1 hora depois de cada post do oficial.
        if agora.weekday() >= 5 and not forcar:
            log("Fim de semana: não replica (regra de segunda a sexta).")
            return
        atraso = CFG.get("atraso_horas", 1)
        candidatos = [(m, f) for m, f in candidatos
                      if agora - datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(SP) >= timedelta(hours=atraso)]
        vezes = 1

    publicados = 0
    for m, fotos in candidatos:
        if publicados >= vezes:
            break
        try:
            pacote = preparar(m, fotos, dados_contas)
            ig_id, ig_tok = dados_contas["instagram"]
            fb_id, fb_tok = dados_contas["facebook"]
            log(f"legenda: {pacote['legenda'][:240]!r}")
            publicar_ig(ig_id, ig_tok, pacote["imagem"], pacote["legenda"])
            log(f"Instagram: publicado {m['id']}")
            try:
                publicar_fb(fb_id, fb_tok, pacote["imagem"], pacote["legenda"])
                log(f"Facebook: publicado {m['id']}")
            except ErroMeta as e:
                log(f"Facebook falhou em {m['id']}: {e}")
        except ErroMeta as e:
            log(f"falhou em {m['id']}: {e}")
            continue
        reg["replicados"] = sorted(set(reg["replicados"]) | {m["id"]})
        gravar(ARQ_REG, reg)
        publicados += 1
    log(f"Rodada: {publicados} publicado(s).")


if __name__ == "__main__":
    try:
        main()
    except ErroMeta as e:
        log(f"Erro: {e}")
        sys.exit(1)
