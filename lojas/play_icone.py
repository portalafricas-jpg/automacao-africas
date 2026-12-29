"""Troca só o ícone 512 da ficha pt-BR na Google Play. Não mexe em versão, telas, faixa nem build.
Usa a conta de serviço (PLAY_SA) e o pacote do app (PKG)."""
import os, json, time, requests, jwt

PKG = os.environ["PKG"]
SA = json.loads(os.environ["PLAY_SA"])
BASE = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PKG}"
UP = f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PKG}"
ICONE = "lojas/ficha/play/previa/icone-512-vermelho-branco.png"
IDIOMA = "pt-BR"

agora = int(time.time())
af = jwt.encode({"iss": SA["client_email"], "scope": "https://www.googleapis.com/auth/androidpublisher",
                 "aud": "https://oauth2.googleapis.com/token", "iat": agora, "exp": agora + 3000},
                SA["private_key"], algorithm="RS256")
tk = requests.post("https://oauth2.googleapis.com/token",
                   data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": af}, timeout=60)
tk.raise_for_status()
H = {"Authorization": "Bearer " + tk.json()["access_token"]}


def pedir(m, url, dados=None, tipo=None):
    h = dict(H)
    if tipo:
        h["Content-Type"] = tipo
    r = requests.request(m, url, headers=h, data=dados, timeout=600)
    if r.status_code >= 300:
        raise SystemExit(f"ERRO {m} {url}: {r.status_code} {r.text[:400]}")
    return r.json() if r.text else {}


edit = pedir("POST", f"{BASE}/edits")["id"]
print("edicao", edit)
pedir("DELETE", f"{BASE}/edits/{edit}/listings/{IDIOMA}/icon")
pedir("POST", f"{UP}/edits/{edit}/listings/{IDIOMA}/icon?uploadType=media",
      dados=open(ICONE, "rb").read(), tipo="image/png")
print("enviado icon", os.path.basename(ICONE))
pedir("POST", f"{BASE}/edits/{edit}:commit")
print("ICONE ATUALIZADO NA FICHA (sem publicar versão)")
