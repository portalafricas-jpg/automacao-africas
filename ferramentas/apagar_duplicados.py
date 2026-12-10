"""Apaga cópias repetidas de um post no Instagram e no Facebook do Áfricas, mantendo só a primeira.

Uso único autorizado por Washington em 10/12/2026: as cópias do post do Olodum (PanAfro FEMADUM) publicadas
pela falha do robô na madrugada. Procura só nos posts das últimas 48 horas cujo texto tenha TRECHO.
Registra o resultado em estado/relatorios/apagar-duplicados.md.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

TRECHO = "PanAfro"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = os.path.join(RAIZ, "estado", "relatorios", "apagar-duplicados.md")
API = "https://graph.facebook.com/v21.0/"


def chamar(caminho, token, metodo="GET", **params):
    params["access_token"] = token
    url = API + caminho + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, method=metodo)
    try:
        return json.loads(urllib.request.urlopen(req, timeout=60).read()), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.loads(e.read() or b"{}").get("error", {}).get("message", str(e))
        except Exception:
            return None, str(e)


def limpar(itens, campo_texto, campo_data, apagar, token, rede, linhas):
    alvo = [i for i in itens if TRECHO.lower() in (i.get(campo_texto) or "").lower()]
    alvo.sort(key=lambda i: i.get(campo_data, ""))
    linhas.append(f"## {rede}: {len(alvo)} posts com '{TRECHO}'")
    if not alvo:
        return
    linhas.append(f"- mantido: {alvo[0].get('permalink') or alvo[0].get('permalink_url') or alvo[0]['id']} ({alvo[0].get(campo_data)})")
    for i in alvo[1:]:
        r, erro = apagar(i["id"], token)
        ref = i.get("permalink") or i.get("permalink_url") or i["id"]
        linhas.append(f"- {'APAGADO' if not erro else 'NÃO APAGOU'}: {ref} ({i.get(campo_data)}){' — ' + erro if erro else ''}")


def main():
    token = os.environ.get("META_PAGE_TOKEN") or ""
    token_usuario = os.environ.get("META_USER_TOKEN") or ""
    ig = os.environ.get("IG_USER_ID") or ""
    pagina = os.environ.get("FB_PAGE_ID") or ""
    desde = datetime.now(timezone.utc) - timedelta(hours=48)
    linhas = [f"# Apagar cópias repetidas — {datetime.now(timezone(timedelta(hours=-3))).strftime('%d/%m/%Y %H:%M')}", ""]

    midia, erro = chamar(f"{ig}/media", token, fields="id,caption,timestamp,permalink", limit=50)
    if erro:
        linhas.append(f"Instagram: não deu para ler ({erro})")
    else:
        recentes = [m for m in midia.get("data", []) if m.get("timestamp", "") >= desde.strftime("%Y-%m-%dT%H:%M:%S")]
        limpar(recentes, "caption", "timestamp", lambda i, t: chamar(i, t, "DELETE"), token, "Instagram", linhas)

    # token da página (o de usuário não apaga post da página)
    tok_pag = token
    if token_usuario and pagina:
        r, _ = chamar(pagina, token_usuario, fields="access_token")
        if r and r.get("access_token"):
            tok_pag = r["access_token"]
    posts, erro = chamar(f"{pagina}/posts", tok_pag, fields="id,message,created_time,permalink_url", limit=50,
                         since=int(desde.timestamp()))
    if erro:
        linhas.append(f"Facebook: não deu para ler ({erro})")
    else:
        limpar(posts.get("data", []), "message", "created_time", lambda i, t: chamar(i, t, "DELETE"), tok_pag, "Facebook", linhas)

    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    with open(ARQ, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
