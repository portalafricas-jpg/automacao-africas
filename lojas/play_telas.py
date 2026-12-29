"""Troca só as capturas da ficha pt-BR na Google Play (celular e tablet). Não mexe em versão, faixa nem build.
Usa a conta de serviço (PLAY_SA) e o pacote do app (PKG)."""
import os, json, time, glob, re, requests, jwt

PKG = os.environ["PKG"]
SA = json.loads(os.environ["PLAY_SA"])
BASE = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PKG}"
UP = f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PKG}"
PASTA = "lojas/ficha/android-do-modelo"
IDIOMA = "pt-BR"

agora = int(time.time())
af = jwt.encode({"iss": SA["client_email"], "scope": "https://www.googleapis.com/auth/androidpublisher",
                 "aud": "https://oauth2.googleapis.com/token", "iat": agora, "exp": agora + 3000},
                SA["private_key"], algorithm="RS256")
tk = requests.post("https://oauth2.googleapis.com/token",
                   data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": af}, timeout=60)
tk.raise_for_status()
H = {"Authorization": "Bearer " + tk.json()["access_token"]}


def ordem(p):
    return int(re.search(r"(\d+)_", os.path.basename(p)).group(1))


def pedir(m, url, corpo=None, dados=None, tipo=None):
    h = dict(H)
    if tipo:
        h["Content-Type"] = tipo
    r = requests.request(m, url, headers=h, json=corpo, data=dados, timeout=600)
    if r.status_code >= 300:
        raise SystemExit(f"ERRO {m} {url}: {r.status_code} {r.text[:400]}")
    return r.json() if r.text else {}


edit = pedir("POST", f"{BASE}/edits")["id"]
print("edicao", edit)

# (tipo de captura na Play, pasta)
conjuntos = [
    ("phoneScreenshots", sorted(glob.glob(f"{PASTA}/celular/*.png"), key=ordem)),
    ("tenInchScreenshots", sorted(glob.glob(f"{PASTA}/tablet/*.png"), key=ordem)),
]
for tipo, arquivos in conjuntos:
    pedir("DELETE", f"{BASE}/edits/{edit}/listings/{IDIOMA}/{tipo}")
    for f in arquivos:
        pedir("POST", f"{UP}/edits/{edit}/listings/{IDIOMA}/{tipo}?uploadType=media",
              dados=open(f, "rb").read(), tipo="image/png")
        print("enviada", tipo, os.path.basename(f))

pedir("POST", f"{BASE}/edits/{edit}:commit")
print("CAPTURAS ATUALIZADAS NA FICHA (sem publicar versão)")
