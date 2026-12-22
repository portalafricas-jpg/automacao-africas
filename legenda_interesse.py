"""Regra única das legendas do Instagram, Áfricas e Araraquara News (aprovada pelo Washington em 22/12/2026).
Cria interesse sem entregar o desfecho e termina com um pedido só: digitar APP. Risco à saúde ou à segurança é exceção."""
import re

REGRA = """
REGRA DAS LEGENDAS (vale mais que qualquer instrução anterior sobre legenda):
Ordem: atenção (1ª linha), interesse (o que está em jogo), desejo (o que a pessoa vai descobrir na matéria). A ação vem no campo
"curiosidade", separada da legenda.
- 1ª linha forte e específica, com o nome da cidade, da pessoa ou do tema. Nada de "você não vai acreditar" nem suspense vazio.
- NÃO entregue data, horário, local, preço, números detalhados, resultado nem desfecho: deixe claro que estão na matéria.
- NÃO faça pergunta ao público na legenda. A única pergunta do post é a do campo "curiosidade".
- Entre 180 e 450 caracteres, em 2 parágrafos curtos.
- Seja honesto: não prometa o que a matéria não traz e não esconda que é suspeita, rumor ou negociação.
- curiosidade: complete "Quer saber ...?" com o que a matéria responde, até 70 caracteres (ex.: "Quer saber quais produtos e quanto muda?").
- RISCO: decida primeiro. É true quando a pessoa precisa agir para se proteger (animal com raiva, surto, produto perigoso, golpe em curso,
  temporal, via interditada, vacina, pessoa desaparecida). Aí NADA se esconde: a legenda diz O QUE FAZER e o QUE NÃO FAZER, com o telefone
  ou local de atendimento que estiver no texto (até 600 caracteres). Proibido escrever "a matéria explica o que fazer". Curiosidade vazia.
  Notícia de crime já ocorrido, prisão, vaga ou evento é false.
- FALECIMENTO: tom sóbrio, "Informamos, com pesar, o falecimento de NOME", idade se houver, e uma frase curta de sentimentos.
  Nunca causa da morte, horário nem endereço, e nada sobre a família ou a trajetória que o texto não diga. Deixe curiosidade vazia.
"""
CAMPOS = {
    "risco": {"type": "boolean", "description": "true só se a legenda precisa trazer orientação de segurança."},
    "curiosidade": {"type": "string", "description": "Uma pergunta que começa com 'Quer saber', até 70 caracteres. Vazia em falecimento."},
}
PADRAO = "Quer saber todos os detalhes?"


def chamada(textos, falecimento=False, funeraria=True):
    """Pedido único do fim da legenda."""
    if falecimento and not funeraria:   # morte de artista ou personalidade (Áfricas): a matéria fala da vida e da obra
        return "Para ler a matéria completa, digite APP e receba no direct."
    if falecimento:
        return "Para receber as informações da despedida, digite APP."
    if textos.get("risco") is True:
        return "Para receber as orientações completas, digite APP."
    q = re.sub(r"\s+", " ", (textos.get("curiosidade") or "")).strip()
    if not q.lower().startswith("quer ") or len(q) > 95:
        q = PADRAO
    q = q.rstrip(" .!?") + "?"
    return f"{q} Digite APP e receba a matéria no direct."


def sem_pergunta(corpo):
    """Tira a pergunta ao público que sobrar no último parágrafo."""
    partes = corpo.split("\n\n")
    frases = re.split(r"(?<=[.!?])\s+", partes[-1].strip())
    while frases and frases[-1].endswith("?") and (len(frases) > 1 or len(partes) > 1):
        frases.pop()
    partes[-1] = " ".join(frases)
    return "\n\n".join(p for p in partes if p.strip())
