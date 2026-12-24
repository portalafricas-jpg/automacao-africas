"""Cria, pela API da Apple, o certificado de distribuição e o perfil de App Store do Araraquara News
e grava tudo na pasta do app (credentials.json, dist.p12, perfil), para o EAS compilar sem perguntar."""
import os, sys, time, json, base64, secrets, requests, jwt
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID
from lojas_chave_listar import chave_listar

pasta = sys.argv[1]
BUNDLE = "br.com.araraquaranews.app"
tok = jwt.encode({"iss": "a7095f27-98a1-4d57-9d36-74e4e3d958ba", "iat": int(time.time()),
                  "exp": int(time.time()) + 900, "aud": "appstoreconnect-v1"},
                 chave_listar(os.environ["ASC_KEY"]), algorithm="ES256", headers={"kid": "TLWVT7GWDT"})
h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
A = "https://api.appstoreconnect.apple.com/v1"

chave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
csr = x509.CertificateSigningRequestBuilder().subject_name(x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "Araraquara News Distribution"),
    x509.NameAttribute(NameOID.COUNTRY_NAME, "BR")])).sign(chave, hashes.SHA256())
c = requests.post(A + "/certificates", headers=h, timeout=60, json={"data": {"type": "certificates", "attributes": {
    "certificateType": "IOS_DISTRIBUTION", "csrContent": csr.public_bytes(serialization.Encoding.PEM).decode()}}})
print("certificado:", c.status_code)
if c.status_code not in (200, 201):
    raise SystemExit(c.text[:400])
cert_id = c.json()["data"]["id"]
cert = x509.load_der_x509_certificate(base64.b64decode(c.json()["data"]["attributes"]["certificateContent"]))

senha = secrets.token_urlsafe(16)
from cryptography.hazmat.primitives.serialization import pkcs12 as _p12
from cryptography.hazmat.primitives.serialization.pkcs12 import PBES
from cryptography.hazmat.primitives.hashes import SHA1
p12 = _p12.serialize_key_and_certificates(b"dist", chave, cert, None,
    serialization.PrivateFormat.PKCS12.encryption_builder().kdf_rounds(2048)
    .key_cert_algorithm(PBES.PBESv1SHA1And3KeyTripleDESCBC).hmac_hash(SHA1()).build(senha.encode()))
open(os.path.join(pasta, "dist.p12"), "wb").write(p12)

b = requests.get(A + "/bundleIds", headers=h, timeout=30, params={"filter[identifier]": BUNDLE})
bid = b.json()["data"][0]["id"]
p = requests.post(A + "/profiles", headers=h, timeout=60, json={"data": {"type": "profiles", "attributes": {
    "name": "AN App Store " + time.strftime("%Y%m%d%H%M"), "profileType": "IOS_APP_STORE"},
    "relationships": {"bundleId": {"data": {"type": "bundleIds", "id": bid}},
                      "certificates": {"data": [{"type": "certificates", "id": cert_id}]}}}})
print("perfil:", p.status_code)
if p.status_code not in (200, 201):
    raise SystemExit(p.text[:400])
open(os.path.join(pasta, "perfil.mobileprovision"), "wb").write(base64.b64decode(p.json()["data"]["attributes"]["profileContent"]))
json.dump({"ios": {"distributionCertificate": {"path": "./dist.p12", "password": senha},
                   "provisioningProfilePath": "./perfil.mobileprovision"}},
          open(os.path.join(pasta, "credentials.json"), "w"), indent=2)
print("credenciais prontas em", pasta)
