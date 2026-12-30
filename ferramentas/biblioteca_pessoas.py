"""Biblioteca de fotos de pessoas do Áfricas, automática (Washington, 30/12/2026, caso Conceição Evaristo).

Roda depois do robô do portal. 1) Toda matéria publicada sobre uma pessoa guarda a foto dela em biblioteca/indice.json.
2) Confere sozinha as fotos "a conferir": o nome da pessoa tem de estar no título, na legenda ou no nome do arquivo da
matéria de onde a foto veio, e a imagem tem de ser fotografia com uma pessoa só em destaque. Grupo, cartaz e nome que não
aparece continuam "a conferir" e não são usados. O robô não reconhece rosto: quem garante o nome é a matéria de origem.
Uso: python ferramentas/biblioteca_pessoas.py [quantas conferir]"""
import json, os, re, sys, unicodedata
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara"), os.path.join(RAIZ, "ferramentas")]
import olho
from biblioteca_montar import acrescentar, carregar, SAIDA

GRUPO = re.compile(r"^(?:banda|grupo|bloco|os|as|il[eê]|olodum|timbalada|orquestra|trio|escola|unidos|imp[eé]rio|mocidade)\b", re.I)   # nome de grupo: foto com várias pessoas serve
PROIBIDO = re.compile(r"unsplash|wikimedia|wikip|ilustrativa|\bia\b", re.I)


def limpo(t):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", unquote(t or "")).encode("ascii", "ignore").decode().lower()).strip()


def nome_na_origem(nome, foto):
    """O nome completo no título ou na legenda da matéria de origem, ou nome e sobrenome no nome do arquivo."""
    n = limpo(nome)
    textos = [limpo(foto.get(c)) for c in ("origem", "titulo_original", "legenda", "descricao")]
    if len(n) >= 3 and any(re.search(rf"\b{re.escape(n)}\b", t) for t in textos):
        return True
    partes = [p for p in n.split() if len(p) >= 4]
    arquivo = limpo((foto.get("url") or "").rsplit("/", 1)[-1])
    return len(partes) >= 2 and partes[0] in arquivo and partes[-1] in arquivo


def guardar(bib):
    for m in json.load(open(os.path.join(RAIZ, "estado", "publicadas.json"), encoding="utf-8")):
        nome = (m.get("pessoa_principal") or m.get("artista") or "").strip()
        if not nome or m.get("imagem_banco") is True:
            continue
        base = {"origem": m.get("titulo", ""), "titulo_original": m.get("titulo_original", ""), "link": m.get("link", ""), "status": "a conferir"}
        if m.get("imagem") and not PROIBIDO.search(m.get("credito_imagem") or ""):
            acrescentar(bib, nome, "pessoa", dict(base, url=m["imagem"], credito=(m.get("credito_imagem") or "").strip()))
        for f in m.get("fotos_extras") or []:
            if isinstance(f, dict) and f.get("url") and limpo(nome) in limpo(f.get("legenda")) and not PROIBIDO.search(f.get("credito") or ""):
                acrescentar(bib, nome, "pessoa", dict(base, url=f["url"], credito=(f.get("credito") or "").strip(), legenda=f.get("legenda", "")))


def conferir(bib, quantas):
    feitas = aprovadas = 0
    for item in bib["itens"].values():
        for foto in item.get("fotos", []):
            if feitas >= quantas:
                return feitas, aprovadas
            if foto.get("status") != "a conferir" or foto.get("conferida_em") or item.get("tipo") != "pessoa":
                continue
            hoje = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y")
            if not nome_na_origem(item["nome"], foto):
                foto.update(conferida_em=hoje, motivo="o nome não está no título, na legenda nem no arquivo da matéria de origem")
                continue
            feitas += 1
            try:
                r = olho._perguntar([olho._bloco(foto["url"], 500), {"type": "text", "text":
                    "Descreva só o tipo da imagem, sem dizer quem é. fotografia: true se for fotografia real (false para cartaz, capa de disco, arte, "
                    "desenho, logotipo ou montagem). uma_pessoa: true se houver exatamente uma pessoa em destaque, com o rosto visível "
                    "(plateia ou banda desfocada ao fundo não conta)."}], "conferir",
                    {"fotografia": {"type": "boolean"}, "uma_pessoa": {"type": "boolean"}})
            except Exception as e:
                foto["falhas"] = foto.get("falhas", 0) + 1
                if foto["falhas"] >= 3:
                    foto.update(status="não abre", conferida_em=hoje)
                continue
            if not r:
                return feitas, aprovadas
            if r.get("fotografia") and (r.get("uma_pessoa") or GRUPO.search(item["nome"])):
                foto.update(status="conferida", conferida_em=hoje, motivo="automática: nome na matéria de origem e uma pessoa só")
                aprovadas += 1
            else:
                foto.update(conferida_em=hoje, motivo="grupo, cartaz ou rosto não visível")
    return feitas, aprovadas


def main():
    quantas = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 30
    bib = carregar()
    antes = json.dumps(bib, ensure_ascii=False)
    guardar(bib)
    feitas, aprovadas = conferir(bib, quantas)
    if json.dumps(bib, ensure_ascii=False) != antes:
        bib["atualizado_em"] = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M")
        json.dump(bib, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fotos = [f for i in bib["itens"].values() for f in i["fotos"]]
    print(f"Biblioteca de pessoas: {len(bib['itens'])} nomes, {len(fotos)} fotos, {sum(f.get('status') == 'conferida' for f in fotos)} conferidas "
          f"({feitas} olhadas agora, {aprovadas} aprovadas).", flush=True)


if __name__ == "__main__":
    main()
