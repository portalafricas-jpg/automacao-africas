"""Araraquara News: grava fotos das matérias na pasta "Biblioteca Araraquara News" do Drive (autorização só para
as pastas que o robô criou). A chave fica no cofre da Cloudflare (segredos-robo / drive-araraquara)."""
import json, os, re, sys, urllib.parse, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
ARQ = os.path.join(AQUI, "estado", "drive.json")
_TOKEN = {}


def _token():
    if _TOKEN.get("t"):
        return _TOKEN["t"]
    import cloudflare_publicar as cf
    cid = cf.conta()
    ns = next(n["id"] for n in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"] if n["title"] == "segredos-robo")
    seg = json.loads(cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/drive-araraquara", cru=True))
    dados = urllib.parse.urlencode({"refresh_token": seg["refresh_token"], "client_id": os.environ["YT_CLIENT_ID"].strip(),
                                    "client_secret": os.environ["YT_CLIENT_SECRET"].strip(), "grant_type": "refresh_token"}).encode()
    _TOKEN["t"] = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=dados, timeout=30))["access_token"]
    return _TOKEN["t"]


def _api(metodo, url, corpo=None, bruto=None, tipo="application/json"):
    req = urllib.request.Request(url, data=bruto if bruto is not None else (json.dumps(corpo).encode() if corpo else None),
                                 method=metodo, headers={"Authorization": f"Bearer {_token()}", "Content-Type": tipo})
    return json.load(urllib.request.urlopen(req, timeout=60))


def pasta_do_tema(tema):
    estado = json.load(open(ARQ))
    pastas = estado.setdefault("pastas", {})
    if tema not in pastas:
        p = _api("POST", "https://www.googleapis.com/drive/v3/files",
                 {"name": tema.capitalize(), "mimeType": "application/vnd.google-apps.folder", "parents": [estado["biblioteca_drive"]]})
        pastas[tema] = p["id"]
        json.dump(estado, open(ARQ, "w"), indent=1)
    return pastas[tema]


def gravar_foto(url_foto, tema, nome):
    """Baixa a foto e grava no Drive, na subpasta do tema. Devolve o id do arquivo."""
    req = urllib.request.Request(url_foto, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        conteudo, tipo = r.read(), r.headers.get("content-type", "image/jpeg").split(";")[0]
    if not tipo.startswith("image") or len(conteudo) < 5000:
        return None
    ext = {"image/png": "png", "image/webp": "webp"}.get(tipo, "jpg")
    meta = {"name": f"{nome[:90]}.{ext}", "parents": [pasta_do_tema(tema)]}
    limite = "----an" + os.urandom(6).hex()
    corpo = (f"--{limite}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n"
             f"--{limite}\r\nContent-Type: {tipo}\r\n\r\n").encode() + conteudo + f"\r\n--{limite}--".encode()
    f = _api("POST", "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart", bruto=corpo,
             tipo=f"multipart/related; boundary={limite}")
    return f["id"]


def pastas_biblioteca():
    try:
        return json.load(open(ARQ)).get("pastas", {})
    except Exception:
        return {}
