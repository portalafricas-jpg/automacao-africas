"""Mesma leitura da chave que lojas/listar_apps.py usa (que já funciona)."""
import base64, re

def chave_listar(t):
    t = t.strip().replace("\\n", "\n")
    if "BEGIN" not in t:
        try:
            d = base64.b64decode(t).decode()
            if "BEGIN" in d:
                t = d
        except Exception:
            pass
    if "BEGIN" in t and "\n" not in t.strip():
        corpo = re.sub(r"-----[^-]+-----", "", t).replace(" ", "")
        t = "-----BEGIN PRIVATE KEY-----\n" + corpo + "\n-----END PRIVATE KEY-----\n"
    if "BEGIN" not in t:
        t = "-----BEGIN PRIVATE KEY-----\n" + t.replace(" ", "") + "\n-----END PRIVATE KEY-----\n"
    return t
