"""Repostar a matéria da Liniker (Arena Fonte Nova) com a regra nova das fotos (uso único).

Autorizado por Washington em 18/12/2026: o carrossel saiu com fotos da Luedji Luna sem o nome dela.
1) apaga o que a API deixar: Instagram, Facebook do Áfricas e a cópia na Pensar Africanamente;
2) publica de novo no Instagram, no Facebook (e espelho) e no TikTok, com a regra nova
   (pessoa citada entra com o nome em destaque e frase de valorização).
Threads e LinkedIn não repetem (lá não havia foto errada).
Resultado em estado/relatorios/repostar-liniker.md.
"""
import json
import os
import sys
import types
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
os.chdir(RAIZ)

import requests  # noqa: E402

LINK = "https://www.africas.com.br/noticia/liniker-encerra-turne-de-caju-na-arena-fonte-nova"
TITULO = "Liniker encerra turnê de Caju na Arena Fonte Nova"
IG_ANTIGO = "18665479180017929"
FB_ANTIGO = "103917485738096_1167751112688218"
API = "https://graph.facebook.com/v21.0/"
ARQ = os.path.join(RAIZ, "estado", "relatorios", "repostar-liniker.md")
linhas = [f"# Repostar Liniker — {(datetime.now(timezone.utc) - timedelta(hours=3)).strftime('%d/%m/%Y %H:%M')}", ""]


def apagar(ident, token):
    r = requests.delete(API + ident, params={"access_token": token}, timeout=60)
    if r.ok:
        return "APAGADO"
    try:
        return "NÃO APAGOU — " + r.json().get("error", {}).get("message", r.text[:150])
    except Exception:
        return "NÃO APAGOU — " + r.text[:150]


def main():
    token = os.environ["META_PAGE_TOKEN"].strip()
    pagina = os.environ["FB_PAGE_ID"].strip()
    ig = os.environ["IG_USER_ID"].strip()

    # 1) apagar
    linhas.append(f"- Instagram (carrossel antigo): {apagar(IG_ANTIGO, token)}")
    linhas.append(f"- Facebook Áfricas (post antigo): {apagar(FB_ANTIGO, token)}")
    try:
        import espelho
        desde = int((datetime.now(timezone.utc) - timedelta(hours=8)).timestamp())
        for nome, pid, tok in espelho.paginas():
            posts = requests.get(API + f"{pid}/posts", params={"access_token": tok, "since": desde, "limit": 50,
                                                               "fields": "id,message"}, timeout=60).json()
            achados = [p for p in posts.get("data", []) if "Liniker" in (p.get("message") or "")
                       and "Fonte Nova" in (p.get("message") or "")]
            if not achados:
                linhas.append(f"- {nome}: cópia não encontrada (nada a apagar)")
            for p in achados:
                linhas.append(f"- {nome} (cópia antiga {p['id']}): {apagar(p['id'], tok)}")
    except Exception as e:
        linhas.append(f"- Pensar Africanamente: não conferiu ({e})")

    # 2) republicar
    import redes
    # Threads e LinkedIn não repetem
    import linkedin_pagina
    linkedin_pagina.publicar_materia = lambda *a, **k: None
    import threads
    threads.publicar_materia = lambda *a, **k: None
    # TikTok: identificação nova (a antiga já foi usada) e sem a espera de 90 min
    import tiktok
    original = tiktok.enfileirar_fotos
    tiktok.enfileirar_fotos = lambda fotos, titulo, desc, origem, ident: original(fotos, titulo, desc, origem, ident + "-2")
    original_pub = tiktok.publicar_materia
    tiktok.publicar_materia = lambda item, fotos: original_pub(dict(item, breaking=True), fotos)

    itens = redes.ler_rss_site()
    item = next((i for i in itens if (i.get("link") or "").rstrip("/") == LINK), None)
    if item is None:
        item = next((i for i in itens if redes.normalizar(i.get("titulo", "")) == redes.normalizar(TITULO)), None)
    if item is None:
        linhas.append("- Republicar: a matéria não apareceu no RSS geral do site; nada publicado.")
        return
    registro = {redes.normalizar(m.get("titulo", "")): m for m in redes.ler_json(redes.ARQ_PUBLICADAS, [])}
    info = redes.classificar(item, registro)
    if not item.get("arte_post"):
        item["arte_post"] = item.get("foto")
    dados = redes.para_fila(item, info)
    post = redes.publicar_materia(redes.da_fila(dados), token, pagina, ig, forcar_unica=False)
    linhas.append(f"- Republicado: {post.get('formato')} — Instagram {post.get('ig_link')} | Facebook {post.get('fb_post')}")
    posts = redes.ler_json(redes.ARQ_POSTS, [])
    posts = [p for p in posts if p.get("ig_media") != IG_ANTIGO]
    post["resumo"] = (item.get("resumo") or "")[:400]
    posts.append(post)
    redes.salvar_json(redes.ARQ_POSTS, posts)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        linhas.append(f"- ERRO: {e}")
        raise
    finally:
        os.makedirs(os.path.dirname(ARQ), exist_ok=True)
        with open(ARQ, "w", encoding="utf-8") as f:
            f.write("\n".join(linhas) + "\n")
        print("\n".join(linhas))
