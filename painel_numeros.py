"""Números do painel (02/12/2026), sem usar o Claude e sem gastar o crédito do plano.

A cada 30 minutos: seguidores do Instagram e do Facebook (Meta), inscritos e visualizações do YouTube,
e o que saiu hoje no site e nas redes. Grava os números como uma mensagem na etiqueta "painel-dados" do Gmail do Áfricas (sem enviar e-mail:
a mensagem é colocada direto na etiqueta, não chega na caixa de entrada nem notifica). O painel lê a mais
recente quando Washington abre a página ou aperta "Atualizar agora". Ficam só as 3 últimas.
Só leitura nas redes: não publica nem apaga nada."""
import json, os
from datetime import datetime, timezone, timedelta

import requests

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))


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


ETIQUETA = "painel-dados"
CONTA = "portalafricas@gmail.com"


def gravar(numeros):
    import imaplib, time
    from email.message import EmailMessage
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    agora = datetime.now(SP)
    numeros = {k: v for k, v in numeros.items() if v is not None}
    numeros["atualizado_em"] = agora.strftime("%d/%m/%Y %H:%M")
    msg = EmailMessage()
    msg["From"] = msg["To"] = CONTA
    CURTO = {"instagram": "ig", "facebook": "fb", "youtube": "yt", "youtube_views": "ytv", "youtube_videos": "ytn",
             "site_hoje": "site", "redes_hoje": "redes", "instagram_ontem": "igo"}
    curto = {CURTO[k]: v for k, v in numeros.items() if k in CURTO}
    # formato simples "chave=valor", com a hora primeiro: o assunto pode chegar cortado no fim
    msg["Subject"] = "painel-dados em=" + agora.strftime("%d/%m_%H:%M") + " " + " ".join(f"{k}={v}" for k, v in curto.items())
    msg.set_content(json.dumps(numeros, ensure_ascii=False))
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
    imap.login(CONTA, senha)
    imap.create(ETIQUETA)   # já existe = só ignora
    ok, _ = imap.append(ETIQUETA, "(\\Seen)", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
    if ok != "OK":
        raise SystemExit("Gmail recusou a gravação do painel")
    imap.select(ETIQUETA)
    _, ids = imap.search(None, "ALL")
    velhos = ids[0].split()[:-3]
    if velhos:
        imap.store(b",".join(velhos), "+X-GM-LABELS", "\\Trash")
    imap.logout()
    print("Painel: números gravados: " + ", ".join(f"{k}={v}" for k, v in numeros.items()))


if __name__ == "__main__":
    n = {**meta(), **youtube(), **hoje_no_ar()}
    n.update(historico(n))
    gravar(n)
