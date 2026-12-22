"""Comente APP do Araraquara News (13/12/2026, pedido do Washington): igual ao Áfricas Play.
APP -> link da matéria no direct + resposta no comentário; elogio/pergunta -> resposta; crítica -> aviso;
ofensa/spam -> esconde. Os posts do Instagram @araraquara_news (hoje feitos pelo dlvr.it) são lidos direto da
conta; o link da matéria vem do RSS do site, achado pelo título (1ª linha da legenda)."""
import json, os, re, sys, tempfile, unicodedata
from datetime import datetime, timedelta, timezone
import requests
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import comentarios as c

IG_USUARIO = "araraquara_news"
SITE = "https://www.araraquaranews.com.br"
FEEDS = [SITE + "/noticias.xml", "https://araraquaranews.com.br/noticias.xml", SITE + "/rss", SITE + "/feed"]
PERFIL = "https://www.instagram.com/araraquara_news/"


def chave_da_conta():
    usuario = (os.environ.get("META_USER_TOKEN") or "").strip()
    r = requests.get(c.API + "me/accounts", timeout=60, params={
        "access_token": usuario, "limit": 100, "fields": "id,name,access_token,instagram_business_account{id,username}"}).json()
    for p in r.get("data", []):
        ig = p.get("instagram_business_account") or {}
        if (ig.get("username") or "").lower() == IG_USUARIO:
            return p["access_token"], p["id"], ig["id"]
    raise SystemExit("A chave da Meta não alcança o Instagram @araraquara_news.")


def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(ch for ch in t if not unicodedata.combining(ch))).strip()


def materias_do_site():
    for u in FEEDS:
        try:
            x = requests.get(u, timeout=30, headers={"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"}).content.decode("utf-8", "replace")
        except Exception:
            continue
        itens = re.findall(r"<item>(.*?)</item>", x, re.S)
        if itens:
            out = []
            for it in itens:
                t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
                l = re.search(r"<link>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</link>", it, re.S)
                if t and l:
                    out.append((norm(t.group(1)), l.group(1).strip()))
            c.log(f"RSS do site: {u} ({len(out)} matérias)")
            return out
    c.log("RSS do site do Araraquara News não encontrado: o direct leva para a página inicial.")
    return []


def achar_link(titulo, materias):
    n = norm(titulo)
    for t, l in materias:
        if t and (t == n or t.startswith(n[:60]) or n.startswith(t[:60])):
            return l
    palavras = set(n.split())
    melhor = max(materias, key=lambda m: len(palavras & set(m[0].split())), default=None)
    if melhor and len(palavras & set(melhor[0].split())) >= max(4, len(palavras) * 0.7):
        return melhor[1]
    return pelo_endereco(titulo)


def pelo_endereco(titulo):
    """O site monta o endereço pelo título (/noticia/titulo-em-minusculas). Só usa se a página existir."""
    slug = re.sub(r"\s+", "-", norm(titulo.replace("ª", "").replace("º", ""))).strip("-")
    if not slug:
        return ""
    u = f"{SITE}/noticia/{slug}"
    try:
        if requests.get(u, timeout=20, headers={"User-Agent": "Mozilla/5.0 (robo-araraquara-news)"}).status_code == 200:
            return u
    except Exception:
        pass
    return ""


ZAP_VENDA = "https://wa.me/5516997907987?text=" + quote("Olá! Vi o vídeo no Instagram do Araraquara News e quero divulgar minha loja.")


def mensagem_direct(post):
    """Cartão com foto da matéria. "Baixar o app" entra como 2º botão quando o app do Araraquara News sair nas lojas."""
    if post.get("venda"):      # campanha "Comente LOJA": leva direto ao WhatsApp do Washington
        botoes = [("Falar no WhatsApp", ZAP_VENDA), ("Ver o site", c.com_utm(SITE, "venda"))]
        texto = "Que bom que você quer divulgar a sua loja no Araraquara News! Toque no botão abaixo e fale com a gente para receber todas as informações."
        return c.caixa(texto, botoes), c.caixa(texto, botoes[:1])
    tem_link = post["link"] != SITE
    botoes = [("Ler a matéria" if tem_link else "Abrir o site", c.com_utm(post["link"], "materia"))]
    botoes.append(("Seguir", PERFIL))
    if tem_link:
        botoes.append(("Visitar o site", c.com_utm(SITE, "site")))
    if c.e_falecimento(post):
        return c.caixa(f"Aqui estão as informações divulgadas:\n\n{post['titulo']}", botoes[:1]), c.caixa(post["titulo"], botoes[:1])
    foto = c.foto_da_materia(post["link"]) if tem_link else ""
    return (c.cartao(post["titulo"], "Aqui está a matéria completa. Siga e receba as próximas!", botoes, foto),
            c.caixa(f"Aqui está a matéria completa:\n\n{post['titulo']}", botoes))


