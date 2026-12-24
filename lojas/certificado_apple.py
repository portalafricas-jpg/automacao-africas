"""Lista os certificados de distribuição do iPhone na conta da Apple e, se não houver, cria um pela chave da API."""
import os, time, json, requests, jwt
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography import x509
from cryptography.x509.oid import NameOID
from chave_apple_eas import chave_apple_texto

from cryptography.hazmat.primitives.serialization import load_pem_private_key
bruta = os.environ["ASC_KEY"]
from lojas_chave_listar import chave_listar
candidatas = [chave_listar(bruta), chave_apple_texto(bruta), bruta.strip().replace("\\n", "\n"), bruta.strip()]
chave_ok = None
for i, cand in enumerate(candidatas):
    try:
        load_pem_private_key(cand.encode(), password=None)
        chave_ok = cand; print("chave válida na tentativa", i + 1); break
    except Exception:
        pass
if chave_ok is None:
    raise SystemExit("nenhuma forma de ler a chave: confira o formato do segredo ASC_KEY (tamanho %d, linhas %d)" % (len(bruta), bruta.count("\n")))
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_ok, algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
base = "https://api.appstoreconnect.apple.com/v1/certificates"
r = requests.get(base + "?filter[certificateType]=IOS_DISTRIBUTION&limit=50", headers=h, timeout=30)
print("listar:", r.status_code, r.text[:300])
existentes = r.json().get("data", []) if r.status_code == 200 else []
print("certificados de distribuição:", [(c["attributes"].get("name"), c["attributes"].get("expirationDate")) for c in existentes])
if not existentes:
    chave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "Araraquara News Distribution"),
        x509.NameAttribute(NameOID.COUNTRY_NAME, "BR")])).sign(chave, hashes.SHA256())
    pem = csr.public_bytes(serialization.Encoding.PEM).decode()
    c = requests.post(base, headers=h, timeout=60, json={"data": {"type": "certificates", "attributes": {
        "certificateType": "IOS_DISTRIBUTION", "csrContent": pem}}})
    print("criar:", c.status_code, c.text[:400])
    if c.status_code in (200, 201):
        os.makedirs("lojas/estado", exist_ok=True)
        open("/tmp/dist_key.pem", "wb").write(chave.private_bytes(serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        open("/tmp/dist_cert.cer", "w").write(c.json()["data"]["attributes"]["certificateContent"])
        print("certificado criado e chave guardada em /tmp")
