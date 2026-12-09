"""Monta a lista da Biblioteca de fotos do Áfricas (02/12/2026).

Junta, sem usar o Claude, as fotos de pessoas e lugares que já passaram pelo GitHub:
- palestrantes da Expo (assets/materias/expo/, nome no arquivo, já conferidos foto x nome) -> "conferida";
- matérias publicadas com pessoa identificada (estado/publicadas.json, campo artista) -> "a conferir";
- fotos do Calendário Afro (calendario/*/*/relatorio-imagens.md) -> "a conferir".
Regra: até 15 fotos por pessoa ou lugar, sem repetir endereço. Foto de banco genérico (Unsplash) não entra.
Só usar em peça foto com status "conferida" (regra foto x nome)."""
import glob, json, os, re, unicodedata

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
SAIDA = os.path.join(PASTA, "biblioteca", "indice.json")
MAXIMO = 20  # 09/12/2026: até 20 fotos por pessoa ou espaço (Washington)


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def carregar():
    try:
        return json.load(open(SAIDA, encoding="utf-8"))
    except Exception:
        return {"atualizado_em": "", "regras": "", "itens": {}}


def acrescentar(bib, nome, tipo, foto):
    s = slug(nome)
    if not s:
        return
    item = bib["itens"].setdefault(s, {"nome": nome, "tipo": tipo, "fotos": []})
    if any(f["url"] == foto["url"] for f in item["fotos"]) or len(item["fotos"]) >= MAXIMO:
        return
    item["fotos"].append(foto)


def nomes_expo():
    """Nome com acento a partir dos textos das matérias da Expo (o arquivo só tem o slug)."""
    textos = " ".join(open(a, encoding="utf-8").read() for a in glob.glob(os.path.join(PASTA, "materias", "*expo*")))
    textos += " ".join(open(a, encoding="utf-8").read() for a in glob.glob(os.path.join(PASTA, "campanhas", "expo", "*", "plano.json")))
    achados = {}
    for m in re.finditer(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ'.-]+(?: (?:de |da |do |dos |das )?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ'.-]+){1,4}", textos):
        nome = m.group(0)
        partes = nome.split()
        for i in range(len(partes)):
            for j in range(i + 2, len(partes) + 1):
                achados.setdefault(slug(" ".join(partes[i:j])), " ".join(partes[i:j]))
    return achados


def main():
    bib = carregar()
    bib["regras"] = ("Até 20 fotos por pessoa ou lugar. Sem Wikimedia, Wikipédia ou banco genérico. Expo fora (09/12/2026). Só usar foto com status 'conferida' (foto x nome). "
                     "Não repetir a mesma foto em peças seguidas. Banco genérico não entra.")
    nomes = nomes_expo()
    for arq in []:  # 09/12/2026: palestrantes da Expo saíram da biblioteca (Washington)
        base = os.path.splitext(os.path.basename(arq))[0]
        if base.endswith("-capa") or base.startswith(("painel", "paineis", "delegacoes", "sebrae")):
            continue
        nome = nomes.get(base, base.replace("-", " ").title())
        acrescentar(bib, nome, "pessoa", {"url": RAW + os.path.relpath(arq, PASTA), "credito": "Divulgação Expo África Brasil",
                                          "origem": "Expo África Brasil 2026", "status": "conferida"})
    for m in json.load(open(os.path.join(PASTA, "estado", "publicadas.json"), encoding="utf-8")):
        nome = (m.get("artista") or "").strip()
        cred = m.get("credito_imagem") or ""
        if not nome or not m.get("imagem") or m.get("imagem_banco") or "ilustrativa" in cred.lower() or "unsplash" in cred.lower() or "wikimedia" in cred.lower() or "wikip" in cred.lower():
            continue
        acrescentar(bib, nome, "pessoa", {"url": m["imagem"], "credito": cred, "origem": m.get("titulo", ""),
                                          "link": m.get("link", ""), "status": "a conferir"})
        for f in m.get("fotos_extras") or []:
            if nome.split()[0].lower() in (f.get("legenda") or "").lower():
                acrescentar(bib, nome, "pessoa", {"url": f["url"], "credito": f.get("credito", ""),
                                                  "origem": m.get("titulo", ""), "status": "a conferir"})
    for rel in glob.glob(os.path.join(PASTA, "calendario", "*", "*", "relatorio-imagens.md")):
        pasta = os.path.dirname(rel)
        ficha = os.path.join(pasta, "ficha.md")
        titulo = open(ficha, encoding="utf-8").readline().strip("# \n") if os.path.exists(ficha) else os.path.basename(pasta)
        nome = re.split(r"[,—–(]", titulo)[0].strip()
        for linha in open(rel, encoding="utf-8"):
            c = [x.strip() for x in linha.split("|")]
            if len(c) > 8 and c[1] == "BAIXADA":
                acrescentar(bib, nome, "pessoa", {"url": RAW + os.path.relpath(os.path.join(pasta, "imagens", c[2]), PASTA),
                                                  "credito": f"{c[5]} ({c[6]})", "descricao": c[3][:160],
                                                  "origem": "Calendário Afro", "status": "a conferir"})
    from datetime import datetime, timezone, timedelta
    bib["atualizado_em"] = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M")
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    json.dump(bib, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = sum(len(i["fotos"]) for i in bib["itens"].values())
    conf = sum(1 for i in bib["itens"].values() for f in i["fotos"] if f["status"] == "conferida")
    print(f"Biblioteca: {len(bib['itens'])} nomes, {total} fotos ({conf} conferidas).")


if __name__ == "__main__":
    main()