def main():
    c.TOKEN, c.PAGINA, c.IG = chave_da_conta()
    c.ARQ_VISTOS = os.path.join(c.PASTA, "cache", "comentarios-vistos-an.json")
    c.ONDE_ACHAR = "A matéria está em araraquaranews.com.br"
    c.INSTRUCAO = c.INSTRUCAO.replace("do Áfricas Play, portal de jornalismo negro", "do Araraquara News, portal de notícias de Araraquara e região")
    # Regra fixa de falecimento (carta do Washington, 16/12/2026)
    c.INSTRUCAO += (
        "\nREGRA DE FALECIMENTO (post sobre morte, velório, sepultamento ou nota de pesar): NUNCA responda sobre a causa "
        "da morte (não confirme, não negue, não especule, mesmo que esteja na matéria). Se perguntarem a causa, responda: "
        "'Entendemos sua pergunta, mas a causa do falecimento é uma informação de responsabilidade da família. Para "
        "consultar as informações divulgadas sobre a despedida, escreva APP e enviaremos o link da matéria.' Se "
        "perguntarem velório, sepultamento, enterro ou horário, NÃO dê horário nem endereço: responda 'Para receber as "
        "informações sobre o velório e o sepultamento, escreva APP e enviaremos o link da matéria.' Condolências: "
        "classifique como elogio e responda curto e respeitoso, sem emoji alegre (ex.: 'Sentimos muito pela perda.'). "
        "Nada de promessa de novas informações nem de boato.")
    c.mensagem_direct = mensagem_direct
    c.PERFIL, c.PERFIL_NOME, c.ARROBA = PERFIL, "araraquara", "@araraquara_news"
    limite = datetime.now(timezone.utc) - timedelta(hours=c.HORAS_OLHANDO)
    midias = c.meta("GET", f"{c.IG}/media", {"fields": "id,caption,permalink,timestamp,comments_count", "limit": "60"}).get("data", [])
    # posts de campanha continuam sendo respondidos depois de saírem da lista dos 60 últimos
    try:
        campanha = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "campanhas-ig.json"), encoding="utf-8"))["posts"]
    except Exception:
        campanha = []
    for i in campanha:
        if i not in [m["id"] for m in midias]:
            try:
                midias.append(c.meta("GET", i, {"fields": "id,caption,permalink,timestamp,comments_count"}))
            except Exception as e:
                c.log(f"Post de campanha {i} não foi lido ({str(e)[:80]})")
    materias = materias_do_site()
    try:
        POSTS_ROBO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "estado", "redes-an.json"), encoding="utf-8"))
        TITULOS = {l: f.get("titulo") for l, f in POSTS_ROBO.get("materias", {}).items()}   # título inteiro no cartão
        POSTS_ROBO = POSTS_ROBO.get("posts_ig", {})
    except Exception:
        POSTS_ROBO, TITULOS = {}, {}
    posts = []
    for m in midias:
        quando = datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if quando < limite and m["id"] not in campanha:
            continue
        titulo = (m.get("caption") or "").strip().split("\n")[0][:200] or "Araraquara News"
        # posts feitos pelo robô das redes (redes_an.py): o link vem da ficha do post, nunca de palpite
        link = POSTS_ROBO.get(m["id"]) or achar_link(titulo, materias) or SITE
        titulo = TITULOS.get(link) or titulo
        posts.append({"ig_media": m["id"], "publicado_em": quando.isoformat(), "titulo": titulo,
                      "link": link, "ig_link": m.get("permalink", ""), "sem_comentario": m.get("comments_count") == 0})
        if m["id"] in campanha or "comente loja" in (m.get("caption") or "").lower():
            posts[-1].update(venda=True, link=SITE, fala="Enviamos as informações no seu direct! Se não aparecer, olhe em Solicitações de mensagens.")
            posts[-1]["publicado_em"] = max(quando, datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    achados = sum(p["link"] != SITE for p in posts)
    c.log(f"{len(posts)} posts do @araraquara_news nas últimas {c.HORAS_OLHANDO} h; link da matéria achado em {achados}.")
    arq = os.path.join(tempfile.gettempdir(), "posts-an.json")
    json.dump(posts, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
    c.ARQ_POSTS = arq
    try:
        ligado = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "comente-app-an.json"))).get("ligado")
    except Exception:
        ligado = False
    if not ligado:
        for p in posts[:8]:
            c.log(f"  {p['titulo'][:70]} -> {p['link']}")
        return
    c.main()


if __name__ == "__main__":
    main()
