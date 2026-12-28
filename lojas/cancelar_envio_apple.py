"""Cancela o envio para análise que estiver aguardando ou em análise (usado para desfazer envio por engano)."""
import os, time, requests, jwt
from lojas_chave_listar import chave_listar

APP = "6476938050"
A = "https://api.appstoreconnect.apple.com/v1"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
r = requests.get(A + f"/apps/{APP}/reviewSubmissions", headers=h, timeout=60, params={"limit": 50})
r.raise_for_status()
for s in r.json()["data"]:
    estado = s["attributes"]["state"]
    print("envio", s["id"], estado, s["attributes"].get("submittedDate"))
    if estado in ("WAITING_FOR_REVIEW", "IN_REVIEW", "READY_FOR_REVIEW"):
        p = requests.patch(A + f"/reviewSubmissions/{s['id']}", headers=h, timeout=60,
                           json={"data": {"type": "reviewSubmissions", "id": s["id"], "attributes": {"canceled": True}}})
        print("cancelar", s["id"], p.status_code, p.text[:300])
