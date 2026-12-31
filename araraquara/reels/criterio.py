# Seletor do Padrão Reels (Washington, 31/12/2026): que matérias do Araraquara News viram Reels e com qual voz.
# Teste de duas semanas: 31/12/2026 a 14/01/2027.
import re
import xml.etree.ElementTree as ET
import glob
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# categoria do site -> (vira Reels?, voz, tag na tela)
MAPA = {
    "policial": (True, "masculina", "POLICIAL"),
    "esporte": (True, "masculina", "ESPORTE"),
    "cotidiano": (True, "masculina", "CIDADE"),      # serviço cai aqui
    "cultura": (True, "feminina", "CULTURA"),
    "politica": (True, "feminina", "POLÍTICA"),
    "regiao": (False, None, None),
    "falecimento": (False, None, None),              # sempre carrossel
}
SEMPRE_CARROSSEL = re.compile(r"\b(faleceu|falece|velório|velorio|sepultado|sepultamento|óbito|obito)\b", re.I)


def classificar(categoria, titulo=""):
    """Devolve (vira_reels, voz, tag) para uma matéria. Falecimento e velório ficam em carrossel."""
    if SEMPRE_CARROSSEL.search(titulo or ""):
        return False, None, None
    return MAPA.get((categoria or "").lower(), (False, None, None))


def ler_feed(arquivo):
    """Lê um RSS do feed do Araraquara News: lista de (título, link, categoria)."""
    arvore = ET.parse(arquivo)
    itens = []
    for it in arvore.iter("item"):
        titulo = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        cat = os.path.splitext(os.path.basename(arquivo))[0]
        itens.append({"titulo": titulo, "link": link, "categoria": cat})
    return itens


if __name__ == "__main__":
    for arq in sorted(glob.glob(os.path.join(RAIZ, "araraquara", "feeds", "*.xml"))):
        for it in ler_feed(arq)[:6]:
            reels, voz, tag = classificar(it["categoria"], it["titulo"])
            print(("REELS  " if reels else "carro. "), (voz or "-").ljust(10), (tag or "-").ljust(9), it["categoria"].ljust(11), it["titulo"][:70])
