"""Envio de vídeos ao canal AfricasPlay no YouTube (API oficial, upload resumível).

Atenção: enquanto o Google não aprovar a auditoria do projeto "Robô Áfricas", todo vídeo
enviado pela API fica PRIVADO automaticamente, mesmo pedindo "public". Depois da aprovação,
o mesmo código passa a publicar aberto, sem mudar nada aqui.
"""
import os, json, time, requests

PRIVACIDADE = "public"   # o Google força "private" até a auditoria ser aprovada
CATEGORIA = "25"          # Notícias e política
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos"


# ---- Links oficiais do Áfricas Play (um lugar só: ao abrir uma rede nova, como LinkedIn, acrescentar aqui) ----
APP_GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=br.com.app.gpu2633271.gpuc8cfd42c63ec76c640904e227254c57c&hl=pt_BR&gl=US&pli=1"
APP_STORE = "https://apps.apple.com/br/app/%C3%A1fricas-play/id6448585492"
PORTAL = "https://www.africas.com.br"
REDES = [("Instagram", "https://www.instagram.com/africasplay"),
         ("Facebook", "https://www.facebook.com/africasplay"),
         ("TikTok", "https://www.tiktok.com/@africasplay"),
         ("X", "https://x.com/AfricasPlay")]


def bloco_links(chamada="🔔 Inscreva-se no canal e ative o sininho."):
    redes = "\n".join(f"{nome}: {url}" for nome, url in REDES)
    return (f"📲 Baixe o app Áfricas Play:\nGoogle Play: {APP_GOOGLE_PLAY}\nApp Store: {APP_STORE}\n\n"
            f"🌐 Portal: {PORTAL}\n{chamada}\n\n📱 Siga o Áfricas Play:\n{redes}")


def configurado():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"YouTube: não consegui renovar o acesso ({r.status_code}: {r.text[:200]})")
    return r.json()["access_token"]


def ja_enviado(titulo, horas=3, acesso=None):
    """Procura no próprio canal um vídeo com o mesmo título enviado nas últimas horas (29/11/2026).
    Evita vídeo em dobro quando duas rodadas leem o registro antes de ele ser gravado. Devolve o id ou ""."""
    try:
        acesso = acesso or token()
        H = {"Authorization": f"Bearer {acesso}"}
        c = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H,
                         params={"part": "contentDetails", "mine": "true"}, timeout=30).json()
        envios = c["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        r = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H,
                         params={"part": "snippet", "playlistId": envios, "maxResults": 10}, timeout=30).json()
        from datetime import datetime, timezone, timedelta
        limite = datetime.now(timezone.utc) - timedelta(hours=horas)
        alvo = titulo[:100].strip().lower()
        for it in r.get("items", []):
            sn = it.get("snippet", {})
            quando = datetime.fromisoformat(sn.get("publishedAt", "1970-01-01T00:00:00Z").replace("Z", "+00:00"))
            if quando >= limite and sn.get("title", "").strip().lower() == alvo:
                return sn.get("resourceId", {}).get("videoId", "")
    except Exception as e:
        print(f"YouTube: não consegui conferir envios recentes ({e}); sigo com o envio.")
    return ""


