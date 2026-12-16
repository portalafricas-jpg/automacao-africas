"""Redes sociais do Araraquara News (16/12/2026, pedido do Washington: sair do dlvr.it).

Regra de ouro (igual ao Áfricas): só vai para as redes o que aparece no RSS GERAL do site
(www.araraquaranews.com.br/noticias.xml). Estar no RSS = já publicado. Nunca publica a partir do banco do robô.
Vale também para o que entra direto no site (funerárias, assessorias que digitam no painel).

Imagem (araraquara/REGRAS-REDES.md):
  - normal: arte de post do site no feed e arte de story no story;
  - falecimento OU foto original com texto escrito: NUNCA as artes do site (tarja e título por cima);
    usa a foto ORIGINAL da matéria (feed e story);
  - sem foto utilizável: não publica, fica como pendência.

Redes: Instagram @araraquara_news (feed + story), Facebook AraraquaraNews e Facebook "Portal Cidade, Araraquara"
(chamada própria). Cada rede tem modo em araraquara/redes-an-config.json: "desligado", "ensaio" (monta e mostra,
não publica) ou "publicar". Registro por matéria em araraquara/estado/redes-an.json (nunca duplica).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import html as H
from datetime import datetime, timedelta, timezone

import requests

PASTA = os.path.dirname(os.path.abspath(__file__))
RSS = "https://www.araraquaranews.com.br/noticias.xml"
ARQ_CONFIG = os.path.join(PASTA, "redes-an-config.json")
ARQ_ESTADO = os.path.join(PASTA, "estado", "redes-an.json")
ARQ_ENSAIO = os.path.join(PASTA, "previas", "redes-an-ensaio.json")
API = "https://graph.facebook.com/v26.0/"
MODELO = "claude-haiku-5-5"
SP = timezone(timedelta(hours=-3))
UA = {"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"}
POR_RODADA = 3            # no máximo 3 matérias novas por rodada (a cada 15 min), para não despejar tudo de uma vez
INTERVALO_MIN = 12        # minutos mínimos entre dois posts no feed do Instagram (breaking pula)
CHAMADA_APP = "Escreva APP e receba o link desta matéria."
FALECIMENTO = re.compile(r"falec|vel[oó]rio|sepultament|nota de pesar|enterro|luto oficial|óbito|obito", re.I)
BREAKING = re.compile(r"urgente|agora:|ao vivo|interditad|incêndio|incendio|acidente grave|morre|morte", re.I)


def log(t):
    print(t, flush=True)


def ler(arq, padrao):
    try:
        return json.load(open(arq, encoding="utf-8"))
    except Exception:
        return padrao


def gravar(arq, dados):
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    json.dump(dados, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in t if not unicodedata.combining(c))).strip()


# ---------------------------------------------------------------- RSS do site
def campo(it, *nomes):
    for n in nomes:
        m = re.search(rf"<{n}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{n}>", it, re.S)
        if m and m.group(1).strip():
            return H.unescape(m.group(1).strip())
    return ""


def atributo(it, tag, attr="url"):
    m = re.search(rf"<{tag}[^>]*\b{attr}=\"([^\"]+)\"", it)
    return H.unescape(m.group(1)) if m else ""


def ler_rss():
    x = requests.get(RSS, timeout=40, headers=UA).text
    itens = []
    for it in re.findall(r"<item>(.*?)</item>", x, re.S):
        conteudo = campo(it, "content:encoded")
        imgs = re.findall(r"<img[^>]+src=\"([^\"]+)\"", conteudo)
        itens.append({
            "titulo": campo(it, "title"), "link": campo(it, "link"), "resumo": re.sub(r"<[^>]+>", " ", campo(it, "description")).strip(),
            "texto": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", conteudo)).strip(),
            "categoria": campo(it, "category"), "data": campo(it, "pubDate"),
            "foto": atributo(it, "media:content") or atributo(it, "enclosure") or (imgs[0] if imgs else ""),
            "arte_post": campo(it, "social:image"), "arte_story": campo(it, "social:storyImage"),
        })
    return itens, x


# ---------------------------------------------------------------- imagem
def tem_texto(url):
    """Lê o texto escrito na foto (tesseract, grátis, no GitHub). Considera 'com texto' a partir de 5 palavras."""
    if not url:
        return False, 0
    try:
        arq = os.path.join(tempfile.gettempdir(), "an-foto")
        open(arq, "wb").write(requests.get(url, timeout=40, headers=UA).content)
        out = subprocess.run(["tesseract", arq, "-", "-l", "por", "--psm", "11"], capture_output=True, text=True, timeout=60).stdout
        palavras = [p for p in re.findall(r"[A-Za-zÀ-ú]{3,}", out)]
        return len(palavras) >= 5, len(palavras)
    except Exception as e:
        log(f"  (não deu para ler o texto da foto: {type(e).__name__})")
        return False, 0


def proporcao_ok(url):
    """O feed do Instagram só aceita de 4:5 (em pé) a 1,91:1 (deitada)."""
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(requests.get(url, timeout=40, headers=UA).content))
        r = im.width / im.height
        return 0.8 <= r <= 1.91
    except Exception:
        return False


def escolher_imagem(m):
    falec = bool(FALECIMENTO.search(m["titulo"] + " " + m["categoria"] + " " + m["texto"][:400]))
    com_texto, n = tem_texto(m["foto"])
    if falec or com_texto:
        motivo = "falecimento" if falec else f"foto com texto escrito ({n} palavras)"
        if not m["foto"]:
            return None, None, motivo + ": sem foto original"
        feed = m["foto"] if proporcao_ok(m["foto"]) else None
        return feed, m["foto"], motivo + ": usa a foto original" + ("" if feed else " (fora da proporção do feed: só story)")
    feed = m["arte_post"] or (m["foto"] if m["foto"] and proporcao_ok(m["foto"]) else None)
    story = m["arte_story"] or m["foto"] or None
    return feed, story, "arte do site" if m["arte_post"] else "foto original (sem arte do site)"


# ---------------------------------------------------------------- textos (Claude)
INSTRUCAO = (
    "Você é o editor de redes sociais do Araraquara News, jornal regional de Araraquara e região (SP). "
    "Escreva as chamadas desta matéria. Linha: chamar a atenção sem mentir, provocar curiosidade sem enganar, "
    "ter impacto sem perder a educação. Pode: pergunta provocativa, expressão popular, destacar o surpreendente e "
    "o que muda para o morador. Não pode: inventar fato, número, nome, horário ou lugar; exagerar; acusar sem "
    "condenação (use suspeito/investigado); citar cor da pele; usar tragédia, vítima ou luto como isca. "
    "Falecimento: tom sóbrio e respeitoso, NUNCA mencionar a causa da morte, nem horário/endereço de velório. "
    "Português do Brasil, sem hashtag no meio do texto, no máximo 2 emojis. Não ponha link.\n"
    "instagram: 1ª linha = chamada forte (até 90 caracteres); depois 1 a 3 frases curtas com o essencial; "
    "termine exatamente com: '" + CHAMADA_APP + "'.\n"
    "facebook: chamada de 1 a 2 frases para o público adulto da cidade (até 220 caracteres).\n"
    "portal_cidade: chamada DIFERENTE da do facebook, mais curiosa, que dê vontade de clicar (até 200 caracteres).")
FERRAMENTA = {"name": "chamadas", "description": "Chamadas por rede.", "input_schema": {"type": "object", "properties": {
    "instagram": {"type": "string"}, "facebook": {"type": "string"}, "portal_cidade": {"type": "string"}},
    "required": ["instagram", "facebook", "portal_cidade"]}}


def numeros_inventados(saida, fonte):
    f = set(re.findall(r"\d+", fonte))
    return [n for n in re.findall(r"\d+", saida) if n not in f]


def chamadas(m):
    padrao = {"instagram": f"{m['titulo']}\n\n{m['resumo'][:300]}\n\n{CHAMADA_APP}",
              "facebook": m["titulo"], "portal_cidade": m["titulo"]}
    chave = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if not chave:
        return padrao, "sem chave do Claude: título da matéria"
    fonte = f"{m['titulo']}\n{m['resumo']}\n{m['texto'][:3000]}"
    corpo = {"model": MODELO, "max_tokens": 700, "system": INSTRUCAO,
             "messages": [{"role": "user", "content": f"Categoria: {m['categoria']}\n\nMatéria:\n{fonte}"}],
             "tools": [FERRAMENTA], "tool_choice": {"type": "tool", "name": "chamadas"}}
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", json=corpo, timeout=60,
                          headers={"x-api-key": chave, "anthropic-version": "2023-06-01"}).json()
        out = next(b["input"] for b in r.get("content", []) if b.get("type") == "tool_use")
    except Exception as e:
        return padrao, f"Claude falhou ({type(e).__name__}): título da matéria"
    # trava: número que não está na matéria = chamada recusada (usa o título)
    for k in list(out):
        if numeros_inventados(out[k], fonte):
            log(f"  chamada de {k} recusada (número que não está na matéria): {out[k][:80]}")
            out[k] = padrao[k]
    if CHAMADA_APP not in out["instagram"]:
        out["instagram"] = out["instagram"].rstrip() + "\n\n" + CHAMADA_APP
    return out, "Claude"


# ---------------------------------------------------------------- Meta
class ErroMeta(Exception):
    pass


def meta(metodo, caminho, token, dados=None):
    dados = dict(dados or {}, access_token=token)
    r = (requests.get if metodo == "GET" else requests.post)(API + caminho, **({"params": dados} if metodo == "GET" else {"data": dados}), timeout=60)
    j = r.json()
    if "error" in j:
        raise ErroMeta(j["error"].get("message", "erro")[:200])
    return j


def contas():
    u = (os.environ.get("META_USER_TOKEN") or "").strip()
    d = requests.get(API + "me/accounts", timeout=60, params={"access_token": u, "limit": 100,
                     "fields": "id,name,access_token,instagram_business_account{id,username}"}).json().get("data", [])
    out = {}
    for p in d:
        ig = p.get("instagram_business_account") or {}
        if (ig.get("username") or "").lower() == "araraquara_news":
            out["facebook"] = (p["id"], p["access_token"])
            out["instagram"] = (ig["id"], p["access_token"])
        if norm(p.get("name")).startswith("portal cidade"):
            out["portal_cidade"] = (p["id"], p["access_token"])
    return out


def esperar(container, token):
    for _ in range(25):
        st = meta("GET", container, token, {"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise ErroMeta(f"o Instagram recusou a imagem ({st})")
        time.sleep(4)
    raise ErroMeta("o Instagram demorou demais")


def ig_feed(ig, token, url, legenda):
    c = meta("POST", f"{ig}/media", token, {"image_url": url, "caption": legenda[:2200]})["id"]
    esperar(c, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]


def ig_story(ig, token, url):
    c = meta("POST", f"{ig}/media", token, {"image_url": url, "media_type": "STORIES"})["id"]
    esperar(c, token)
    return meta("POST", f"{ig}/media_publish", token, {"creation_id": c})["id"]


def fb_foto(pagina, token, url, texto, link):
    return meta("POST", f"{pagina}/photos", token, {"url": url, "message": f"{texto}\n\n👉 Leia: {link}"})["id"]


# ---------------------------------------------------------------- principal
def main():
    cfg = ler(ARQ_CONFIG, {})
    modos = {r: cfg.get(r, "desligado") for r in ("instagram", "stories", "facebook", "portal_cidade")}
    log(f"Modos: {modos}")
    if all(v == "desligado" for v in modos.values()):
        log("Tudo desligado (araraquara/redes-an-config.json).")
        return
    estado = ler(ARQ_ESTADO, {})
    try:
        itens, bruto = ler_rss()
    except Exception as e:
        log(f"RSS do site não respondeu ({type(e).__name__}); tenta na próxima rodada.")
        return
    log(f"RSS do site: {len(itens)} matérias.")
    if "--amostra" in sys.argv:
        log(bruto[:3000])
        for m in itens[:3]:
            log(json.dumps({k: (v[:120] if isinstance(v, str) else v) for k, v in m.items()}, ensure_ascii=False))
        return
    mats = estado.setdefault("materias", {})
    if not estado.get("inicio"):
        # primeira rodada: o que já está no RSS é antigo e não vai para as redes
        estado["inicio"] = datetime.now(SP).isoformat()
        for m in itens:
            mats[m["link"]] = {"titulo": m["titulo"], "antiga": True}
        gravar(ARQ_ESTADO, estado)
        log(f"Primeira rodada: {len(itens)} matérias antigas marcadas; a partir de agora só as novas vão para as redes.")
        return
    novas = [m for m in reversed(itens) if m["link"] and m["link"] not in mats]
    if "--ultima" in sys.argv and itens and not (mats.get(itens[0]["link"]) or {}).get("redes"):
        novas = [itens[0]]   # teste: a matéria mais recente do RSS (só se ainda não foi para nenhuma rede)
    log(f"Novas no RSS: {len(novas)}.")
    ensaio = ler(ARQ_ENSAIO, [])
    acesso = contas() if any(v == "publicar" for v in modos.values()) else {}
    ultimo_feed = estado.get("ultimo_feed")
    feitos = 0
    for m in novas:
        if feitos >= POR_RODADA:
            break
        breaking = bool(BREAKING.search(m["titulo"]))
        if modos["instagram"] == "publicar" and ultimo_feed and not breaking:
            if datetime.now(SP) - datetime.fromisoformat(ultimo_feed) < timedelta(minutes=INTERVALO_MIN):
                log("Intervalo mínimo do feed: o resto fica para a próxima rodada.")
                break
        feitos += 1
        log(f"\n== {m['titulo']}\n   {m['link']}")
        feed, story, motivo = escolher_imagem(m)
        textos, origem = chamadas(m)
        ficha = {"titulo": m["titulo"], "visto_em": datetime.now(SP).isoformat(), "imagem": motivo,
                 "feed": feed, "story": story, "redes": {}}
        log(f"   imagem: {motivo}\n   chamadas ({origem}): IG «{textos['instagram'][:90]}» | FB «{textos['facebook'][:90]}» | Portal Cidade «{textos['portal_cidade'][:90]}»")
        if not feed and not story:
            ficha["pendencia"] = "sem imagem utilizável: revisão humana"
        for rede in ("instagram", "stories", "facebook", "portal_cidade"):
            modo = modos[rede]
            img = story if rede == "stories" else feed
            if modo == "desligado":
                continue
            if not img:
                ficha["redes"][rede] = "pendente: sem imagem"
                continue
            if modo == "ensaio":
                ficha["redes"][rede] = "ensaio"
                continue
            try:
                if rede == "instagram":
                    ig, tok = acesso["instagram"]
                    pid = ig_feed(ig, tok, img, textos["instagram"])
                    estado.setdefault("posts_ig", {})[pid] = m["link"]
                    estado["ultimo_feed"] = ultimo_feed = datetime.now(SP).isoformat()
                elif rede == "stories":
                    ig, tok = acesso["instagram"]
                    pid = ig_story(ig, tok, img)
                else:
                    pag, tok = acesso[rede]
                    pid = fb_foto(pag, tok, img, textos[rede], m["link"])
                ficha["redes"][rede] = pid
                log(f"   {rede}: publicado ({pid})")
            except Exception as e:
                ficha["redes"][rede] = f"erro: {str(e)[:150]}"
                log(f"   {rede}: ERRO {e}")
        mats[m["link"]] = ficha
        if any(v == "ensaio" for v in ficha["redes"].values()) or ficha.get("pendencia"):
            ensaio.append({**ficha, "link": m["link"], "textos": textos})
    gravar(ARQ_ESTADO, estado)
    gravar(ARQ_ENSAIO, ensaio[-60:])


if __name__ == "__main__":
    main()
