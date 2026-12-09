"""Radar das escolas de samba (aprovado por Washington em 07/12/2026).

Só leitura e custo zero: usa a consulta gratuita business_discovery da Graph API, pela conta do @africasplay,
para ler os últimos posts do Instagram oficial de cada escola (assessorias/escolas-samba.json).
Não usa a API do Claude, não publica nada e não envia e-mail.

- O @ oficial é o PRIMEIRO da lista de cada escola. Os secundários (@renatocipriano, @galeriadotatuape,
  @tommaiorcultural) não entram.
- Grava só os posts novos em estado/radar-escolas.json.
- Marca "bom para pauta" por regra simples: tem foto ou vídeo e a legenda fala de ensaio, fantasia, barracão,
  comunidade, samba-enredo, bateria, rainha, carnavalesco ou desfile.
- Não baixa nenhum arquivo, a não ser de escola com "autorizada": true em escolas-samba.json
  (por enquanto nenhuma tem).
- O relatório vai para o painel: estado/relatorios/radar-escolas.json e .md.
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_ESCOLAS = os.path.join(RAIZ, "assessorias", "escolas-samba.json")
ARQ_ESTADO = os.path.join(RAIZ, "estado", "radar-escolas.json")
ARQ_REL_JSON = os.path.join(RAIZ, "estado", "relatorios", "radar-escolas.json")
ARQ_REL_MD = os.path.join(RAIZ, "estado", "relatorios", "radar-escolas.md")
PASTA_MIDIA = os.path.join(RAIZ, "midia-escolas")  # só recebe arquivos de escola autorizada

SECUNDARIOS = {"@renatocipriano", "@galeriadotatuape", "@tommaiorcultural"}
POSTS_POR_ESCOLA = 12       # quantos posts recentes ler de cada escola
GUARDAR_POR_ESCOLA = 150    # quantos posts manter no estado por escola (os mais antigos saem)
BRT = timezone(timedelta(hours=-3))

TIPOS = {"IMAGE": "foto", "VIDEO": "vídeo", "CAROUSEL_ALBUM": "carrossel"}
# radicais sem acento, para pegar plural, hashtag e variações (ensaio/ensaios, desfile/desfilar, #sambaenredo...)
PALAVRAS = {
    "ensaio": r"ensai",
    "fantasia": r"fantasi",
    "barracão": r"barrac",
    "comunidade": r"comunidad",
    "samba-enredo": r"samba[\s\-_]?enredo",
    "bateria": r"bateri",
    "rainha": r"rainha",
    "carnavalesco": r"carnavalesc",
    "desfile": r"desfil",
}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()


def temas(legenda):
    base = sem_acento(legenda)
    return [nome for nome, rx in PALAVRAS.items() if re.search(rx, base)]


def ler(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def salvar(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def consultar(token, ig, usuario):
    campos = (f"business_discovery.username({usuario}){{username,name,media.limit({POSTS_POR_ESCOLA})"
              "{id,caption,media_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count,"
              "children{media_type,media_url}}}")
    url = (f"https://graph.facebook.com/v21.0/{ig}?fields={urllib.parse.quote(campos)}"
           f"&access_token={urllib.parse.quote(token)}")
    for tentativa in range(2):
        try:
            r = json.loads(urllib.request.urlopen(url, timeout=60).read())
            return r.get("business_discovery") or {}, None
        except urllib.error.HTTPError as e:
            try:
                msg = json.loads(e.read() or b"{}").get("error", {}).get("message", str(e))
            except Exception:
                msg = str(e)
            if tentativa == 0 and e.code >= 500:
                time.sleep(5)
                continue
            return None, msg[:200]
        except Exception as e:
            if tentativa == 0:
                time.sleep(5)
                continue
            return None, str(e)[:200]
    return None, "sem resposta"


def montar_post(esc, arroba, m):
    tipo = TIPOS.get(m.get("media_type"), (m.get("media_type") or "").lower())
    legenda = m.get("caption") or ""
    achados = temas(legenda)
    tem_midia = m.get("media_type") in TIPOS
    filhos = [c.get("media_url") for c in ((m.get("children") or {}).get("data") or []) if c.get("media_url")]
    return {
        "id": m.get("id"),
        "escola": esc["nome"],
        "estado_escola": esc.get("estado", ""),
        "instagram": arroba,
        "tipo": tipo,
        "legenda": legenda,
        "media_url": m.get("media_url") or m.get("thumbnail_url") or "",
        "carrossel_urls": filhos,
        "permalink": m.get("permalink", ""),
        "data": m.get("timestamp", ""),
        "curtidas": m.get("like_count"),
        "comentarios": m.get("comments_count"),
        "temas": achados,
        "bom_para_pauta": bool(tem_midia and achados),
        "visto_em": datetime.now(BRT).strftime("%Y-%m-%d %H:%M"),
        "baixado": False,
    }


def baixar(post, esc):
    """Só chamada para escola com "autorizada": true. Guarda em midia-escolas/<instagram>/."""
    urls = post["carrossel_urls"] or ([post["media_url"]] if post["media_url"] else [])
    pasta = os.path.join(PASTA_MIDIA, post["instagram"].lstrip("@"))
    os.makedirs(pasta, exist_ok=True)
    arquivos = []
    for i, u in enumerate(urls, 1):
        ext = ".mp4" if (".mp4" in u.split("?")[0] or post["tipo"] == "vídeo") else ".jpg"
        destino = os.path.join(pasta, f"{post['id']}_{i}{ext}")
        try:
            with urllib.request.urlopen(u, timeout=120) as r, open(destino, "wb") as f:
                f.write(r.read())
            arquivos.append(os.path.relpath(destino, RAIZ))
        except Exception as e:
            print(f"  não deu para baixar {u[:60]}...: {e}")
    post["baixado"] = bool(arquivos)
    post["arquivos"] = arquivos


def relatorio(novos, falhas, total_escolas, agora):
    bons = [p for p in novos if p["bom_para_pauta"]]
    rel = {
        "atualizado_em": agora.strftime("%Y-%m-%d %H:%M"),
        "escolas_lidas": total_escolas - len(falhas),
        "escolas_com_falha": falhas,
        "posts_novos": len(novos),
        "bons_para_pauta": len(bons),
        "bons": [{k: p[k] for k in ("escola", "instagram", "tipo", "temas", "permalink", "data", "curtidas")}
                 | {"legenda": p["legenda"][:200]} for p in bons],
        "por_escola": {},
    }
    for p in novos:
        e = rel["por_escola"].setdefault(p["escola"], {"novos": 0, "bons": 0})
        e["novos"] += 1
        e["bons"] += int(p["bom_para_pauta"])
    salvar(ARQ_REL_JSON, rel)

    linhas = [f"# Radar das escolas de samba — {agora.strftime('%d/%m/%Y %H:%M')}", "",
              "Só leitura (consulta gratuita da Meta). Nada foi baixado, publicado ou enviado.", "",
              f"- Escolas lidas: {rel['escolas_lidas']} de {total_escolas}",
              f"- Posts novos: {len(novos)}",
              f"- Bons para pauta: {len(bons)}", ""]
    if bons:
        linhas += ["## Bons para pauta", ""]
        for p in sorted(bons, key=lambda x: -(x["curtidas"] or 0)):
            leg = re.sub(r"\s+", " ", p["legenda"])[:140]
            linhas.append(f"- **{p['escola']}** ({p['tipo']}, {p['curtidas'] or 0} curtidas, "
                          f"{', '.join(p['temas'])}): {leg} — {p['permalink']}")
        linhas.append("")
    if falhas:
        linhas += ["## Não deu para ler", ""] + [f"- {f['escola']} ({f['instagram']}): {f['motivo']}" for f in falhas] + [""]
    os.makedirs(os.path.dirname(ARQ_REL_MD), exist_ok=True)
    with open(ARQ_REL_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    return rel


def main():
    token = os.environ.get("META_PAGE_TOKEN") or os.environ.get("META_USER_TOKEN")
    ig = os.environ.get("IG_USER_ID")
    if not token or not ig:
        sys.exit("Faltam META_PAGE_TOKEN/META_USER_TOKEN e IG_USER_ID (Secrets do GitHub).")

    escolas = ler(ARQ_ESCOLAS, {"escolas": []})["escolas"]
    estado = ler(ARQ_ESTADO, {"posts": {}})
    estado.setdefault("posts", {})
    agora = datetime.now(BRT)
    novos, falhas, lidas = [], [], 0

    for esc in escolas:
        oficiais = [a for a in esc.get("instagram", []) if a.lower() not in SECUNDARIOS]
        if not oficiais:
            continue
        arroba = oficiais[0]
        lidas += 1
        dados, erro = consultar(token, ig, arroba.lstrip("@"))
        if erro:
            falhas.append({"escola": esc["nome"], "instagram": arroba, "motivo": erro})
            print(f"FALHOU {arroba:32} {erro[:100]}")
            continue
        n = 0
        for m in (dados.get("media") or {}).get("data", []):
            if not m.get("id") or m["id"] in estado["posts"]:
                continue
            post = montar_post(esc, arroba, m)
            if esc.get("autorizada") is True and post["tipo"] in ("foto", "vídeo", "carrossel"):
                baixar(post, esc)
            estado["posts"][m["id"]] = post
            novos.append(post)
            n += 1
        print(f"OK     {arroba:32} {n} novos")
        time.sleep(1)

    # mantém só os mais recentes de cada escola
    por_escola = {}
    for pid, p in estado["posts"].items():
        por_escola.setdefault(p["instagram"], []).append((p.get("data", ""), pid))
    for lista in por_escola.values():
        for _, pid in sorted(lista, reverse=True)[GUARDAR_POR_ESCOLA:]:
            estado["posts"].pop(pid, None)

    estado["atualizado_em"] = agora.strftime("%Y-%m-%d %H:%M")
    estado["ultima_rodada"] = {"novos": len(novos), "bons_para_pauta": sum(p["bom_para_pauta"] for p in novos),
                               "falhas": len(falhas)}
    salvar(ARQ_ESTADO, estado)
    rel = relatorio(novos, falhas, lidas, agora)
    print(f"\nPosts novos: {rel['posts_novos']} | bons para pauta: {rel['bons_para_pauta']} | falhas: {len(falhas)}")


if __name__ == "__main__":
    main()