def enviar_video(caminho, titulo, descricao, tags=(), privacidade=PRIVACIDADE, publicar_em=None):
    """Envia o arquivo e devolve (id do vídeo, privacidade final).
    publicar_em: data e hora (ex.: "2026-12-06T09:00:00-03:00") para o vídeo ficar privado e virar
    público sozinho nesse horário (agendamento do YouTube; ninguém precisa lembrar de liberar).
    Se um vídeo com o mesmo título subiu nas últimas 3 horas, não envia de novo: devolve (id, "ja_enviado")."""
    acesso = token()
    existente = ja_enviado(titulo, acesso=acesso)
    if existente:
        print(f"YouTube: vídeo com o mesmo título já enviado ({existente}); não envio em dobro.")
        return existente, "ja_enviado"
    meta = {"snippet": {"title": titulo[:100], "description": descricao[:4900], "tags": list(tags)[:15],
                        "categoryId": CATEGORIA, "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
            "status": {"privacyStatus": privacidade, "selfDeclaredMadeForKids": False, "embeddable": True}}
    if publicar_em:
        from datetime import datetime, timezone
        quando = datetime.fromisoformat(str(publicar_em))
        if quando.tzinfo is None:
            raise ValueError("publicar_em precisa do fuso, ex.: 2026-12-06T09:00:00-03:00")
        meta["status"]["privacyStatus"] = "private"
        meta["status"]["publishAt"] = quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    tamanho = os.path.getsize(caminho)
    ini = requests.post(UPLOAD, params={"uploadType": "resumable", "part": "snippet,status"},
                        headers={"Authorization": f"Bearer {acesso}", "Content-Type": "application/json; charset=UTF-8",
                                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tamanho)},
                        data=json.dumps(meta), timeout=60)
    if ini.status_code != 200 or "Location" not in ini.headers:
        raise RuntimeError(f"YouTube: o início do envio falhou ({ini.status_code}: {ini.text[:300]})")
    destino = ini.headers["Location"]
    for tentativa in range(3):
        with open(caminho, "rb") as f:
            r = requests.put(destino, data=f, headers={"Authorization": f"Bearer {acesso}", "Content-Type": "video/mp4",
                                                         "Content-Length": str(tamanho)}, timeout=600)
        if r.status_code in (200, 201):
            v = r.json()
            return v["id"], v.get("status", {}).get("privacyStatus", "")
        if r.status_code < 500:
            break
        time.sleep(10 * (tentativa + 1))
    raise RuntimeError(f"YouTube: o envio do arquivo falhou ({r.status_code}: {r.text[:300]})")


def id_playlist(nome):
    """Procura no canal a playlist cujo título contém o nome (ex.: "Radar" acha "📡 Radar")."""
    acesso = token()
    tok = None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if tok:
            p["pageToken"] = tok
        r = requests.get("https://www.googleapis.com/youtube/v3/playlists", headers={"Authorization": f"Bearer {acesso}"},
                         params=p, timeout=30)
        if r.status_code != 200:
            raise RuntimeError(f"YouTube: não consegui listar as playlists ({r.status_code}: {r.text[:200]})")
        d = r.json()
        for pl in d.get("items", []):
            if nome.lower() in pl["snippet"]["title"].lower():
                return pl["id"]
        tok = d.get("nextPageToken")
        if not tok:
            return None


def tirar_das_playlists(video_id):
    """Tira o vídeo de todas as playlists do canal (vídeo privado aparece cinza, sem imagem, na playlist pública)."""
    acesso = token()
    H = {"Authorization": f"Bearer {acesso}"}
    tiradas, tok = [], None
    while True:
        p = {"part": "snippet", "mine": "true", "maxResults": 50}
        if tok:
            p["pageToken"] = tok
        d = requests.get("https://www.googleapis.com/youtube/v3/playlists", headers=H, params=p, timeout=30).json()
        for pl in d.get("items", []):
            itens = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H, timeout=30,
                                 params={"part": "id", "playlistId": pl["id"], "videoId": video_id}).json()
            for it in itens.get("items", []):
                r = requests.delete("https://www.googleapis.com/youtube/v3/playlistItems", headers=H,
                                    params={"id": it["id"]}, timeout=30)
                if r.status_code in (200, 204):
                    tiradas.append(pl["snippet"]["title"])
        tok = d.get("nextPageToken")
        if not tok:
            return tiradas


NO_TOPO = ("expo", "afro cubo", "radar")  # vídeo novo entra em cima


def adicionar_na_playlist(video_id, nome="Radar"):
    """Coloca o vídeo na playlist indicada (a ordem segue a configuração da playlist). Devolve True se deu certo."""
    pl = id_playlist(nome)
    if not pl:
        raise RuntimeError(f"YouTube: playlist com '{nome}' no título não encontrada")
    corpo = {"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
    # Radar e playlists de evento: o vídeo novo entra em cima (mais recente primeiro).
    if any(p in nome.lower() for p in NO_TOPO):
        corpo["snippet"]["position"] = 0
    r = requests.post("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "snippet"},
                      headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
                      data=json.dumps(corpo), timeout=30)
    if r.status_code >= 400 and "position" in corpo["snippet"]:
        corpo["snippet"].pop("position")
        r = requests.post("https://www.googleapis.com/youtube/v3/playlistItems", params={"part": "snippet"},
                          headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
                          data=json.dumps(corpo), timeout=30)
    if r.status_code not in (200, 201):
        raise RuntimeError(f"YouTube: não consegui pôr na playlist ({r.status_code}: {r.text[:200]})")
    return True
