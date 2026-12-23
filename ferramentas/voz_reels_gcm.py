"""Grava a narração do Reels da GCM no Parque São Paulo (Araraquara News) com a voz masculina padrão e mede o tempo de cada palavra."""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
import narracao
FALAS = [
    "Um homem é preso por tráfico de drogas no Parque São Paulo, em Araraquara.",
    "Quer ler a matéria completa? Comente APP.",
]
os.makedirs("saida", exist_ok=True)
narracao.VOZ_MODELO = os.path.join(RAIZ, "vozes-padrao", "masculina.wav")   # locutor masculino aprovado
narracao._gravar(FALAS, "saida")
a = [f"saida/fala{i}.wav" for i in range(len(FALAS))]
json.dump([{"texto": f, "dur": narracao.duracao(x), "palavras": t}
           for f, x, t in zip(FALAS, a, narracao.tempos_palavras(a, FALAS))],
          open("saida/tempos.json", "w"), ensure_ascii=False)
