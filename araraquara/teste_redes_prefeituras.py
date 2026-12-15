"""Teste só de leitura (pedido do Washington em 15/12/2026): o robô consegue ler e baixar
matérias (texto, fotos, vídeos) do Facebook e do Instagram das Prefeituras?
Não publica nada. Baixa 1 post de cada perfil e guarda como artefato do GitHub."""
import json, os, re, urllib.parse, urllib.request, urllib.error

TOKEN = os.environ.get("META_USER_TOKEN", "")
IG = os.environ.get("IG_USER_ID", "")
V = "v21.0"
SAIDA = "saida_teste"
os.makedirs(SAIDA, exist_ok=True)
rel = []

def p(*a):
    s = " ".join(str(x) for x in a); print(s); rel.append(s)

def graph(caminho, campos):
    url = f"https://graph.facebook.com/{V}/{caminho}?fields={urllib.parse.quote(campos)}&access_token={urllib.parse.quote(TOKEN)}"
    try:
        return json.loads(urllib.request.urlopen(url, timeout=60).read()), None
    except urllib.error.HTTPError as e:
        try: return None, json.loads(e.read()).get("error", {}).get("message", str(e))[:250]
        except Exception: return None, str(e)[:250]
    except Exception as e:
        return None, str(e)[:250]

def baixar(url, nome):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        dados = urllib.request.urlopen(req, timeout=90).read()
        with open(os.path.join(SAIDA, nome), "wb") as f: f.write(dados)
        return f"baixado {nome} ({len(dados)//1024} KB)"
    except Exception as e:
        return f"FALHOU baixar {nome}: {str(e)[:120]}"

# 1) Link do Facebook enviado pelo Washington: descobrir para onde aponta
link = "https://www.facebook.com/share/1A3suJCT9E/?mibextid=wwXIfr"
pagina_link = None
try:
    class SemSeguir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    op = urllib.request.build_opener(SemSeguir)
    req = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"})
    try:
        op.open(req, timeout=30); destino = None
    except urllib.error.HTTPError as e:
        destino = e.headers.get("Location")
    p("Link do Facebook enviado aponta para:", destino)
    if destino:
        m = re.search(r"facebook\.com/(?:profile\.php\?id=(\d+)|([A-Za-z0-9.\-]+))", destino)
        if m: pagina_link = m.group(1) or m.group(2)
except Exception as e:
    p("Não consegui abrir o link do Facebook:", e)

paginas_fb = [x for x in [pagina_link, "prefeituramatao"] if x and x not in ("login", "share")]

# 2) Facebook: ler o último post de cada página
p("\n=== FACEBOOK ===")
ig_achados = {}
for pg in paginas_fb:
    d, erro = graph(pg, "id,name,instagram_business_account{username},posts.limit(1){message,full_picture,permalink_url,created_time}")
    if erro:
        p(f"[{pg}] NÃO deu para ler: {erro}")
        d2, erro2 = graph(pg, "id,name")
        p(f"[{pg}] só nome e id: {d2 or erro2}")
        continue
    p(f"[{pg}] {d.get('name')} (id {d.get('id')})")
    iga = (d.get("instagram_business_account") or {}).get("username")
    if iga: ig_achados[iga] = d.get("name"); p(f"   Instagram ligado: @{iga}")
    for post in (d.get("posts") or {}).get("data", []):
        p("   post:", post.get("created_time"), post.get("permalink_url"))
        p("   texto:", (post.get("message") or "")[:300].replace("\n", " "))
        if post.get("full_picture"): p("  ", baixar(post["full_picture"], f"fb_{pg}.jpg"))

# 3) Instagram (consulta oficial business_discovery)
p("\n=== INSTAGRAM ===")
candidatos = list(ig_achados) + ["prefeituradematao", "prefeituradeararaquara", "prefeitura_araraquara", "prefeituraararaquara"]
vistos = set()
for u in candidatos:
    if u in vistos: continue
    vistos.add(u)
    campos = f"business_discovery.username({u}){{username,name,followers_count,media.limit(1){{caption,media_type,media_url,permalink,timestamp,children{{media_type,media_url}}}}}}"
    d, erro = graph(IG, campos)
    if erro:
        p(f"[@{u}] não deu: {erro}"); continue
    b = d.get("business_discovery", {})
    p(f"[@{u}] {b.get('name')} — perfil comercial, {b.get('followers_count')} seguidores")
    for m in (b.get("media") or {}).get("data", []):
        p("   post:", m.get("timestamp"), m.get("media_type"), m.get("permalink"))
        p("   legenda:", (m.get("caption") or "")[:400].replace("\n", " "))
        itens = (m.get("children") or {}).get("data") or [m]
        for i, it in enumerate(itens):
            if it.get("media_url"):
                ext = "mp4" if it.get("media_type") == "VIDEO" else "jpg"
                p("  ", baixar(it["media_url"], f"ig_{u}_{i+1}.{ext}"))
            else:
                p(f"   item {i+1}: sem endereço de mídia ({it.get('media_type')})")

with open(os.path.join(SAIDA, "relatorio.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(rel))
