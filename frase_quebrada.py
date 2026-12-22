"""Trava contra frase quebrada nas matérias (22/12/2026): anotação de rascunho do redator que escapou para o texto,
como "Com o homem, de 42 anos? não informado.". A frase inteira sai do título, da linha fina e do corpo. Vale para os dois portais."""
import re

QUEBRADA = re.compile(
    r"[^.!?<>]*\?\s*\(?(?:n[ãa]o (?:foi |est[áa] )?(?:informad|consta|divulgad)|sem informa[çc]|a confirmar|verificar)[^.!?<>]{0,80}[.!?]?\)?"
    r"|[^.!?<>]*\bn[ãa]o (?:consta|informado|informada) n[oa] (?:texto|fonte|original|mat[ée]ria original)[^.!?<>]*[.!?]?"
    r"|[^.!?<>]*\[(?:nome|idade|data|local|hor[áa]rio|inserir|completar|confirmar|verificar)[^\]<>]{0,40}\][^.!?<>]*[.!?]?"
    r"|(?:(?<=^)|(?<=[.!?>] )|(?<=>))(?:n[ãa]o informad[oa]|a confirmar)[.!?]", re.I)


def limpar(texto):
    novo = QUEBRADA.sub(" ", texto or "")
    if novo == (texto or ""):
        return texto
    novo = re.sub(r"<p>\s*</p>", "", novo)
    return re.sub(r"[ \t]{2,}", " ", novo).replace("<p> ", "<p>").replace(" </p>", "</p>").strip()


def limpar_materia(m, log=print):
    """Devolve a matéria sem as frases quebradas; se a linha fina ficar curta, ela sai do 1º parágrafo."""
    corpo, linha, titulo = (limpar(m.get(k) or "") for k in ("corpo_html", "linha_fina", "titulo"))
    if (corpo, linha, titulo) == tuple(m.get(k) or "" for k in ("corpo_html", "linha_fina", "titulo")):
        return m
    log("  Frase quebrada retirada (anotação de rascunho no texto).")
    if len(linha) < 40:
        linha = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", corpo.split("</p>")[0])).strip()[:350]
        linha = linha[:linha.rfind(".") + 1] or linha
    return dict(m, corpo_html=corpo or m.get("corpo_html"), linha_fina=linha, titulo=titulo or m.get("titulo"))
