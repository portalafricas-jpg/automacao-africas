"""Chave da Apple (secret ASC_KEY): normaliza o texto e grava o arquivo .p8 que o EAS usa."""
import os, re, base64

def chave_apple_texto(t):
    t = t.strip().replace("\\n", "\n")
    if "BEGIN" not in t:
        try:
            d = base64.b64decode(t).decode()
            if "BEGIN" in d:
                t = d
        except Exception:
            pass
    if "BEGIN" in t:
        corpo = re.sub(r"-----[^-]+-----", "", t).replace(" ", "").replace("\n", "")
        linhas = "\n".join(corpo[i:i + 64] for i in range(0, len(corpo), 64))
        t = "-----BEGIN PRIVATE KEY-----\n" + linhas + "\n-----END PRIVATE KEY-----\n"
    return t

if __name__ == "__main__":
    open("/tmp/AuthKey_TLWVT7GWDT.p8", "w").write(chave_apple_texto(os.environ["ASC_KEY"]))
    print("chave gravada")
