"""TikTok do Áfricas Play (@africasplay) pela API oficial (app "Áfricas Play").

Como funciona:
- A "mesa de postagem" é a página https://aplicativo.africas.com.br/tiktok/ . Ela conversa com o
  Worker "tiktok-africas" do Cloudflare (cloudflare/tiktok.js), que guarda a autorização do TikTok,
  a fila de vídeos e faz a postagem direta (Content Posting API, Direct Post).
- O robô põe os vídeos na fila; a postagem segue as regras do TikTok (escolha de quem pode ver,
  comentários, dueto, costura, aviso de conteúdo de marca e confirmação de uso de música).
- Até a auditoria do TikTok, os posts só podem sair como privados (SELF_ONLY).

Segredos: ficam TRANCADOS em estado/tiktok-chave.json (mesma tranca do Threads, só o robô abre).
Nunca pedir chave ao Washington.

Ações (python tiktok.py <acao>):
- publicar-worker : publica/atualiza o Worker com os segredos do ambiente escolhido (sandbox ou producao)
- conferir        : mostra se a conta está conectada, o nome e as opções de privacidade
- enfileirar      : põe um vídeo na fila (env VIDEO=caminho.mp4, TITULO=legenda, ORIGEM=texto)
- fila            : lista a fila
- link            : mostra o endereço da mesa de postagem (sem a chave)
- enviar-link     : manda ao Washington, por e-mail, o link da mesa já com a chave de acesso
                    (a chave não passa pela conversa com o Claude)
- rodada          : (redes.yml, a cada 15 min) põe o Calendário Afro do dia, tenta de novo o que ficou na
                    fila e, a partir das 18h, manda UM alerta no celular se algum vídeo não conseguiu sair.

POSTAGEM AUTOMÁTICA (decisão do Washington, 16/12/2026: "se entra automático no YouTube e no Instagram,
entra também no TikTok"): todo vídeo da redação que sai no YouTube Shorts (Short de matéria, Radar,
campanhas, Calendário Afro) entra na fila e é publicado na hora como Público (comentários, dueto e
costura liberados, sem divulgação comercial), sem crédito do Claude. Vídeos antigos não entram.
Ciente do risco: o app foi auditado com a escolha feita pelo dono na mesa; o TikTok pode rever o acesso.
A mesa continua para conferir e para publicar à mão o que falhar ("Publicar todos").
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import uuid

import threads  # tranca (abrir) e leitura de JSON
import cloudflare_publicar as cf

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQ_CHAVE = os.path.join(PASTA, "estado", "tiktok-chave.json")
ARQ_CODIGO = os.path.join(PASTA, "cloudflare", "tiktok.js")
ARQ_CONFIG = os.path.join(PASTA, "tiktok-config.json")
NOME_WORKER = "tiktok-africas"
MESA = "https://aplicativo.africas.com.br/tiktok/"
DOMINIO_FOTOS = "tiktok-africas.africasplay.workers.dev"   # endereço /foto/ verificado no TikTok (URL prefix, 16/12/2026)


def log(msg):
    print(msg, flush=True)


def _dados():
    d = threads.ler_json(ARQ_CHAVE, {})
    if not d:
        raise SystemExit("Falta estado/tiktok-chave.json")
    return d


def _chave_painel():
    k = threads.abrir(_dados()["chave_painel"])
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{k}")
    return k


def _endereco():
    cfg = threads.ler_json(ARQ_CONFIG, {})
    return cfg.get("worker") or f"https://{NOME_WORKER}.africasplay.workers.dev"


def publicar_worker():
    d = _dados()
    amb = d.get("ambiente", "sandbox")
    cred = d[amb]
    if not cred.get("client_secret"):
        raise SystemExit(f"Falta o segredo do ambiente {amb}.")
    segredo = threads.abrir(cred["client_secret"])
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::add-mask::{segredo}")
    cid = cf.conta()
    ns = cf.namespace(cid)
    r2 = cf.balde(cid)
    meta = {"main_module": "tiktok.js", "compatibility_date": "2024-11-01",
            "bindings": [
                {"type": "kv_namespace", "name": "KV", "namespace_id": ns},
                {"type": "r2_bucket", "name": "R2", "bucket_name": r2},
                {"type": "plain_text", "name": "CLIENT_KEY", "text": cred["client_key"]},
                {"type": "secret_text", "name": "CLIENT_SECRET", "text": segredo},
                {"type": "secret_text", "name": "CHAVE", "text": _chave_painel()},
                {"type": "plain_text", "name": "FOTO_BASE", "text": f"https://{DOMINIO_FOTOS}/foto/"},
            ]}
    fronteira = "----africas" + uuid.uuid4().hex
    with open(ARQ_CODIGO, "rb") as f:
        codigo = f.read()
    partes = [
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode(),
        json.dumps(meta).encode(), b"\r\n",
        f"--{fronteira}\r\nContent-Disposition: form-data; name=\"tiktok.js\"; filename=\"tiktok.js\"\r\n"
        "Content-Type: application/javascript+module\r\n\r\n".encode(),
        codigo, f"\r\n--{fronteira}--\r\n".encode(),
    ]
    cf.api("PUT", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}", b"".join(partes),
           {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    sub = cf.subdominio(cid)
    cf.api("POST", f"/accounts/{cid}/workers/scripts/{NOME_WORKER}/subdomain", {"enabled": True})
    endereco = f"https://{NOME_WORKER}.{sub}.workers.dev"
    cfg = threads.ler_json(ARQ_CONFIG, {})
    cfg.update({"worker": endereco, "ambiente": amb})
    threads.gravar_json(ARQ_CONFIG, cfg)
    log(f"Worker publicado ({amb}): {endereco}")


def _api(caminho, metodo="GET", corpo=None, cab=None):
    h = {"X-Chave": _chave_painel(), "User-Agent": "robo-africas"}
    h.update(cab or {})
    if isinstance(corpo, dict):
        corpo = json.dumps(corpo).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(_endereco() + caminho, data=corpo, headers=h, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Worker respondeu {e.code}: {e.read()[:400]!r}")


def conferir():
    c = _api("/api/conta")
    if not c.get("conectado"):
        log("TikTok ainda NÃO conectado. Abrir a mesa de postagem e clicar em Conectar.")
        return c
    u = c.get("usuario", {})
    cr = c.get("criador", {})
    log(f"Conectado: {u.get('display_name')} · escopos {c.get('escopos')} · reautorizar até {c.get('renovar_ate')}")
    log(f"Quem pode ver (opções do TikTok): {cr.get('privacy_level_options')}")
    log(f"Duração máxima: {cr.get('max_video_post_duration_sec')} s")
    if c.get("erro_criador"):
        log(f"Aviso do TikTok: {c['erro_criador']}")
    return c


def _duracao(caminho):
    try:
        s = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", caminho],
                           capture_output=True, text=True, timeout=60).stdout.strip()
        return round(float(s))
    except Exception:
        return 0


def enfileirar(caminho, titulo, origem="", ident=None):
    with open(caminho, "rb") as f:
        video = f.read()
    fronteira = "----africas" + uuid.uuid4().hex
    campos = {"titulo": titulo, "origem": origem, "duracao": str(_duracao(caminho))}
    if ident:
        campos["id"] = ident
    partes = []
    for k, v in campos.items():
        partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n".encode(),
                   v.encode("utf-8"), b"\r\n"]
    partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"video.mp4\"\r\n"
               "Content-Type: video/mp4\r\n\r\n".encode(), video, f"\r\n--{fronteira}--\r\n".encode()]
    item = _api("/api/fila", "POST", b"".join(partes), {"Content-Type": f"multipart/form-data; boundary={fronteira}"})
    log(f"Na fila do TikTok: {item.get('id')} · {item.get('titulo', '')[:60]}")
    return item


def listar():
    for i in _api("/api/fila").get("itens", []):
        log(f"{i['id']} · {i.get('estado')} · {i.get('status_tiktok', '')} · {i.get('titulo', '')[:60]}")


def enviar_link():
    import envio_assessorias as ea
    link = MESA + "#k=" + _chave_painel()
    texto = ("Washington, este é o link da mesa de postagem do TikTok do Áfricas Play.\n\n"
             f"{link}\n\n"
             "Abra no computador, no Chrome (o mesmo em que o Claude trabalha). O link grava a chave de acesso "
             "no navegador; depois disso basta abrir aplicativo.africas.com.br/tiktok/.\n"
             "Não encaminhe este e-mail: quem tiver o link consegue publicar no TikTok do Áfricas.\n")
    smtp = ea.conectar()
    ea.enviar(smtp, ea.CONTA, "TikTok: link da mesa de postagem (não encaminhar)", texto)
    smtp.quit()
    log("Link enviado por e-mail.")


def na_fila(caminho, titulo, origem, ident):
    """Usado pelos outros robôs logo depois de publicar no YouTube/Instagram. Nunca derruba quem chamou."""
    try:
        if not caminho or not os.path.exists(caminho):
            log(f"TikTok: vídeo não encontrado para a fila ({ident}).")
            return None
        item = enfileirar(caminho, titulo, origem, ident)
        if item.get("repetido"):
            log(f"TikTok: {ident} já tinha entrado na fila antes.")
            return item
        return publicar_auto(item)
    except BaseException as erro:   # SystemExit do _api também
        log(f"TikTok: não entrou na fila ({ident}): {erro}")
        return None


def modo():
    """'rascunho' (padrão desde 16/12/2026: sem a auditoria do Direct Post, vai para a caixa do app do TikTok)
    ou 'direto' (depois da auditoria aprovada: publica sozinho como Público). Troca em tiktok-config.json."""
    return (threads.ler_json(ARQ_CONFIG, {}).get("modo") or "rascunho").strip()


def publicar_auto(item):
    """Publica como Público, conferindo antes as opções da conta (creator_info), como pede o TikTok.
    No modo rascunho, manda para a caixa de entrada do app do TikTok (Washington toca em Publicar)."""
    if modo() == "rascunho":
        try:
            r = _api("/api/publicar", "POST", {"id": item["id"], "titulo": item.get("titulo", ""),
                                               "descricao": item.get("descricao", ""), "modo": "rascunho"})
            log(f"TikTok: RASCUNHO enviado para o app {item['id']} · {(item.get('titulo') or '')[:60]}")
            return r
        except BaseException as erro:
            log(f"TikTok: {item.get('id')} não foi como rascunho agora ({erro}); fica na fila.")
            return item
    try:
        c = _api("/api/conta")
        cr = c.get("criador") or {}
        if not c.get("conectado") or c.get("erro_criador"):
            log(f"TikTok: conta indisponível agora ({c.get('erro_criador') or 'não conectada'}); {item['id']} fica na fila.")
            return item
        if "PUBLIC_TO_EVERYONE" not in (cr.get("privacy_level_options") or []):
            log(f"TikTok: a conta não oferece Público agora; {item['id']} fica na fila.")
            return item
        maximo = cr.get("max_video_post_duration_sec") or 0
        if maximo and item.get("duracao", 0) > maximo:
            log(f"TikTok: {item['id']} tem {item.get('duracao')} s (máximo {maximo} s); fica na fila.")
            return item
        r = _api("/api/publicar", "POST", {
            "id": item["id"], "titulo": item.get("titulo", ""), "privacy_level": "PUBLIC_TO_EVERYONE",
            "disable_comment": bool(cr.get("comment_disabled")), "disable_duet": bool(cr.get("duet_disabled")),
            "disable_stitch": bool(cr.get("stitch_disabled")),
            "brand_organic_toggle": False, "brand_content_toggle": False})
        log(f"TikTok: PUBLICADO (enviado) {item['id']} · {(item.get('titulo') or '')[:60]}")
        return r
    except BaseException as erro:
        log(f"TikTok: {item.get('id')} não saiu agora ({erro}); fica na fila para a próxima rodada.")
        return item


def legenda(titulo, extra=""):
    tags = "#ÁfricasPlay #NotíciasPretas"
    return "\n\n".join(x for x in [titulo.strip(), extra.strip(), tags] if x)[:2200]


def _agora_sp():
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone.utc) - timedelta(hours=3)


def colher_calendario():
    """Põe na fila o episódio do Calendário Afro do dia (só aprovados; a fila ignora repetidos)."""
    import glob
    import midia
    hoje = _agora_sp()
    for rot in glob.glob(os.path.join(PASTA, "calendario", hoje.strftime("%Y-%m"), hoje.strftime("%d") + "-*", "roteiro.json")):
        r = threads.ler_json(rot, {})
        if str(r.get("aprovado")).lower() != "true" or r.get("dia") != hoje.strftime("%Y-%m-%d"):
            continue
        slug = os.path.basename(os.path.dirname(rot)).split("-", 1)[1]
        base = f"aprovados/calendario-afro/{r['dia']}-{slug}"
        try:   # só vai ao TikTok o episódio que já saiu no YouTube (tem youtube.txt)
            midia.arquivo(base + "/youtube.txt")
        except Exception:
            log(f"TikTok: Calendário Afro {slug} ainda não está no YouTube; não vai ao TikTok.")
            continue
        rel = f"{base}/{slug}-vertical-shorts.mp4"
        try:
            caminho = midia.arquivo(rel)
        except Exception as erro:
            log(f"TikTok: Calendário Afro {slug} sem vídeo no depósito ({erro}).")
            continue
        na_fila(caminho, legenda(r.get("episodio", ""), (r.get("fato_principal") or "") + ".\n#CalendárioAfro #HistóriaNegra"),
                "Calendário Afro", f"cal-{r['dia']}-{slug}")


def dominio():
    """Liga o Worker no endereço tiktok.africas.com.br (domínio próprio na Cloudflare), para o TikTok buscar as fotos."""
    cid = cf.conta()
    zonas = cf.api("GET", "/zones?name=africas.com.br").get("result") or []
    if not zonas:
        raise SystemExit("O token da Cloudflare não enxerga a zona africas.com.br.")
    r = cf.api("PUT", f"/accounts/{cid}/workers/domains", {
        "environment": "production", "hostname": DOMINIO_FOTOS, "service": NOME_WORKER, "zone_id": zonas[0]["id"]})
    log(f"Domínio ligado ao Worker: {(r.get('result') or {}).get('hostname')} -> {NOME_WORKER}")


# ------------------------------------------------ matérias como post de fotos (16/12/2026, opção A do Washington)
# Automático como os vídeos: até 5 matérias por dia, com pelo menos 90 min entre uma e outra
# (breaking passa na frente do intervalo, mas não do limite do dia). Cota do TikTok por conta.
ARQ_MATERIAS = os.path.join(PASTA, "estado", "tiktok-materias.json")
MATERIAS_DIA = 5
INTERVALO_MIN = 90


def _registro_materias():
    hoje = _agora_sp().strftime("%Y-%m-%d")
    r = threads.ler_json(ARQ_MATERIAS, {})
    if r.get("dia") != hoje:
        r = {"dia": hoje, "materias": []}
    return r


def enfileirar_fotos(fotos, titulo, descricao, origem, ident):
    fronteira = "----africas" + uuid.uuid4().hex
    partes = []
    for k, v in {"id": ident, "titulo": titulo, "descricao": descricao, "origem": origem}.items():
        partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n".encode(),
                   v.encode("utf-8"), b"\r\n"]
    for n, foto in enumerate(fotos[:35]):
        partes += [f"--{fronteira}\r\nContent-Disposition: form-data; name=\"foto{n}\"; filename=\"{n}.jpg\"\r\n"
                   "Content-Type: image/jpeg\r\n\r\n".encode(), foto, b"\r\n"]
    partes.append(f"--{fronteira}--\r\n".encode())
    return _api("/api/fila", "POST", b"".join(partes), {"Content-Type": f"multipart/form-data; boundary={fronteira}"})


def publicar_materia(item, fotos):
    """Chamado pelo robô das redes depois do carrossel/foto única. fotos = lista de bytes JPEG. Nunca derruba quem chamou."""
    try:
        from datetime import datetime
        reg = _registro_materias()
        if len(reg["materias"]) >= MATERIAS_DIA:
            log(f"  TikTok (matéria): limite do dia atingido ({MATERIAS_DIA}); fica de fora.")
            return None
        breaking = item.get("prioridade") == "breaking" or item.get("breaking")
        if reg["materias"] and not breaking:
            ultima = datetime.fromisoformat(reg["materias"][-1]["em"])
            if (_agora_sp().replace(tzinfo=None) - ultima).total_seconds() < INTERVALO_MIN * 60:
                log("  TikTok (matéria): menos de 90 min desde a última; fica de fora.")
                return None
        titulo = (item.get("titulo") or "").strip()
        resumo = (item.get("resumo") or "").strip()
        descricao = "\n\n".join(x for x in [titulo, resumo[:600],
                                             "Matéria completa no app Áfricas Play e no site africas.com.br (link na bio).",
                                             "#ÁfricasPlay #NotíciasPretas"] if x)
        import hashlib
        ident = "mat-" + hashlib.sha1((item.get("link") or titulo).encode()).hexdigest()[:12]
        fila_item = enfileirar_fotos(fotos, titulo[:90], descricao, "Matéria (carrossel)", ident)
        if fila_item.get("repetido"):
            log("  TikTok (matéria): já tinha entrado antes.")
            return None
        reg["materias"].append({"titulo": titulo, "id": ident, "em": _agora_sp().replace(tzinfo=None).isoformat()})
        threads.gravar_json(ARQ_MATERIAS, reg)
        return publicar_auto(fila_item)
    except BaseException as erro:
        log(f"  TikTok (matéria): não entrou ({erro})")
        return None


ARQ_AVISO = os.path.join(PASTA, "estado", "tiktok-aviso.json")
INICIO_AUTO = "2026-12-16T13:00"
PREFIXOS_AUTO = ("short-", "radar-", "camp-", "cal-", "mat-")


def avisar(itens=None):
    """A partir das 18h, UM alerta no celular por dia só se algum vídeo não conseguiu sair (ficou na fila)."""
    agora = _agora_sp()
    hoje = agora.strftime("%Y-%m-%d")
    estado = threads.ler_json(ARQ_AVISO, {})
    if agora.hour < 18 or estado.get("dia") == hoje:
        return
    if itens is None:
        itens = _api("/api/fila").get("itens", [])
    parados = [i for i in itens if i.get("estado") in ("na_fila", "falhou")
               and (i.get("criado") or "")[:10] == hoje and i["id"].startswith(PREFIXOS_AUTO)]
    if not parados:
        return
    sys.path.insert(0, os.path.join(PASTA, "ferramentas"))
    import alerta_celular as AL   # alerta no celular (Google Agenda), sem crédito; só o urgente
    lista = "\n".join("- " + (i.get("titulo") or "").split("\n")[0][:90] + (f" ({i.get('motivo')})" if i.get("motivo") else "")
                      for i in parados[:20])
    AL.alerta(f"tiktok-{hoje}", f"TikTok: {len(parados)} vídeo(s) não saíram",
              f"{len(parados)} vídeo(s) de hoje não conseguiram sair sozinhos no TikTok:\n{lista}\n"
              "O robô continua tentando. Eles também estão na mesa: " + MESA)
    with open(ARQ_AVISO, "w", encoding="utf-8") as f:
        json.dump({"dia": hoje, "parados": len(parados)}, f)
    log(f"TikTok: aviso enviado ({len(parados)} parados).")


def tentar_de_novo(limite=3):
    """Vídeos que ficaram na fila (conta fora do ar, erro passageiro): tenta publicar de novo."""
    itens = _api("/api/fila").get("itens", [])
    for item in [i for i in itens if i.get("estado") == "enviado"][:10]:   # atualiza a situação no TikTok
        try:
            _api("/api/status/" + item["id"])
        except BaseException:
            pass
    # Só os vídeos novos da fila automática (nada antigo nem de teste volta a sair).
    novos = [i for i in itens if i.get("estado") == "na_fila" and (i.get("criado") or "") >= INICIO_AUTO
             and i["id"].startswith(PREFIXOS_AUTO)]
    for item in novos[:limite]:
        publicar_auto(item)
    return None if novos else itens   # se publicou algo agora, o aviso relê a fila


def rodada():
    try:
        colher_calendario()
    except Exception as erro:
        log(f"TikTok: Calendário Afro falhou: {erro}")
    itens = None   # 22/12/2026: uma só listagem da fila por rodada (economia do KV grátis)
    try:
        itens = tentar_de_novo()
    except BaseException as erro:
        log(f"TikTok: nova tentativa falhou: {erro}")
    try:
        avisar(itens)
    except BaseException as erro:
        log(f"TikTok: aviso falhou: {erro}")


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    if acao == "publicar-worker":
        publicar_worker()
    elif acao == "enfileirar":
        enfileirar(os.environ["VIDEO"], os.environ.get("TITULO", ""), os.environ.get("ORIGEM", ""))
    elif acao == "fila":
        listar()
    elif acao == "enviar-link":
        enviar_link()
    elif acao == "rodada":
        rodada()
    elif acao == "dominio":
        dominio()
    elif acao == "link":
        log(MESA)
    else:
        conferir()
