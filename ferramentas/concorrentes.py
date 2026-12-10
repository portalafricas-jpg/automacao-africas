"""Comparação com concorrentes no Instagram (aprovada por Washington em 09/12/2026).

Só leitura e custo zero: usa a consulta gratuita business_discovery da Graph API, pela conta do @africasplay.
Não usa a API do Claude, não publica nada e não envia e-mail.

Para cada perfil de assessorias/concorrentes.json (e o próprio @africasplay) lê:
- seguidores e total de posts;
- os últimos POSTS posts: formato (foto, carrossel, Reels/vídeo), curtidas, comentários e horário.

Calcula, por perfil e no geral:
- posts por dia;
- média de curtidas + comentários por formato;
- engajamento por post em relação aos seguidores (para comparar perfis de tamanhos diferentes);
- horários de maior engajamento;
- os 5 posts com mais interação de cada perfil.

Guarda o histórico diário de seguidores (para medir crescimento) em estado/concorrentes.json
e o relatório em estado/relatorios/concorrentes.json e .md (vão para o painel).
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_LISTA = os.path.join(RAIZ, "assessorias", "concorrentes.json")
ARQ_ESTADO = os.path.join(RAIZ, "estado", "concorrentes.json")
ARQ_REL_JSON = os.path.join(RAIZ, "estado", "relatorios", "concorrentes.json")
ARQ_REL_MD = os.path.join(RAIZ, "estado", "relatorios", "concorrentes.md")
POSTS = 50
BRT = timezone(timedelta(hours=-3))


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


def consultar(token, ig, usuario, com_tipo_produto=True):
    extra = ",media_product_type" if com_tipo_produto else ""
    campos = (f"business_discovery.username({usuario}){{username,name,followers_count,media_count,"
              f"media.limit({POSTS}){{id,caption,media_type{extra},permalink,timestamp,like_count,comments_count}}}}")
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
            if com_tipo_produto and "media_product_type" in msg:
                return consultar(token, ig, usuario, com_tipo_produto=False)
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


def formato(m):
    if m.get("media_product_type") == "REELS":
        return "Reels"
    return {"IMAGE": "Foto", "CAROUSEL_ALBUM": "Carrossel", "VIDEO": "Vídeo/Reels"}.get(m.get("media_type"), "Outro")


def quando(ts):
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z").astimezone(BRT)
    except Exception:
        return None


def analisar(perfil):
    seg = perfil.get("followers_count") or 0
    posts = (perfil.get("media") or {}).get("data") or []
    linhas = []
    for m in posts:
        d = quando(m.get("timestamp", ""))
        inter = (m.get("like_count") or 0) + (m.get("comments_count") or 0)
        linhas.append({"formato": formato(m), "data": d, "curtidas": m.get("like_count") or 0,
                       "comentarios": m.get("comments_count") or 0, "interacao": inter,
                       "legenda": re.sub(r"\s+", " ", m.get("caption") or "")[:220],
                       "link": m.get("permalink", "")})
    datas = [l["data"] for l in linhas if l["data"]]
    dias = max((max(datas) - min(datas)).total_seconds() / 86400, 1) if len(datas) > 1 else 1
    por_fmt = defaultdict(list)
    por_faixa = defaultdict(list)
    for l in linhas:
        por_fmt[l["formato"]].append(l["interacao"])
        if l["data"]:
            faixa = f"{(l['data'].hour // 3) * 3:02d}h-{(l['data'].hour // 3) * 3 + 3:02d}h"
            por_faixa[faixa].append(l["interacao"])
    media = lambda v: round(sum(v) / len(v), 1) if v else 0
    total = len(linhas)
    return {
        "seguidores": seg,
        "posts_total": perfil.get("media_count"),
        "posts_lidos": total,
        "periodo_dias": round(dias, 1),
        "posts_por_dia": round(total / dias, 1) if total else 0,
        "interacao_media": media([l["interacao"] for l in linhas]),
        "engajamento_por_post_pct": round(100 * media([l["interacao"] for l in linhas]) / seg, 3) if seg else 0,
        "formatos": {f: {"posts": len(v), "parte_pct": round(100 * len(v) / total), "interacao_media": media(v),
                         "engajamento_pct": round(100 * media(v) / seg, 3) if seg else 0}
                     for f, v in sorted(por_fmt.items(), key=lambda x: -media(x[1]))},
        "faixas_horario": {f: {"posts": len(v), "interacao_media": media(v)}
                           for f, v in sorted(por_faixa.items())},
        "todos": [{"formato": l["formato"], "data": l["data"].strftime("%d/%m %H:%M") if l["data"] else "",
                   "interacao": l["interacao"], "comentarios": l["comentarios"], "legenda": l["legenda"], "link": l["link"]}
                  for l in sorted(linhas, key=lambda x: -x["interacao"])],
        "top5": [{k: (l[k].strftime("%d/%m %H:%M") if k == "data" and l[k] else l[k])
                  for k in ("formato", "data", "curtidas", "comentarios", "legenda", "link")}
                 for l in sorted(linhas, key=lambda x: -x["interacao"])[:5]],
    }


def main():
    token = os.environ.get("META_PAGE_TOKEN") or os.environ.get("META_USER_TOKEN")
    ig = os.environ.get("IG_USER_ID")
    if not token or not ig:
        sys.exit("Faltam META_PAGE_TOKEN/META_USER_TOKEN e IG_USER_ID (Secrets do GitHub).")

    # contas do Instagram ligadas às páginas da mesma conta Meta (para achar o @ certo dos nossos perfis)
    proprias = {}
    tok_u = os.environ.get("META_USER_TOKEN")
    if tok_u:
        try:
            url = ("https://graph.facebook.com/v21.0/me/accounts?fields=name,instagram_business_account{username}"
                   f"&limit=50&access_token={urllib.parse.quote(tok_u)}")
            for pg in json.loads(urllib.request.urlopen(url, timeout=60).read()).get("data", []):
                u = (pg.get("instagram_business_account") or {}).get("username")
                if u:
                    proprias[pg.get("name", "")] = u
        except Exception as e:
            print("Contas próprias: não deu para ler", e)
    print("Contas próprias:", proprias)
    lista = ler(ARQ_LISTA, {"perfis": []})["perfis"]
    for p in lista:  # nome da página igual ao do perfil: usa o @ da conta ligada
        for nome_pg, u in proprias.items():
            if p["nome"].lower().replace(" ", "") in nome_pg.lower().replace(" ", "") and u not in p["instagram"]:
                p["instagram"] = [u] + p["instagram"]
    estado = ler(ARQ_ESTADO, {"historico": {}})
    agora = datetime.now(BRT)
    hoje = agora.strftime("%Y-%m-%d")
    rel = {"atualizado_em": agora.strftime("%Y-%m-%d %H:%M"), "perfis": {}, "falhas": [], "geral_formatos": {},
           "contas_proprias": proprias}
    geral = defaultdict(lambda: defaultdict(list))

    for p in lista:
        dados, erro = None, "sem @"
        for arroba in p["instagram"]:
            dados, erro = consultar(token, ig, arroba.lstrip("@"))
            if dados:
                break
        if not dados:
            rel["falhas"].append({"nome": p["nome"], "tentados": p["instagram"], "motivo": erro})
            print(f"FALHA {p['nome']}: {erro}")
            continue
        a = analisar(dados)
        a["instagram"] = "@" + dados.get("username", "")
        hist = estado["historico"].setdefault(a["instagram"], {})
        hist[hoje] = a["seguidores"]
        datas = sorted(hist)
        if len(datas) > 1:
            a["crescimento_desde"] = {"data": datas[0], "seguidores": hist[datas[-1]] - hist[datas[0]]}
        rel["perfis"][p["nome"]] = a
        a["grupo"] = p.get("grupo", "nicho")
        if a["grupo"] != "nos":
            for f, v in a["formatos"].items():
                geral[a["grupo"]][f].append(v["engajamento_pct"])
        print(f"OK {p['nome']} {a['instagram']}: {a['seguidores']} seguidores, {a['posts_por_dia']} posts/dia")
        time.sleep(2)

    rel["geral_formatos"] = {g: {f: round(sum(v) / len(v), 3) for f, v in sorted(fs.items(), key=lambda x: -sum(x[1]) / len(x[1]))}
                             for g, fs in geral.items()}
    salvar(ARQ_ESTADO, estado)
    salvar(ARQ_REL_JSON, rel)

    md = [f"# Concorrentes no Instagram — {agora.strftime('%d/%m/%Y %H:%M')}", "",
          "Só leitura (consulta gratuita da Meta). Engajamento = (curtidas + comentários) ÷ seguidores, por post.", "",
          "| Perfil | Seguidores | Posts/dia | Interação média | Engajamento/post |", "|---|---|---|---|---|"]
    for nome, a in rel["perfis"].items():
        md.append(f"| {nome} ({a['instagram']}) | {a['seguidores']:,} | {a['posts_por_dia']} | {a['interacao_media']} | {a['engajamento_por_post_pct']}% |".replace(",", "."))
    for g, fs in rel["geral_formatos"].items():
        md += ["", f"## Formato que mais engaja (média — {g})", ""]
        md += [f"- {f}: {v}%" for f, v in fs.items()]
    for nome, a in rel["perfis"].items():
        md += ["", f"## {nome} ({a['instagram']})", ""]
        md += [f"- {f}: {v['posts']} posts ({v['parte_pct']}%), interação média {v['interacao_media']}, engajamento {v['engajamento_pct']}%"
               for f, v in a["formatos"].items()]
        md += ["", "Melhores horários (interação média):"]
        md += [f"- {f}: {v['interacao_media']} ({v['posts']} posts)" for f, v in a["faixas_horario"].items()]
        md += ["", "Top 5:"]
        md += [f"- {t['formato']} {t['data']}: {t['curtidas']} curtidas, {t['comentarios']} comentários — {t['legenda']} {t['link']}" for t in a["top5"]]
    if rel["falhas"]:
        md += ["", "## Não deu para ler", ""] + [f"- {f['nome']} {f['tentados']}: {f['motivo']}" for f in rel["falhas"]]
    os.makedirs(os.path.dirname(ARQ_REL_MD), exist_ok=True)
    with open(ARQ_REL_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
