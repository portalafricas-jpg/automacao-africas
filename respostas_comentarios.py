"""Respostas públicas ao "APP" e tom das respostas aos comentários (22/12/2026). Variadas, para não parecer mensagem automática."""
import random
import re

ENVIADO = [
    "Prontinho, a matéria já está no seu direct!",
    "Acabei de mandar no seu direct. Boa leitura!",
    "Mandei para você no direct. Depois conta aqui o que achou!",
    "Já está lá no seu direct!",
    "Enviado! Se não aparecer, olha em \"solicitações\" no direct.",
    "Chegou no seu direct. Boa leitura!",
    "Te mandei a matéria completa no direct.",
    "Olha o seu direct, a matéria está lá!",
    "Feito! É só abrir o seu direct.",
    "Obrigado pelo interesse! A matéria foi para o seu direct.",
]
ENVIADO_FALECIMENTO = [
    "Enviamos as informações no seu direct. Nossos sentimentos.",
    "As informações da despedida estão no seu direct. Sentimos muito.",
    "Mandamos no seu direct. Nossos sentimentos à família e aos amigos.",
]
# crime, acidente e tragédia: nada de "boa leitura"
ENVIADO_SERIO = [
    "A matéria completa está no seu direct.",
    "Mandamos os detalhes no seu direct.",
    "Já está no seu direct. Obrigado por acompanhar.",
    "Enviamos a matéria no seu direct.",
]
SERIO = re.compile(r"pol[íi]cia|pres[oa]\b|prende|crime|tr[áa]fico|acidente|colis|capot|atropel|assalt|roub|furt|mort[eoa]|morre|matou|"
                   r"assassin|homic|feminic|viol[êe]n|agred|abus|estupr|inc[êe]ndio|racis|v[íi]tima|desaparec|ferid", re.I)
NAO_ENVIADO = [
    "Tentei te mandar no direct, mas o Instagram não deixou. {onde}",
    "Seu direct não aceitou a mensagem. {onde}",
    "Não consegui enviar no seu direct. {onde}",
]
PERGUNTA_ROBO = re.compile(r"\b(?:[ée]|s[ãa]o|voc[êe]s?|isso)\b[^.!?]{0,25}\b(?:rob[ôo]s?|bot|autom[áa]tic[oa]s?|intelig[êe]ncia artificial|uma ia)\b[^.!]{0,15}\?", re.I)
E_AUTOMATICO = "Sim, as respostas por aqui são automáticas. A redação acompanha os comentários."
TOM = (
    "\nTOM DAS RESPOSTAS: escreva como alguém da redação que leu o comentário. Pegue uma palavra ou ideia do que a pessoa "
    "disse e responda a ela, em uma ou duas frases curtas, simples, do jeito que se fala. Nada de frase de atendimento "
    "('agradecemos o contato', 'ficamos felizes', 'estamos à disposição', 'obrigado pelo carinho'). Não comece sempre "
    "com 'Obrigado' ou 'Que bom'. No máximo uma em cada quatro respostas leva emoji. Não repita "
    "as RESPOSTAS RECENTES nem o começo delas.\n"
    "LIMITES: só afirme o que está no texto da matéria. Nunca elogie, critique nem avalie polícia, político, partido, justiça ou "
    "suspeito: se o comentário fizer isso, agradeça só por acompanhar, sem tomar lado e sem emoji (ex.: 'Valeu por acompanhar o "
    "caso com a gente.'). Se a resposta à pergunta não estiver no texto, diga que essa informação não foi divulgada até agora "
    "e não prometa que ela está na matéria. Se perguntarem se é robô ou atendimento automático, diga a verdade: 'Sim, as "
    "respostas por aqui são automáticas. A redação acompanha os comentários.' Nunca negue.")


def escolher(lista, usadas):
    livres = [t for t in lista if t not in usadas] or lista
    return random.choice(livres)


def enviado(titulo, falecimento, usadas):
    lista = ENVIADO_FALECIMENTO if falecimento else ENVIADO_SERIO if SERIO.search(titulo or "") else ENVIADO
    return escolher(lista, usadas)
