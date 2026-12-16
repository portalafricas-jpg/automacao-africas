"""Números do painel (02/12/2026; pacote completo em 09/12/2026), sem usar o Claude e sem gastar o crédito do plano.

A cada 30 minutos: seguidores do Instagram e do Facebook (Meta), inscritos, visualizações e últimos vídeos do YouTube,
o que saiu no site e nas redes, e o histórico de cada canal para os gráficos do painel.
Grava tudo como uma mensagem na etiqueta "painel-dados" do Gmail do Áfricas (sem enviar e-mail: a mensagem é
colocada direto na etiqueta, não chega na caixa de entrada nem notifica). O assunto leva os números principais
(formato antigo, que o painel ainda entende); o corpo leva o pacote completo em JSON (formato 2), que o painel lê
pelo conector do Gmail. Ficam só as 3 últimas mensagens.
Só leitura nas redes: não publica nem apaga nada. Nenhum número é inventado: o que não foi lido fica de fora."""
import json, os, urllib.parse
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta

import requests

PASTA = os.path.dirname(os.path.abspath(__file__))
SP = timezone(timedelta(hours=-3))
DIAS_GRAFICO = 60


def ler(caminho, padrao):
    try:
        return json.load(open(os.path.join(PASTA, caminho), encoding="utf-8"))
    except Exception:
        return padrao


