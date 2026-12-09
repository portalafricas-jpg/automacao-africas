"""Monta, a partir de uma ficha, tudo o que uma pauta de assessoria nova precisa (Fase 2, 09/12/2026):
1) matéria pronta em materias/prontas/<slug>.json (entra na fila do painel com as fotos; Washington aprova em lote);
2) fotos reduzidas em assets/materias/<slug>/;
3) página da assessoria (assessorias/paginas-novas.json; o formulario-publicar.yml modo paginas-kv grava no Cloudflare),
   com o pedido: vídeo-convite (evento futuro) ou entrevista (6 perguntas);
4) texto 1 aprovado em emails/aguardando-site/ (sai sozinho quando a matéria aparecer no RSS geral do site).
Uso: python ferramentas/materia_assessoria.py ficha.json
Ficha: slug, titulo, linha_fina, corpo_html (use {FOTO2}, {FOTO3}... para as fotos do meio), categoria, fotos (caminhos
locais, a 1ª é a capa), credito, assessoria{email,nome,saudacao}, artista, pedido (convite|entrevista), evento, fala,
perguntas, assinatura, fotos_texto (frase do texto 1 sobre as fotos recebidas), secao (nome da seção no site).
"""
import html
import json
import os
import re
import secrets
import sys
import unicodedata

from PIL import Image, ImageOps

PASTA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
FORM = "https://formulario-africas.africasplay.workers.dev"
CAD, PASSO = "https://africas.com.br/cadastrar", "https://canva.link/dhdb9w5np8okd5p"


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def main(arq):
    f = json.load(open(arq, encoding="utf-8"))
    s = f["slug"]
    pasta_fotos = os.path.join(PASTA, "assets", "materias", s)
    os.makedirs(pasta_fotos, exist_ok=True)
    urls = []
    for i, cam in enumerate(f["fotos"], 1):
        im = ImageOps.exif_transpose(Image.open(cam)).convert("RGB")
        im.thumbnail((1600, 1600))
        nome = f"{s}-{i}.jpg"
        im.save(os.path.join(pasta_fotos, nome), "JPEG", quality=85, optimize=True)
        urls.append(f"{RAW}assets/materias/{s}/{nome}")
    corpo = f["corpo_html"]
    for i, u in enumerate(urls[1:], 2):
        corpo = corpo.replace("{FOTO%d}" % i, f'<figure><img src="{u}" alt="{html.escape(f.get("alt", f["titulo"]))}"><figcaption>{html.escape(f["credito"])}</figcaption></figure>')
    m = {"titulo": f["titulo"], "linha_fina": f["linha_fina"], "corpo_html": corpo, "categoria": f["categoria"],
         "imagem": urls[0], "credito_imagem": f["credito"], "publicar_em": "", "fotos_extras": urls[1:],
         "assessoria": {"email": f["assessoria"]["email"], "nome": f["assessoria"]["nome"], "empresa": f["assessoria"].get("empresa", f["assessoria"]["nome"])},
         "pendente": [], "origem": "triagem 09/12 (assessoria nova, primeira pauta)"}
    os.makedirs(os.path.join(PASTA, "materias", "prontas"), exist_ok=True)
    json.dump(m, open(os.path.join(PASTA, "materias", "prontas", f"{s}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    link = "https://www.africas.com.br/noticia/" + slug(f["titulo"])
    token = secrets.token_urlsafe(10).replace("-", "x").replace("_", "y")[:14]
    pn_arq = os.path.join(PASTA, "assessorias", "paginas-novas.json")
    pn = json.load(open(pn_arq, encoding="utf-8"))
    pn.append({"token": token, "dados": {"nome": f["assessoria"]["saudacao"], "assessoria": f["assessoria"]["nome"],
                                         "email": f["assessoria"]["email"], "materia": f["titulo"], "artista": f.get("artista", ""),
                                         "link": link, "redes": ["instagram", "facebook", "threads", "youtube"],
                                         "pedido": f["pedido"], "evento": f.get("evento", ""), "fala": f.get("fala", ""),
                                         "perguntas": f.get("perguntas", [])}})
    json.dump(pn, open(pn_arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pag, rec = f"{FORM}/?t={token}", f"{FORM}/recusar?t={token}&tipo=sem_interesse"
    if f["pedido"] == "convite":
        pedido = f"🎤 Um vídeo curto de {f.get('artista') or 'vocês'} convidando o público do Áfricas para {f.get('evento') or 'o evento'}, com o celular em pé, de 20 a 60 segundos. A sugestão de fala está na página."
    else:
        pedido = "🎙️ Uma entrevista em vídeo para o nosso canal no YouTube. As perguntas sugeridas e o jeito de gravar estão na página."
    t = f"""Olá, {f['assessoria']['saudacao']}!

A matéria "{f['titulo']}" já está no ar no site e no app Áfricas Play, que passou de 5 mil downloads, na seção {f.get('secao', f['categoria'].capitalize())}:
{link}

Agora queremos levar a pauta para as nossas redes, e fazer bonito. Para isso, precisamos de vocês:

📸 {f['fotos_texto']} Elas vão virar carrossel no Instagram e no Facebook e um vídeo para o nosso canal no YouTube.
🎥 Vídeos em arquivo original, sem editar: em pé para Reels e Shorts, deitado para o YouTube.
{pedido}

Tudo é enviado por esta página, feita para vocês, onde também dá para escolher as redes e o collab no Instagram:
👉 {pag}

Aguardamos o envio pela página em até 24 horas. Quanto mais material, mais espaço a pauta ganha nas redes.

Nas próximas pautas, vocês mesmos podem publicar na nossa plataforma, quando quiserem e de graça:
Cadastro 👉 {CAD}
Passo a passo 👉 {PASSO}

👉 Não temos interesse: {rec}
Se não quiser mais receber esses e-mails, é só nos avisar.

Um abraço,
{f['assinatura']} | Equipe Áfricas Play
redacao@africas.com.br · WhatsApp (11) 95606-0503"""
    h = "\n".join("<p>" + "<br>".join(html.escape(l) for l in b.split("\n")) + "</p>" for b in t.split("\n\n"))
    for u in (link, pag, rec, CAD, PASSO):
        h = h.replace(html.escape(u), f'<a href="{html.escape(u)}">{html.escape(u)}</a>')
    os.makedirs(os.path.join(PASTA, "emails", "aguardando-site"), exist_ok=True)
    json.dump({"para": f["assessoria"]["email"], "assunto": f"{f['assessoria']['saudacao'][0].upper() + f['assessoria']['saudacao'][1:]}, a pauta de {f.get('artista') or 'vocês'} já está no Áfricas",
               "texto": t, "html": h, "assinatura": f["assinatura"], "aguardar_link": link, "token": token},
              open(os.path.join(PASTA, "emails", "aguardando-site", f"2026-12-09-{s}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Pronto:", s, "|", link, "|", pag)


if __name__ == "__main__":
    main(sys.argv[1])
