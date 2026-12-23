"""Grava a narração do Reels do furto de placas no Cemitério São Bento (Araraquara News), voz masculina padrão."""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
import narracao
FALAS = [
    "Um homem é detido por furto de placas de bronze no Cemitério São Bento, em Araraquara.",
    "As câmeras de segurança flagraram a ação.",
    "Ao perceber a viatura, o suspeito fugiu e deixou para trás uma mochila com duas placas.",
    "A Guarda Civil Municipal fez o acompanhamento e abordou o suspeito na Avenida Dom Pedro.",
    "Quer ler a matéria completa? Comente APP.",
]
os.makedirs("saida", exist_ok=True)
narracao.VOZ_MODELO = os.path.join(RAIZ, "vozes-padrao", "masculina.wav")
narracao._gravar(FALAS, "saida")
a = [f"saida/fala{i}.wav" for i in range(len(FALAS))]
json.dump([{"texto": f, "dur": narracao.duracao(x), "palavras": t}
           for f, x, t in zip(FALAS, a, narracao.tempos_palavras(a, FALAS))],
          open("saida/tempos.json", "w"), ensure_ascii=False)
