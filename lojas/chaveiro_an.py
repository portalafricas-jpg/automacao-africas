"""Prepara a montagem do app Araraquara News: tira do cofre da Cloudflare (segredos-robo) o google-services.json e a
chave de assinatura do Android. Se a chave ainda não existe, cria uma (keytool) e guarda no cofre; é a mesma para
sempre (vira a chave de envio da Google Play). Grava os arquivos só na máquina do robô; nada vai para o repositório."""
import base64, json, os, secrets, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cloudflare_publicar as cf

cid = cf.conta()
ns = next(n["id"] for n in cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces?per_page=100")["result"] if n["title"] == "segredos-robo")
def get(k):
    try: return cf.api("GET", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{k}", cru=True).decode()
    except Exception: return None
def put(k, v): cf.api("PUT", f"/accounts/{cid}/storage/kv/namespaces/{ns}/values/{k}", v.encode(), {"Content-Type": "text/plain"})

open("app-an/google-services.json", "w").write(get("google-services-an"))
os.makedirs("app-an/credentials", exist_ok=True)
ks = get("keystore-an")
if not ks:
    senha = secrets.token_urlsafe(24)
    subprocess.run(["keytool", "-genkeypair", "-v", "-storetype", "JKS", "-keystore", "/tmp/an.jks", "-alias", "araraquara-news",
                    "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000", "-storepass", senha, "-keypass", senha,
                    "-dname", "CN=Araraquara News, O=WL Andrade ME, L=Araraquara, ST=SP, C=BR"], check=True, capture_output=True)
    ks = json.dumps({"jks": base64.b64encode(open("/tmp/an.jks", "rb").read()).decode(), "senha": senha, "alias": "araraquara-news"})
    put("keystore-an", ks); os.remove("/tmp/an.jks")
    print("Chave de assinatura nova criada e guardada no cofre.")
k = json.loads(ks)
open("app-an/credentials/an.jks", "wb").write(base64.b64decode(k["jks"]))
json.dump({"android": {"keystore": {"keystorePath": "credentials/an.jks", "keystorePassword": k["senha"],
                                    "keyAlias": k["alias"], "keyPassword": k["senha"]}}}, open("app-an/credentials.json", "w"))
print("Arquivos da montagem prontos.")
