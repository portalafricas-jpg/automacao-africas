"""Atualiza na App Store (pt-BR) o subtítulo e as Novidades da versão 71.0.0, e confere a leitura."""
import os, time, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
VERSAO = "71.0.1"
SUBTITULO = "Notícias de Araraquara"
NOVIDADES = ("Notícias da cidade, esporte da Ferroviária e Guerreiras Grenás, agenda cultural, cinema, "
             "previsão do tempo, Câmara e Prefeitura, com alertas na hora. Escolha os assuntos em "
             "Monte seu app. Novo ícone e ajustes gerais.")
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


def pedir(m, c, corpo=None):
    r = requests.request(m, A + c, headers=H, json=corpo, timeout=120)
    if r.status_code >= 300:
        print("ERRO", m, c, r.status_code, r.text[:800].replace("\n", " "))
        sys.exit(1)
    return r.json() if r.text else {}


vs = pedir("GET", f"/apps/{APP}/appStoreVersions?limit=5")["data"]
vid = next(x["id"] for x in vs if x["attributes"]["versionString"] == VERSAO)
loc = next(x for x in pedir("GET", f"/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]
           if x["attributes"]["locale"] == "pt-BR")
info = pedir("GET", f"/apps/{APP}/appInfos")["data"][0]
iloc = next(x for x in pedir("GET", f"/appInfos/{info['id']}/appInfoLocalizations")["data"]
            if x["attributes"]["locale"] == "pt-BR")
r0 = requests.patch(A + f"/appInfoLocalizations/{iloc['id']}", headers=H, timeout=120,
                    json={"data": {"type": "appInfoLocalizations", "id": iloc["id"], "attributes": {"subtitle": SUBTITULO}}})
print("Subtítulo:", "gravado" if r0.status_code < 300 else f"NÃO gravado, Apple respondeu {r0.status_code}: {r0.text[:300]}".replace("\n", " "))

r = requests.patch(A + f"/appStoreVersionLocalizations/{loc['id']}", headers=H, timeout=120,
                   json={"data": {"type": "appStoreVersionLocalizations", "id": loc["id"], "attributes": {"whatsNew": NOVIDADES}}})
print("Novidades:", "gravadas" if r.status_code < 300 else f"NÃO gravadas, Apple respondeu {r.status_code}: {r.text[:300]}".replace("\n", " "))
print("CONFERÊNCIA")
print("whatsNew:", pedir("GET", f"/appStoreVersionLocalizations/{loc['id']}")["data"]["attributes"]["whatsNew"])
print("subtitle:", pedir("GET", f"/appInfoLocalizations/{iloc['id']}")["data"]["attributes"]["subtitle"])
