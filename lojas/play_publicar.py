"""Sobe o build Android (.aab) e a ficha pt-BR para a Google Play e manda para a produção.

Usa a conta de serviço (PLAY_SA) e o pacote do app. Não publica nada se qualquer etapa falhar.
"""
import os, sys, json, time, requests, jwt

PKG = os.environ["PKG"]
AAB = os.environ["AAB"]
TXT = json.load(open("lojas/ficha/textos.json", encoding="utf-8"))
SA = json.loads(os.environ["PLAY_SA"])
BASE = f"https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{PKG}"
UP = f"https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{PKG}"

agora = int(time.time())
af = jwt.encode({"iss": SA["client_email"], "scope": "https://www.googleapis.com/auth/androidpublisher",
                 "aud": "https://oauth2.googleapis.com/token", "iat": agora, "exp": agora + 3000},
                SA["private_key"], algorithm="RS256")
tk = requests.post("https://oauth2.googleapis.com/token",
                   data={"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": af}, timeout=60)
tk.raise_for_status()
H = {"Authorization": "Bearer " + tk.json()["access_token"]}


def pedir(m, url, corpo=None, dados=None, tipo=None, ok404=False):
    h = dict(H)
    if tipo:
        h["Content-Type"] = tipo
    if corpo is not None:
        h["Content-Type"] = "application/json"
    r = requests.request(m, url, headers=h, json=corpo, data=dados, timeout=600)
    if r.status_code == 404 and ok404:
        return None
    if r.status_code >= 300:
        print("ERRO", m, url.split("/v3/")[-1], r.status_code, r.text[:3000].replace("\n", " "))
        sys.exit(1)
    return r.json() if r.text else {}


edit = pedir("POST", f"{BASE}/edits", {})["id"]
print("edit", edit)

# ficha pt-BR
desc = TXT["descricao"]
curta = "Notícias, agenda cultural, cinema e esporte da Ferroviária em Araraquara."
pedir("PUT", f"{BASE}/edits/{edit}/listings/pt-BR",
      {"language": "pt-BR", "title": TXT["app_nome"], "shortDescription": curta, "fullDescription": desc})
print("ficha pt-BR ok")
# detalhes de contato da loja (política de notícias: site e contato visíveis)
pedir("PUT", f"{BASE}/edits/{edit}/details",
      {"defaultLanguage": "pt-BR", "contactEmail": "contato@araraquaranews.com.br",
       "contactWebsite": "https://www.araraquaranews.com.br", "contactPhone": "+5516997907987"})
print("contato da loja ok")

# imagens: ícone e faixa
pedir("DELETE", f"{BASE}/edits/{edit}/listings/pt-BR/icon", ok404=True)
pedir("POST", f"{UP}/edits/{edit}/listings/pt-BR/icon?uploadType=media",
      dados=open("lojas/ficha/play/previa/icone-512-vermelho-branco.png", "rb").read(), tipo="image/png")
pedir("DELETE", f"{BASE}/edits/{edit}/listings/pt-BR/featureGraphic", ok404=True)
pedir("POST", f"{UP}/edits/{edit}/listings/pt-BR/featureGraphic?uploadType=media",
      dados=open("lojas/ficha/play/faixa-1024x500.png", "rb").read(), tipo="image/png")
# capturas de tela: não mexe aqui (já trocadas pelo play-telas.yml, 10 telas validadas)
print("imagens ok")

# build
with open(AAB, "rb") as f:
    aab = f.read()
print("aab bytes", len(aab))
bundle = pedir("POST", f"{UP}/edits/{edit}/bundles?uploadType=media", dados=aab,
               tipo="application/octet-stream")
codigo = bundle["versionCode"]
print("versionCode", codigo)

# produção
pedir("PUT", f"{BASE}/edits/{edit}/tracks/production",
      {"track": "production", "releases": [{"versionCodes": [str(codigo)], "status": "completed",
        "releaseNotes": [{"language": "pt-BR", "text": "Nova versão do Araraquara News, com novo ícone e ajustes gerais."}]}]})
print("faixa de produção ok")

pedir("POST", f"{BASE}/edits/{edit}:commit?changesNotSentForReview=true")
print("PUBLICADO NA GOOGLE PLAY: versão", codigo, "em produção (revisão do Google)")
