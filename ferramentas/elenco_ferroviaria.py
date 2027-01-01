# Baixa as fotos dos perfis de jogadores (Ferroviária e Guerreiras Grenás) e confere o nome na página.
import json, re, os, urllib.request, urllib.parse, unicodedata
BASE = "biblioteca/ferroviaria"
ARQ = f"{BASE}/jogadores.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; automacao-africas)"}

def get(url):
    url = urllib.parse.quote(url, safe=":/?=&%#@+,;")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def foto_do_perfil(html):
    m = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    cands = [m.group(1)] if m else []
    cands += re.findall(r'<img[^>]+src="([^"]+\.(?:jpg|jpeg|png|webp))"', html, re.I)
    for c in cands:
        if "logo" in c.lower() or "MEDIA" in c:
            continue
        return c
    return None

def main():
    os.makedirs(f"{BASE}/fotos", exist_ok=True)
    doc = json.load(open(ARQ, encoding="utf-8"))
    baixadas = conferidas = 0
    for it in doc["itens"]:
        if it.get("foto") or not it.get("perfil"):
            continue
        try:
            html = get(it["perfil"]).decode("utf-8", "ignore")
        except Exception as e:
            it["status"] = f"pendente: perfil não abriu ({e})"
            continue
        url = foto_do_perfil(html)
        if not url:
            it["status"] = "pendente: perfil sem foto"
            continue
        ext = os.path.splitext(url.split("?")[0])[1].lower() or ".jpg"
        caminho = f"{BASE}/fotos/{slug(it['nome'])}-{slug(it['time'])}{ext}"
        try:
            open(caminho, "wb").write(get(url))
        except Exception as e:
            it["status"] = f"pendente: foto não baixou ({e})"
            continue
        nome_ok = sem_acento(it["nome"]) in sem_acento(html)
        it["foto"] = caminho
        it["foto_origem"] = url
        it["status"] = "conferido (nome na página)" if nome_ok else "baixada, nome não confere na página: revisar"
        baixadas += 1
        conferidas += int(nome_ok)
    json.dump(doc, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    import collections
    print(collections.Counter(i["status"][:50] for i in doc["itens"]))
    print(f"Fotos baixadas: {baixadas} | conferidas pelo nome: {conferidas}")

if __name__ == "__main__":
    main()
