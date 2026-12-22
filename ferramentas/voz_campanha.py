"""Grava a narração da campanha "Divulgue sua loja" (Araraquara News) com a apresentadora padrão e mede o tempo de cada palavra."""
import json, os, sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,RAIZ)
import narracao
FALAS=["Inédito em Araraquara: o Instagram da sua loja, agora, dentro da notícia!",
"Você já tem o seu público. Agora, ganha também o nosso.",
"A pessoa abre a matéria, lê até o fim e encontra a sua loja. Com um toque, já está no seu Instagram.",
"Você posta uma vez e aparece em dois lugares. O site atualiza sozinho, a cada quinze minutos.",
"São mais de dez milhões de acessos por mês no site. E, no Instagram, mais de um milhão e quatrocentas mil visualizações em trinta dias.",
"Seja um dos primeiros. Comente loja e receba tudo no direct."]
os.makedirs("saida",exist_ok=True)
narracao.VOZ_MODELO=os.path.join(RAIZ,"vozes-padrao","feminina.wav")      # apresentadora aprovada em 27/11/2026
narracao._gravar(FALAS,"saida")
a=[f"saida/fala{i}.wav" for i in range(len(FALAS))]
json.dump([{"texto":f,"dur":narracao.duracao(x),"palavras":t} for f,x,t in zip(FALAS,a,narracao.tempos_palavras(a,FALAS))],open("saida/tempos.json","w"),ensure_ascii=False)