def dia_sp(texto):
    """Data (AAAA-MM-DD, horário de São Paulo) de um carimbo ISO; vazio se não der para ler."""
    try:
        d = datetime.fromisoformat(str(texto).replace("Z", "+00:00").replace("+0000", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(SP).strftime("%Y-%m-%d")
    except Exception:
        return ""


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
    """Totais do canal e os 10 últimos vídeos enviados, com visualizações (gasta 3 unidades da cota de 10.000/dia)."""
    try:
        import youtube as Y
        H = {"Authorization": f"Bearer {Y.token()}"}
        d = requests.get("https://www.googleapis.com/youtube/v3/channels",
                         params={"part": "statistics,contentDetails", "mine": "true"}, headers=H, timeout=30).json()
        canal = d["items"][0]
        s = canal["statistics"]
        out = {"youtube": int(s.get("subscriberCount", 0)), "youtube_views": int(s.get("viewCount", 0)),
               "youtube_videos": int(s.get("videoCount", 0))}
        try:
            envios = canal["contentDetails"]["relatedPlaylists"]["uploads"]
            itens = requests.get("https://www.googleapis.com/youtube/v3/playlistItems",
                                 params={"part": "contentDetails", "playlistId": envios, "maxResults": 10},
                                 headers=H, timeout=30).json().get("items", [])
            ids = [i["contentDetails"]["videoId"] for i in itens]
            if ids:
                v = requests.get("https://www.googleapis.com/youtube/v3/videos",
                                 params={"part": "snippet,statistics,status", "id": ",".join(ids)},
                                 headers=H, timeout=30).json().get("items", [])
                por_id = {x["id"]: x for x in v}
                out["yt_ultimos"] = [{
                    "id": i,
                    "titulo": por_id[i]["snippet"]["title"],
                    "dia": dia_sp(por_id[i]["snippet"].get("publishedAt", "")),
                    "views": int(por_id[i]["statistics"].get("viewCount", 0)),
                    "status": por_id[i]["status"].get("privacyStatus", ""),
                } for i in ids if i in por_id]
        except Exception as e:
            print("YouTube (últimos vídeos):", type(e).__name__, str(e)[:120])
        return out
    except Exception as e:
        print("YouTube:", type(e).__name__, str(e)[:120])
        return {}


def threads():
    """Seguidores do Threads (conectado em 07/12/2026). Precisa da permissão de números (threads_manage_insights);
    se a autorização não tiver essa permissão, fica de fora e o painel mostra só "conectado"."""
    try:
        import threads as T
        tok, uid = T._token()
        d = T._get(f"{uid}/threads_insights", {"metric": "followers_count", "access_token": tok})
        for m in d.get("data", []):
            if m.get("name") == "followers_count":
                v = (m.get("total_value") or {}).get("value")
                if v is None and m.get("values"):
                    v = m["values"][-1].get("value")
                if v is not None:
                    return {"threads": int(v)}
        print("Threads: sem número na resposta:", json.dumps(d, ensure_ascii=False)[:300])
    except Exception as e:
        print("Threads:", type(e).__name__, str(e)[:120])
    return {}


def _dia_antes(end_time):
    d = datetime.strptime(end_time[:10], "%Y-%m-%d").date() - timedelta(days=1)
    return d.isoformat()


def threads_detalhe():
    """Visualizações e engajamento (curtidas, respostas, repostagens, citações) por dia no Threads
    (16/12/2026, permissão threads_manage_insights)."""
    out = {}
    try:
        import threads as T
        tok, uid = T._token()
        hoje = datetime.now(SP).date()
        d = T._get(f"{uid}/threads_insights", {"metric": "views", "since": int(datetime.combine(hoje - timedelta(days=14), datetime.min.time(), SP).timestamp()),
                                                "until": int(datetime.now(SP).timestamp()), "access_token": tok})
        for m in d.get("data", []):
            if m.get("name") == "views" and m.get("values"):
                out["th_views_dia"] = [[_dia_antes(v["end_time"]), v.get("value")] for v in m["values"] if v.get("end_time")]
        engaj = []
        for i in range(7, -1, -1):
            dia = hoje - timedelta(days=i)
            ini = datetime.combine(dia, datetime.min.time(), SP)
            fim = min(ini + timedelta(days=1), datetime.now(SP))
            r = T._get(f"{uid}/threads_insights", {"metric": "likes,replies,reposts,quotes", "since": int(ini.timestamp()),
                                                    "until": int(fim.timestamp()), "access_token": tok})
            tot = sum(((m.get("total_value") or {}).get("value") or 0) for m in r.get("data", []))
            engaj.append([dia.isoformat(), tot])
        out["th_engaj_dia"] = engaj
        print("Threads (alcance):", {k: v[-1] for k, v in out.items() if v})
    except Exception as e:
        print("Threads (alcance):", type(e).__name__, str(e)[:200])
    return out


def facebook_detalhe():
    """Alcance e engajamento por dia da página do Facebook (16/12/2026, permissão read_insights da META_USER_TOKEN).
    Cada métrica é pedida sozinha: se a Meta recusar uma, as outras seguem e o motivo fica no registro."""
    usuario = (os.environ.get("META_USER_TOKEN") or "").strip()
    pag = os.environ.get("FB_PAGE_ID", "")
    if not usuario or not pag:
        print("Facebook (alcance): falta META_USER_TOKEN ou FB_PAGE_ID")
        return {}
    try:
        tok = requests.get(f"https://graph.facebook.com/v26.0/{pag}",
                           params={"fields": "access_token", "access_token": usuario}, timeout=30).json().get("access_token")
    except Exception as e:
        print("Facebook (alcance): chave da página", type(e).__name__)
        return {}
    if not tok:
        print("Facebook (alcance): a Meta não devolveu a chave da página")
        return {}
    ate = datetime.now(SP).date() + timedelta(days=1)
    de = ate - timedelta(days=15)
    out = {}
    METRICAS = {"fb_alcance_dia": ("page_impressions_unique", "page_total_media_view_unique"),
                "fb_engaj_dia": ("page_post_engagements",),
                "fb_novos_dia": ("page_daily_follows_unique", "page_follows")}
    for campo, opcoes in METRICAS.items():
        for m in opcoes:
            try:
                r = requests.get(f"https://graph.facebook.com/v26.0/{pag}/insights",
                                 params={"metric": m, "period": "day", "since": de.isoformat(),
                                         "until": ate.isoformat(), "access_token": tok}, timeout=30).json()
            except Exception as e:
                print(f"Facebook ({m}):", type(e).__name__)
                continue
            dados = (r.get("data") or [{}])[0].get("values") if r.get("data") else None
            if not dados:
                print(f"Facebook ({m}): sem dados:", json.dumps(r.get("error", r), ensure_ascii=False)[:200])
                continue
            out[campo] = [[_dia_antes(v.get("end_time")), v.get("value")] for v in dados
                          if isinstance(v.get("value"), (int, float)) and v.get("end_time")]
            out[campo + "_metrica"] = m
            break
    if out:
        print("Facebook (alcance):", {k: (v[-1] if isinstance(v, list) and v else v) for k, v in out.items()})
    return out


def linkedin_pagina():
    """Seguidores da página do Áfricas no LinkedIn (16/12/2026, escopo r_organization_followers)."""
    try:
        import linkedin_pagina as L
        tok, d = L._token()
        urn = urllib.parse.quote(d.get("pagina", ""), safe="")
        for url in (f"https://api.linkedin.com/rest/networkSizes/{urn}?edgeType=COMPANY_FOLLOWED_BY_MEMBER",
                    f"https://api.linkedin.com/rest/networkSizes/{urn}?edgeType=CompanyFollowedByMember",
                    f"https://api.linkedin.com/rest/organizationalEntityFollowerStatistics?q=organizationalEntity&organizationalEntity={urn}"):
            st, r, _ = L._req(url, cab=L._cab(tok))
            if st == 200 and r.get("firstDegreeSize") is not None:
                return {"linkedin": int(r["firstDegreeSize"])}
            if st == 200 and r.get("elements"):
                e = r["elements"][0]
                tot = sum((x.get("followerCounts") or {}).get("organicFollowerCount", 0) +
                          (x.get("followerCounts") or {}).get("paidFollowerCount", 0)
                          for x in e.get("followerCountsByAssociationType", []))
                if tot:
                    return {"linkedin": int(tot)}
            print("LinkedIn (página): sem número:", url.split("/rest/")[1][:60], st, json.dumps(r, ensure_ascii=False)[:700])
    except BaseException as e:
        print("LinkedIn (página):", type(e).__name__, str(e)[:120])
    return {}


def por_dia(arq, campo):
    """Quantas peças saíram por dia (horário de São Paulo), a partir do registro dos robôs."""
    return Counter(dia_sp(x.get(campo)) for x in ler(os.path.join("estado", arq), []) if x.get(campo))


def historico(n, site, redes):
    """Uma linha por dia (últimos 60): seguidores e inscritos de cada canal, matérias no site e posts nas redes.
    Junta o histórico do robô de resultados (Instagram e Facebook desde 26/11) com o do painel (desde 02/12).
    O dia de hoje usa os números desta rodada."""
    linhas = defaultdict(dict)
    for h in ler("estado/relatorios/seguidores-historico.json", []):
        for k in ("instagram", "facebook"):
            if h.get(k) is not None:
                linhas[h["dia"]][k] = h[k]
    for h in ler("estado/relatorios/numeros-historico.json", []):
        for k in ("instagram", "facebook", "youtube", "youtube_views", "youtube_videos", "threads", "linkedin"):
            if h.get(k) is not None:
                linhas[h["dia"]][k] = h[k]
    hoje = datetime.now(SP).strftime("%Y-%m-%d")
    for k in ("instagram", "facebook", "youtube", "youtube_views", "youtube_videos", "threads", "linkedin"):
        if n.get(k) is not None:
            linhas[hoje][k] = n[k]
    for dia, q in site.items():
        if dia:
            linhas[dia]["site"] = q
    for dia, q in redes.items():
        if dia:
            linhas[dia]["redes"] = q
    corte = (datetime.now(SP) - timedelta(days=DIAS_GRAFICO - 1)).strftime("%Y-%m-%d")
    CURTO = {"instagram": "ig", "facebook": "fb", "youtube": "yt", "youtube_views": "ytv",
             "youtube_videos": "ytn", "threads": "th", "linkedin": "li", "site": "site", "redes": "redes"}
    return [{"dia": d, **{CURTO[k]: v for k, v in linhas[d].items()}} for d in sorted(linhas) if d >= corte]


def instagram_detalhe():
    """Do último relatório do robô de resultados (metricas.yml, uma vez por dia): seguidores novos por dia,
    alcance médio por categoria e por formato, e os posts que mais alcançaram nos últimos 7 dias."""
    m = ler("estado/relatorios/metricas-redes.json", {})
    out = {}
    if not m:
        return out
    out["ig_relatorio_em"] = dia_sp(m.get("gerado_em", ""))
    novos = (m.get("seguidores_30_dias") or {}).get("instagram") or {}
    if novos:
        out["ig_novos_dia"] = [[d, novos[d]] for d in sorted(novos)[-14:]]
    posts = m.get("posts") or []
    limite = (datetime.now(SP) - timedelta(days=7)).strftime("%Y-%m-%d")
    recentes = [p for p in posts if dia_sp(p.get("data", "")) >= limite and isinstance(p.get("reach"), (int, float))]

    def media(chave):
        g = defaultdict(list)
        for p in recentes:
            g[chave(p) or "Sem categoria"].append(p["reach"])
        return sorted(([k, round(sum(v) / len(v)), len(v)] for k, v in g.items()), key=lambda x: -x[1])

    if recentes:
        FORMATO = {"CAROUSEL_ALBUM": "Carrossel", "IMAGE": "Foto", "VIDEO": "Vídeo"}
        out["ig_alcance_categoria"] = media(lambda p: p.get("categoria"))
        out["ig_alcance_formato"] = media(lambda p: "Reels" if p.get("formato") == "REELS"
                                          else "Story" if p.get("formato") == "STORY"
                                          else FORMATO.get(p.get("tipo"), p.get("tipo")))
        out["ig_alcance_robo"] = media(lambda p: "Robô" if p.get("robo") else "Feito à mão")
        top = sorted(recentes, key=lambda p: -p["reach"])[:5]
        out["ig_top"] = [{"titulo": (p.get("titulo") or p.get("legenda") or "").strip().split("\n")[0][:90], "alcance": p["reach"],
                          "dia": dia_sp(p.get("data", "")), "link": p.get("link", "")} for p in top]
        out["ig_posts_7d"] = len(recentes)
        datas = sorted(dia_sp(p.get("data", "")) for p in recentes)
        out["ig_periodo"] = [datas[0], datas[-1]]   # o relatório guarda os 100 últimos posts: o período real
        out["app_7d"] = sum(int(p.get("comentaram_app") or 0) for p in recentes)
    return out


ETIQUETA = "painel-dados"
CONTA = os.environ.get("GMAIL_CONTA", "")  # e-mail da conta: Secret GMAIL_CONTA no GitHub


def gravar(numeros):
    import imaplib, time
    from email.message import EmailMessage
    senha = (os.environ.get("GMAIL_SENHA_APP") or "").replace(" ", "").strip()
    agora = datetime.now(SP)
    numeros = {k: v for k, v in numeros.items() if v is not None}
    numeros["atualizado_em"] = agora.strftime("%d/%m/%Y %H:%M")
    numeros["formato"] = 2
    msg = EmailMessage()
    msg["From"] = msg["To"] = CONTA
    CURTO = {"instagram": "ig", "facebook": "fb", "youtube": "yt", "youtube_views": "ytv", "youtube_videos": "ytn",
             "site_hoje": "site", "redes_hoje": "redes", "instagram_ontem": "igo"}
    curto = {CURTO[k]: v for k, v in numeros.items() if k in CURTO}
    # formato simples "chave=valor", com a hora primeiro: o assunto pode chegar cortado no fim
    msg["Subject"] = "painel-dados em=" + agora.strftime("%d/%m_%H:%M") + " " + " ".join(f"{k}={v}" for k, v in curto.items())
    msg.set_content(json.dumps(numeros, ensure_ascii=False, separators=(",", ":")))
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
    print("Painel: gravado ({} caracteres). Totais: {}".format(
        len(msg.get_content()), ", ".join(f"{k}={v}" for k, v in curto.items())))


ARQ_HIST = os.path.join(PASTA, "estado", "relatorios", "numeros-historico.json")


def guardar_dia(n):
    """Uma linha por dia com o total de cada canal (02/12/2026), para os gráficos e o relatório de crescimento.
    Grava só na primeira rodada do dia (não enche o GitHub). Canais novos entram aqui quando forem ligados."""
    hist = ler(ARQ_HIST, [])
    hoje = datetime.now(SP).strftime("%Y-%m-%d")
    if any(h.get("dia") == hoje for h in hist):
        return False
    linha = {"dia": hoje}
    for k in ("instagram", "facebook", "youtube", "youtube_views", "youtube_videos", "threads", "linkedin"):
        if n.get(k) is not None:
            linha[k] = n[k]
    hist.append(linha)
    json.dump(hist, open(ARQ_HIST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Histórico do dia guardado:", linha)
    return True


def montar():
    n = {**meta(), **youtube(), **threads(), **linkedin_pagina()}
    site, redes = por_dia("publicadas.json", "publicado_em"), por_dia("posts-redes.json", "publicado_em")
    hoje = datetime.now(SP).strftime("%Y-%m-%d")
    n["site_hoje"], n["redes_hoje"] = site.get(hoje, 0), redes.get(hoje, 0)
    hist = historico(n, site, redes)
    ontem = [h for h in hist if h["dia"] < hoje and h.get("ig") is not None]
    if ontem and n.get("instagram"):
        n["instagram_ontem"] = ontem[-1]["ig"]
    n["hist"] = hist
    n.update(instagram_detalhe())
    n.update(facebook_detalhe())
    n.update(threads_detalhe())
    # estado dos botões do painel (Parte B): chaves do Automático e eventos realizados
    n["painel_config"] = ler("estado/painel/config.json", {})
    n["painel_eventos"] = ler("estado/painel/eventos.json", {})
    # canais sem ligação: o painel mostra "não ligado" em vez de número
    n["nao_ligados"] = ([] if n.get("linkedin") is not None else ["LinkedIn"]) + ["TikTok", "Site (visitas)", "App (downloads)"]
    if n.get("threads") is None:
        n["conectados_sem_numero"] = ["Threads"]
    return n


if __name__ == "__main__":
    import sys
    n = montar()
    if "--ver" in sys.argv:          # teste local: mostra o pacote e não grava nada
        print(json.dumps(n, ensure_ascii=False, indent=1)[:6000])
        raise SystemExit
    gravar(n)
    guardar_dia(n)
