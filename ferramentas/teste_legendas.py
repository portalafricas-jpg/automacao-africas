"""Mostra as legendas novas de matérias reais, sem publicar nada."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "araraquara")]
import redes, redes_an as an
itens, _ = an.ler_rss()
quer = (os.environ.get("PALAVRAS") or "falecimento,raiva,golpe,dengue,interdi").split(",")
usadas = []
for q in quer:
    m = next((x for x in itens if q.lower() in x["titulo"].lower() and x not in usadas), None)
    if m:
        usadas.append(m); t, o = an.chamadas(m); print(f"@@@ AN | {m['titulo']} [{o}]\n{t['instagram']}\n@@@FIM")
n = 0
for m in redes.ler_rss_site():
    if n >= int(os.environ.get("AFRICAS") or 0): break
    try:
        t = redes.gerar_textos(m); print(f"@@@ AFRICAS | {m['titulo']} [risco={t.get('risco')}]\n{redes.montar_legendas(m, t)[0]}\n@@@FIM"); n += 1
    except Exception as e:
        print("@@@ ERRO", type(e).__name__, str(e)[:200]); n += 1
