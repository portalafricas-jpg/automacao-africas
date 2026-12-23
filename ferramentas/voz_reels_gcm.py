"""Grava a narração do Reels da GCM no Parque São Paulo (Araraquara News) com a voz masculina padrão e mede o tempo de cada palavra."""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
import narracao
FALAS = [
    "A Guarda Civil Municipal de Araraquara prendeu um homem por tráfico de drogas no Parque São Paulo.",
    "Durante a abordagem, os agentes apreenderam maconha, cocaína e crack, além de dois celulares e dinheiro.",
    "Um dos abordados admitiu a venda de drogas no local. O outro disse que fazia o papel de olheiro.",
    "Um deles foi preso em flagrante por tráfico. O outro foi liberado para responder em liberdade.",
]
os.makedirs("saida", exist_ok=True)
narracao.VOZ_MODELO = os.path.join(RAIZ, "vozes-padrao", "masculina.wav")   # locutor masculino aprovado
narracao._gravar(FALAS, "saida")
a = [f"saida/fala{i}.wav" for i in range(len(FALAS))]
json.dump([{"texto": f, "dur": narracao.duracao(x), "palavras": t}
           for f, x, t in zip(FALAS, a, narracao.tempos_palavras(a, FALAS))],
          open("saida/tempos.json", "w"), ensure_ascii=False)
