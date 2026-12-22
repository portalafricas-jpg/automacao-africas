"""Limpeza do banco de fotos do Drive (22/12/2026): olha cada foto UMA vez e anota se serve para o tema da pasta.
Não apaga nada do Drive: a reprovada só deixa de ser usada pelo robô. Só confere foto nova (barato).
Uso: python araraquara/limpar_banco.py emprego [outro_tema] | --contar"""
import json, os, sys
from datetime import datetime
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import olho, robo, robo_an
ARQ = os.path.join(AQUI, "biblioteca", "catalogo.json")
NOMES = {"emprego": "vagas de emprego e mercado de trabalho em Araraquara e região", "cidade": "a cidade de Araraquara", "saude": "saúde pública",
         "educacao": "educação e escolas", "prefeitura": "Prefeitura e serviços públicos", "regiao": "cidades da região de Araraquara",
         "policia": "polícia e segurança", "transito": "trânsito e estradas"}
agora = datetime.now()
temas = [t for t in sys.argv[1:] if not t.startswith("-")] or list(NOMES)
cat = robo.ler_json(ARQ, {})
for tema in temas:
    fotos = robo_an.fotos_do_banco(tema, agora)
    print(f"RESULTADO {tema}: {len(fotos)} fotos na pasta")
    if "--contar" in sys.argv:
        continue
    fichas = cat.setdefault(tema, {})
    for f in fotos:
        i = f["url"].rsplit("/", 1)[-1]
        if i in fichas:
            continue
        try:
            r = olho._perguntar([olho._bloco(f["url"], 400), {"type": "text", "text":
                f"Esta foto está no banco de imagens de um jornal local, na pasta: {NOMES[tema]}. Ela serve para ilustrar matérias desse tema? "
                "NÃO serve se: é de outro assunto; mostra pessoa triste ou desesperada em pasta de emprego; é cartaz com data, telefone, número de "
                "vagas ou nome de empresa; é logotipo solto; está borrada ou cortada. Imagem genérica de \"há vagas\" e carteira de trabalho servem."}],
                "ficha", {"serve": {"type": "boolean"}, "o_que_mostra": {"type": "string", "description": "até 12 palavras; diga marca ou empresa visível"}})
            fichas[i] = {"nome": f["nome"][:80], **r}
        except Exception as e:
            print("  falhou:", f["nome"][:50], type(e).__name__)
    ruins = [v for k, v in fichas.items() if v.get("serve") is False]
    print(f"RESULTADO {tema}: {len(fichas) - len(ruins)} servem, {len(ruins)} fora")
    for v in ruins[:60]:
        print("  FORA:", v["nome"][:50], "|", v["o_que_mostra"][:90])
    for v in [v for v in fichas.values() if v.get("serve")][:60]:
        print("  SERVE:", v["nome"][:50], "|", v["o_que_mostra"][:90])
if "--contar" not in sys.argv:
    os.makedirs(os.path.dirname(ARQ), exist_ok=True)
    json.dump(cat, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
