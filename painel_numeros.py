"""Números do painel (02/12/2026), sem usar o Claude e sem gastar o crédito do plano.

A cada 30 minutos: seguidores do Instagram e do Facebook (Meta), inscritos e visualizações do YouTube,
e o que saiu hoje no site e nas redes. Grava no banco D1 "painel-africas" da Cloudflare (tabela numeros),
que o painel lê quando Washington abre a página ou aperta "Atualizar agora".
Só leitura nas redes: não publica nem apaga nada."""
import json, os
from datetime import datetime, timezone, timedelta

import requests

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
CF = "https://api.cloudflare.com/client/v4"
BANCO = "82e7f8ef-8d98-4718-881d-920546a6b1c0"   # D1 painel-africas


def meta():
    tok, ig, pag = (os.environ.get(k, "") for k in ("META_PAGE_TOKEN", "IG_USER_ID", "FB_PAGE_ID"))
    out = {}
    try:
        out["instagram"] = requests.get(f"https://graph.facebook.com/v26.0/{ig}",
                                        params={"fields": "followers_count", "access_token": tok}, timeout=30).json().get("followers_count")
    except Exception as e:
        print("Instagram:", type(e).__name__)
    try:
        out["facebook"] = requests.get(f"https://graph.facebook.com/v26.0/{pag}",
                                       params={"fields": "followers_count", "access_token": tok}, timeout=30).json().get("followers_count")
    except Exception as e:
        print("Facebook:", type(e).__name__)
    return out


def youtube():
    try:
        import youtube as Y
        acesso = Y.token()
        d = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics", "mine": "true"},
                         headers={"Authorization": f"Bearer {acesso}"}, timeout=30).json()
        s = d["items"][0]["statistics"]
        return {"youtube": int(s.get("subscriberCount", 0)), "youtube_views": int(s.get("viewCount", 0)),
                "youtube_videos": int(s.get("videoCount", 0))}
    except Exception as e:
        print("YouTube:", type(e).__name__, str(e)[:120])
        return {}


def hoje_no_ar():
    hoje = datetime.now(SP).strftime("%Y-%m-%d")
    def conta(arq, campo):
        try:
            return sum(1 for x in json.load(open(os.path.join(PASTA, "estado", arq), encoding="utf-8"))
                       if str(x.get(campo, "")).startswith(hoje) or
                       (x.get(campo) and datetime.fromisoformat(x[campo]).astimezone(SP).strftime("%Y-%m-%d") == hoje))
        except Exception:
            return None
    return {"site_hoje": conta("publicadas.json", "publicado_em"), "redes_hoje": conta("posts-redes.json", "publicado_em")}


def historico(n):
    """Variação do Instagram em relação a ontem (do histórico diário do robô de resultados)."""
    try:
        h = json.load(open(os.path.join(PASTA, "estado", "relatorios", "seguidores-historico.json"), encoding="utf-8"))
        ontem = [x for x in h if x["dia"] < datetime.now(SP).strftime("%Y-%m-%d")]
        if ontem and n.get("instagram"):
            return {"instagram_ontem": ontem[-1]["instagram"]}
    except Exception:
        pass
    return {}


def gravar(numeros):
    tok = os.environ["CLOUDFLARE_API_TOKEN"].strip()
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
    conta = requests.get(f"{CF}/accounts", headers=h, timeout=30).json()["result"][0]["id"]
    agora = datetime.now(SP).strftime("%d/%m/%Y %H:%M")
    for chave, valor in numeros.items():
        if valor is None:
            continue
        r = requests.post(f"{CF}/accounts/{conta}/d1/database/{BANCO}/query", headers=h, timeout=30,
                          json={"sql": "INSERT INTO numeros (chave, valor, atualizado_em) VALUES (?, ?, ?) "
                                       "ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor, atualizado_em=excluded.atualizado_em",
                                "params": [chave, str(valor), agora]})
        if not r.ok or not r.json().get("success"):
            raise SystemExit(f"D1 recusou a gravação ({r.status_code}): {r.text[:200]}")
    print(f"Painel: {len(numeros)} números gravados às {agora}: " +
          ", ".join(f"{k}={v}" for k, v in numeros.items()))


if __name__ == "__main__":
    n = {**meta(), **youtube(), **hoje_no_ar()}
    n.update(historico(n))
    gravar(n)
