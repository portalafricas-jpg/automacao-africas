"""Mostra como o robô responderia a comentários de exemplo, sem publicar nada."""
import os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ]
import comentarios as c
c.CLAUDE_CHAVE = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
base = c.INSTRUCAO
CASOS = [("vagas", "Vagas de emprego em Araraquara", "A empresa abriu 58 vagas, 23 em Araraquara. Inscrição pelo site de carreiras.",
          ["Que notícia boa, meu irmão tá precisando", "Precisa de experiência?", "Parabéns pelo trabalho de vocês, sempre ajudando"]),
         ("cultura", "Musical sobre Neguinho da Beija-Flor estreia em São Paulo", "Musical conta cinco décadas de carreira do cantor. Fica em cartaz no Teatro Claro.",
          ["Que orgulho desse homem!", "Vai ter no Rio também?", "Lindo demais, vou levar minha mãe"]),
         ("policia", "Polícia prende suspeito de tráfico em Ibaté", "Um homem foi preso como suspeito. A PM apreendeu 2,7 kg.",
          ["Parabéns à PM", "Vocês são robô?", "Tem que soltar, polícia só prende pobre", "Qual o nome dele?"])]
for _, titulo, texto, coms in CASOS:
    print("@@@ POST:", titulo)
    c.texto_da_materia = lambda link, cache={}, t=texto: t
    for com in coms:
        tipo, r = c.classificar({"username": "leitor", "text": com}, {"titulo": titulo, "link": "x"})
        print(f"@@@ {com}  =>  [{tipo}] {r}")
    print("@@@ APP =>", [c.falas.enviado(titulo, False, []) for _ in range(3)])
