"""Biblioteca de fotos de EMPRESAS do Araraquara News (pedido do Washington, 22/12/2026).

Toda matéria de emprego ou negócio com foto de divulgação da própria empresa (crédito "Divulgação/Empresa") passa pelo olho do robô.
Se a foto mostra mesmo aquela empresa, vai para o Drive (Biblioteca Araraquara News/Empresas) e entra em biblioteca/fotos-empresas.json,
que a capa das vagas usa. Assim, quando a lista do dia não traz foto, já existe uma guardada. Uma foto por empresa."""
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(AQUI), AQUI]
ARQ = os.path.join(AQUI, "biblioteca", "fotos-empresas.json")
ARQ_VISTAS = os.path.join(AQUI, "estado", "fotos-empresas-vistas.json")
CREDITO = re.compile(r"divulga[çc][ãa]o\s*/\s*([^/|,]{3,40})$", re.I)
NEGOCIO = re.compile(r"\bvagas?\b|emprego|contrata|f[áa]brica|\blojas?\b|empresa|unidade|investimento|natal", re.I)
PUBLICO = re.compile(r"prefeitura|c[âa]mara|pol[íi]cia|gcm|sesc|sesi|senac|daae|secretaria|governo|ferrovi[áa]ria|uniara|unesp|instagram|trailer", re.I)
GENERICAS = {"grupo", "rede", "casa", "santa", "sao", "super", "supermercados", "supermercado", "atacadista", "energia", "industria", "loja", "lojas", "do", "da", "de"}
POR_RODADA = 3


def norm(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


def chave(empresa):
    p = [w for w in norm(empresa).split() if w not in GENERICAS]
    return p[0] if p and len(p[0]) >= 4 else norm(empresa)


def ler(arq, padrao):
    try:
        with open(arq, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def da_empresa(empresa):
    """Ficha da foto desta empresa: {"id", "credito", "foco"} ou None."""
    palavras = set(norm(empresa).split())
    return next((f for k, f in ler(ARQ, {}).items() if isinstance(f, dict) and set(k.split()) <= palavras), None)


def conferir(url, empresa):
    import olho
    return olho._perguntar([olho._bloco(url, 640), {"type": "text", "text":
        f"Esta imagem pode ilustrar a empresa \"{empresa}\" em um jornal? serve = true só se for FOTOGRAFIA (não arte nem cartaz) em que o nome, "
        f"a fachada, o logotipo ou o produto da {empresa} aparece de forma clara, sem outra empresa em destaque e sem rosto de pessoa em primeiro "
        "plano. foco = posição horizontal do centro do nome ou da fachada, de 0 (esquerda) a 100 (direita)."}],
        "conferir", {"serve": {"type": "boolean"}, "foco": {"type": "integer"}, "motivo": {"type": "string", "description": "até 10 palavras"}})


def main():
    import drive_an
    banco, vistas = ler(ARQ, {}), ler(ARQ_VISTAS, [])
    feitas = 0
    for m in reversed(ler(os.path.join(AQUI, "estado", "publicadas.json"), [])):
        c = CREDITO.search(m.get("credito_imagem") or "")
        url = m.get("imagem") or ""
        if not c or not url or url in vistas or PUBLICO.search(c.group(1)) or not NEGOCIO.search(m.get("titulo", "")):
            continue
        empresa = c.group(1).strip()
        k = chave(empresa)
        if k in banco or k not in norm(m["titulo"]).split():
            continue
        if feitas >= POR_RODADA:
            break
        feitas += 1
        try:
            r = conferir(url, empresa)
            if r is None:
                continue
            vistas.append(url)
            print(f"  Foto da empresa {empresa}: {'serve' if r['serve'] else 'não serve'} ({r['motivo'][:80]})")
            if r["serve"]:
                ident = drive_an.gravar_foto(url, "empresas", f"empresa-{k}")
                if ident:
                    banco[k] = {"id": ident, "credito": f"Divulgação/{empresa}", "foco": round(min(max(r["foco"], 0), 100) / 100, 2)}
        except Exception as e:
            print(f"  Foto da empresa {empresa}: não guardada ({type(e).__name__}: {str(e)[:80]})")
    if feitas:
        json.dump(banco, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(vistas[-400:], open(ARQ_VISTAS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Biblioteca de empresas: {sum(isinstance(f, dict) for f in banco.values())} empresas com foto.")


if __name__ == "__main__":
    main()
