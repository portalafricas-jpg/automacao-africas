"""Anexa o build iOS da versão indicada em VERSAO (variável de ambiente) e envia para análise da App Store.
Pega só build cuja versão (preReleaseVersion) é igual a VERSAO. Nunca troca a versão que já está no ar.

Só roda depois que o eas submit subiu o build para o App Store Connect.
"""
import os, time, sys, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
VERSAO = os.environ.get("VERSAO", "")
if not VERSAO:
    sys.exit("ERRO: defina VERSAO (ex.: 71.0.1); sem isso o envio é recusado")
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}


def pedir(m, c, corpo=None):
    r = requests.request(m, A + c, headers=H, json=corpo, timeout=120)
    if r.status_code >= 300:
        print("ERRO", m, c, r.status_code, r.text[:6000].replace("\n"," "))
        sys.exit(1)
    return r.json() if r.text else {}


vs = pedir("GET", f"/apps/{APP}/appStoreVersions?limit=20")["data"]
alvo = next(x for x in vs if x["attributes"]["versionString"] == VERSAO)
vid = alvo["id"]
if alvo["attributes"]["appStoreState"] not in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED"):
    print("ERRO: a versão", VERSAO, "está em", alvo["attributes"]["appStoreState"], "- não envio")
    sys.exit(1)

# espera o build processar no App Store Connect (até ~25 min)
bid = None
for _ in range(50):
    bs = pedir("GET", f"/builds?filter[app]={APP}&limit=10&include=preReleaseVersion&sort=-uploadedDate")
    pre = {p["id"]: p["attributes"]["version"] for p in bs.get("included", [])}
    for b in bs["data"]:
        at = b["attributes"]
        versao_build = pre.get(b["relationships"]["preReleaseVersion"]["data"]["id"])
        if versao_build == VERSAO and at.get("processingState") == "VALID":
            bid = b["id"]
            break
    if bid:
        break
    print("aguardando o build processar...")
    time.sleep(30)
if not bid:
    print("ERRO: build não ficou válido no App Store Connect a tempo")
    sys.exit(1)
print("build", bid)

# anexa o build à versão
pedir("PATCH", f"/appStoreVersions/{vid}/relationships/build",
      {"data": {"type": "builds", "id": bid}})
print("build anexado")

# novidades da versão (campo obrigatório na pt-BR)
locs = pedir("GET", f"/appStoreVersions/{vid}/appStoreVersionLocalizations")["data"]
for loc in locs:
    if loc["attributes"]["locale"] == "pt-BR" and not loc["attributes"].get("whatsNew"):
        pedir("PATCH", f"/appStoreVersionLocalizations/{loc['id']}",
              {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"],
                        "attributes": {"whatsNew": "Nova versão do Araraquara News, com novo ícone e ajustes gerais."}}})
        print("novidades pt-BR preenchidas")

# envia para análise
rs = pedir("POST", "/reviewSubmissions", {"data": {"type": "reviewSubmissions",
           "attributes": {"platform": "IOS"},
           "relationships": {"app": {"data": {"type": "apps", "id": APP}}}}})["data"]["id"]
pedir("POST", "/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems",
      "relationships": {"reviewSubmission": {"data": {"type": "reviewSubmissions", "id": rs}},
                        "appStoreVersion": {"data": {"type": "appStoreVersions", "id": vid}}}}})
pedir("PATCH", f"/reviewSubmissions/{rs}", {"data": {"type": "reviewSubmissions", "id": rs,
      "attributes": {"submitted": True}}})
print("ENVIADO PARA ANÁLISE:", VERSAO, "envio", rs)
