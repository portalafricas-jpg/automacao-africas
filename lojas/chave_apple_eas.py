"""Grava a chave da Apple (secret ASC_KEY) no arquivo que o EAS usa para assinar o iPhone."""
import os, re, base64
t = os.environ["ASC_KEY"].strip().replace("\\n", "\n")
if "BEGIN" not in t:
    try:
        d = base64.b64decode(t).decode()
        if "BEGIN" in d:
            t = d
    except Exception:
        pass
if "BEGIN" in t:
    corpo = re.sub(r"-----[^-]+-----", "", t).replace(" ", "").replace("\n", "")
    t = "-----BEGIN PRIVATE KEY-----\n" + corpo + "\n-----END PRIVATE KEY-----\n"
open("/tmp/AuthKey_TLWVT7GWDT.p8", "w").write(t)
print("chave gravada")
