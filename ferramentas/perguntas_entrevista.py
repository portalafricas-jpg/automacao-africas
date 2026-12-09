"""Perguntas de entrevista das páginas das assessorias: 6 por matéria (pedido do Washington, 09/12/2026, 18h51).

Para cada convite do grupo 1 da campanha (estado/campanha/convites.json), gera 6 perguntas a partir da matéria
(título e resumo do RSS geral do site), guarda na lista e regrava a página da assessoria no Cloudflare. As páginas
que já foram por e-mail passam a mostrar as 6 perguntas na hora, sem reenviar nada.
As perguntas são sugestões: a página avisa que dá para mudar, acrescentar e que não precisa responder todas.
Uso: python ferramentas/perguntas_entrevista.py
"""
import html
import json
import os
import re
import sys
import urllib.request

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PASTA)
ARQ = os.path.join(PASTA, "estado", "campanha", "convites.json")

FERRAMENTA = {"name": "perguntas", "description": "Perguntas de entrevista em vídeo para o canal do YouTube.",
              "input_schema": {"type": "object", "properties": {
                  "perguntas": {"type": "array", "items": {"type": "string"},
                                "description": "6 perguntas curtas, abertas e variadas (trajetória, processo, bastidores, público, significado, próximos passos), tiradas da matéria."}},
                  "required": ["perguntas"]}}


def rss_site():
    try:
        with urllib.request.urlopen("https://www.africas.com.br/noticias.xml", timeout=40) as r:
            xml = r.read().decode("utf-8", "replace")
    except Exception:
        return {}
    saida = {}
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        l = re.search(r"<link>(.*?)</link>", item, re.S)
        d = re.search(r"<description>(.*?)</description>", item, re.S)
        if l:
            txt = re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", " ", d.group(1) if d else "")
            saida[l.group(1).strip()] = re.sub(r"\s+", " ", html.unescape(txt)).strip()[:2500]
    return saida


def main():
    import robo as R
    import cloudflare_publicar as C
    est = json.load(open(ARQ, encoding="utf-8"))
    rss = rss_site()
    feitos = 0
    for it in est["itens"]:
        if it.get("grupo") != 1 or len(it.get("perguntas") or []) >= 6:
            continue
        pedido = f"Título: {it.get('titulo', '')}\nAssunto central: {it.get('artista', '')}\nTexto: {rss.get(it.get('link', ''), '(sem texto, use o título)')}"
        try:
            r = R.enviar_claude("Você ajuda a redação do Áfricas Play, portal de cultura e protagonismo negro. Use só o que está na matéria; não invente fatos.",
                                pedido, FERRAMENTA, max_tokens=700)
        except Exception as e:
            print("Falhou:", it.get("titulo", "")[:60], type(e).__name__)
            continue
        perg = [p.strip() for p in r.get("perguntas", []) if p and not re.search(r"unknown|<|>", p, re.I)][:6]
        if len(perg) < 5:
            print("Poucas perguntas, mantém as antigas:", it.get("titulo", "")[:60])
            continue
        it["perguntas"] = perg
        if it.get("pagina_gravada") and it.get("token"):
            art = (it.get("artista") or "").strip()
            art = "" if re.search(r"identificad|unknown|desconhecid", art, re.I) else art
            C.gravar_pagina(it["token"], {"nome": it.get("primeiro", ""), "assessoria": it.get("nome", ""), "email": it.get("email", ""),
                                          "materia": it.get("titulo", ""), "artista": art, "link": it.get("link", ""),
                                          "redes": ["instagram", "facebook", "threads", "youtube"],
                                          "pedido": it.get("pedido", "entrevista"), "fala": it.get("fala", ""),
                                          "perguntas": perg, "evento": it.get("nome_evento", "")})
        feitos += 1
        print(f"6 perguntas: {it.get('titulo', '')[:60]} (página {'regravada' if it.get('pagina_gravada') else 'ainda não enviada'})")
    json.dump(est, open(ARQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Pronto:", feitos, "matéria(s) com 6 perguntas.")


if __name__ == "__main__":
    main()
