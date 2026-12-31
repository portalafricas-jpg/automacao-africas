# Fluxo separado de Reels do Araraquara News (Padrão Reels, 31/12/2026).
# A cada rodada: escolhe a primeira matéria do critério que ainda não virou Reels, gera o vídeo com a voz certa e publica.
# Uso: python araraquara/reels/reels_auto.py [--publicar]   (sem --publicar, só monta e mostra a prévia)
import argparse
import json
import os
import sys
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, "araraquara", "reels"))
sys.path.insert(0, RAIZ)
import criterio          # noqa: E402
import gerar_auto        # noqa: E402

RSS = "https://www.araraquaranews.com.br/noticias.xml"
ESTADO = os.path.join(RAIZ, "araraquara", "estado", "reels-auto.json")
INICIO_TESTE = "2026-12-31"
FIM_TESTE = "2027-01-14"


def carregar_estado():
    if os.path.exists(ESTADO):
        return json.load(open(ESTADO, encoding="utf-8"))
    return {"feitas": {}}


def salvar_estado(estado):
    os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
    json.dump(estado, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def itens_do_site():
    """Lê o RSS geral do site (o mesmo que o robô das redes usa)."""
    import xml.etree.ElementTree as ET
    dados = urllib.request.urlopen(urllib.request.Request(RSS, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
    arvore = ET.fromstring(dados)
    itens = []
    for it in arvore.iter("item"):
        titulo = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        cat = (it.findtext("category") or "").strip().lower()
        resumo = (it.findtext("description") or "").strip()
        foto = ""
        for el in it:
            if el.tag.endswith("content") and el.get("url"):
                foto = el.get("url")
                break
            if el.tag == "enclosure" and el.get("url"):
                foto = el.get("url")
        itens.append({"titulo": titulo, "link": link, "categoria": cat, "resumo": resumo, "foto": foto})
    return itens


def ja_nas_redes():
    """Matérias que já saíram nas redes pelo fluxo de carrossel: não viram Reels depois."""
    arq = os.path.join(RAIZ, "araraquara", "estado", "redes-an.json")
    if not os.path.exists(arq):
        return set()
    d = json.load(open(arq, encoding="utf-8"))
    return {l for l, f in d.get("materias", {}).items() if f.get("redes")}


def escolher(itens, estado):
    """Primeira matéria do critério, com foto, ainda sem Reels e ainda não publicada nas redes."""
    feitas_redes = ja_nas_redes()
    for m in itens:
        if m["link"] in estado["feitas"] or m["link"] in feitas_redes or not m["foto"]:
            continue
        reels, voz, tag = criterio.classificar(m["categoria"], m["titulo"])
        if reels:
            return m, voz, tag
    return None, None, None


def texto_da_narracao(m):
    """Texto curto para a voz: título com o resumo (a narração não tem sigla nem número sem dizer o que conta)."""
    base = m["titulo"].rstrip(".")
    return base + ". " + (m["resumo"][:200].rstrip(".") + "." if m["resumo"] else "")


def baixar(url, destino):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(destino, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return destino


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--publicar", action="store_true")
    a = p.parse_args()
    estado = carregar_estado()
    itens = itens_do_site()
    m, voz, tag = escolher(itens, estado)
    if not m:
        print("Nenhuma matéria do critério sem Reels agora.")
        sys.exit(0)
    print("Escolhida:", m["titulo"], "| voz:", voz, "| categoria:", m["categoria"])
    pasta = os.path.join("/tmp", "reels-auto", str(abs(hash(m["link"]))))
    os.makedirs(pasta, exist_ok=True)
    foto = baixar(m["foto"], os.path.join(pasta, "foto.jpg"))
    video = gerar_auto.montar(m["titulo"], foto, texto_da_narracao(m), voz, tag, os.path.join(pasta, "saida"))
    legenda = m["titulo"] + "\n\n" + m["link"]
    gerar_auto.publicar(video, legenda, dry_run=not a.publicar)
    if a.publicar:
        estado["feitas"][m["link"]] = {"titulo": m["titulo"], "voz": voz}
        salvar_estado(estado)
        print("Registrado como Reels feito.")
