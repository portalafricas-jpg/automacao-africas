"""Textos aprovados por Washington em 09/12/2026 (emails/modelos.md), montados pelo robô sem gastar API.
Texto 2 (lembrete da plataforma), texto 3 (cobrança, 3 versões) e texto 5 (pedido de fotos).
Assinatura em rodízio da equipe; na mesma conversa, sempre o mesmo nome.
"""
import hashlib
import html

EQUIPE = ["Thays Andrade", "Maria Andrade", "Washington Andrade", "Larissa Mariano", "Ricardo Martins", "Vitor Lúcio Andrade"]
CAD, PASSO = "https://africas.com.br/cadastrar", "https://canva.link/dhdb9w5np8okd5p"
FIM = "redacao@africas.com.br · WhatsApp (11) 95606-0503"


def assinatura(chave):
    """Sorteio fixo pela chave (e-mail da assessoria): a mesma assessoria recebe sempre do mesmo nome."""
    return EQUIPE[int(hashlib.sha1((chave or "").lower().encode()).hexdigest(), 16) % len(EQUIPE)]


def primeira_maiuscula(t):
    return t[:1].upper() + t[1:] if t else t


def para_html(texto, links=()):
    h = "\n".join("<p>" + "<br>".join(html.escape(l) for l in b.split("\n")) + "</p>" for b in texto.split("\n\n"))
    for u in links:
        if u:
            h = h.replace(html.escape(u), f'<a href="{html.escape(u)}">{html.escape(u)}</a>')
    return h


def texto2(nome, assunto_deles, assin):
    t = f"""Olá, {nome}!

Obrigado por mandar mais uma pauta para o Áfricas. As matérias das assessorias são publicadas por vocês mesmos na nossa plataforma. Assim ela entra no site e sai também nas nossas redes, em collab com o Instagram de vocês.

O cadastro é rápido e gratuito 👉 {CAD}
Passo a passo para cadastrar e publicar 👉 {PASSO}

Se vocês já fizeram o cadastro e estão esperando a liberação, é só responder este e-mail que a gente agiliza.

Um abraço,
{assin} | Equipe Áfricas Play
{FIM}"""
    assunto = assunto_deles if assunto_deles.lower().startswith("re:") else f"Re: {assunto_deles}"
    return assunto, t, para_html(t, (CAD, PASSO))


def texto5(nome, titulo, artista, pagina, recusa, assin):
    t = f"""Olá, {nome}!

Recebemos a pauta "{titulo}" e queremos publicar no site e no app Áfricas Play. Para a matéria ir ao ar, só falta uma coisa: fotos de {artista}.

Pela página feita para vocês, dá para mandar em poucos minutos:
📸 pelo menos 4 fotos, com o nome de quem aparece e o crédito;
🎥 vídeos em arquivo original, se tiverem;
🤝 o Instagram de vocês e os perfis para o collab.

👉 {pagina}

Assim que as fotos chegarem, a matéria vai ao ar.

Nas próximas pautas, vocês mesmos podem publicar na nossa plataforma, quando quiserem e de graça:
Cadastro 👉 {CAD}
Passo a passo 👉 {PASSO}

👉 Não temos interesse: {recusa}
Se não quiser mais receber esses e-mails, é só nos avisar.

Um abraço,
{assin} | Equipe Áfricas Play
{FIM}"""
    assunto = f"{primeira_maiuscula(nome)}, a pauta de {artista} pode entrar no Áfricas"
    return assunto, t, para_html(t, (pagina, recusa, CAD, PASSO))


_T3 = [
    ("Passando para lembrar: a matéria \"{titulo}\" já está no ar no site e no app Áfricas Play, e estamos segurando a ida para as redes para ela sair completa.",
     "Pela página de vocês dá para mandar, em poucos minutos:",
     "Aguardamos até amanhã neste horário. Depois disso, a pauta vai para as redes com o material que já temos, sem collab."),
    ("A matéria \"{titulo}\" segue no ar no site e no app Áfricas Play, e a ida para as redes está guardada esperando o material de vocês.",
     "Em poucos minutos, pela página de vocês, dá para enviar:",
     "Esperamos até amanhã, neste mesmo horário. Passado esse prazo, a pauta sai nas redes com o que já temos, sem collab."),
    ("Só um lembrete rápido: \"{titulo}\" já está publicada no site e no app Áfricas Play, e queremos levar a pauta para as redes do jeito certo, completa.",
     "É rápido, tudo pela página de vocês:",
     "O prazo vai até amanhã neste horário. Depois, a pauta segue para as redes com o material que temos, sem collab."),
]


def texto3(nome, titulo, pagina, assunto_texto1, assin, versao):
    a, b, c = _T3[(versao - 1) % 3]
    t = f"""Olá, {nome}!

{a.format(titulo=titulo)}

{b}
📸 mais fotos, com o nome de quem aparece;
🎥 vídeos em arquivo original, sem editar;
🤝 o Instagram de vocês e os perfis para o collab.

👉 {pagina}

{c}

Um abraço,
{assin} | Equipe Áfricas Play
{FIM}"""
    return f"Re: {assunto_texto1}", t, para_html(t, (pagina,))
