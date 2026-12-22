"""Grava a narração da campanha "Divulgue sua loja" (Araraquara News) com o locutor padrão e mede o tempo de cada palavra."""
import json, os, sys
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,RAIZ)
import narracao
FALAS=["Sua loja posta todo dia no Instagram. Mas quem é de Araraquara está vendo?",
"Agora, o seu post também aparece dentro das notícias do Araraquara News.",
"A pessoa lê a notícia, encontra a sua loja e, com um toque, já está no seu Instagram.",
"E você não tem trabalho nenhum. Postou, o site atualiza sozinho, a cada quinze minutos.",
"É a força de quem teve mais de um milhão e quatrocentas mil visualizações em trinta dias, só no Instagram.",
"Quer a sua loja aqui? Comente loja e receba tudo no direct."]
os.makedirs("saida",exist_ok=True)
a=narracao.gravar(FALAS,"saida",limite=80*60)
if not a: sys.exit("voz falhou")
json.dump([{"texto":f,"dur":narracao.duracao(x),"palavras":t} for f,x,t in zip(FALAS,a,narracao.tempos_palavras(a,FALAS))],open("saida/tempos.json","w"),ensure_ascii=False)
