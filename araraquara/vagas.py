"""Araraquara News: página única de vagas do dia + carrossel (22/12/2026, layout aprovado pelo Washington).

1) lê o e-mail "Alertas de vagas do Google" (últimos 3 dias, sem repetir vaga que já saiu em 10 dias);
2) o Claude arruma os nomes, separa por área e descarta vaga sem empresa identificada (nada é inventado);
3) quando a empresa tem página de carreiras na Gupy, só entra a vaga que está lá, com o link direto da candidatura;
   nas outras, o botão abre a busca de vagas do Google já com o cargo e a empresa;
4) monta a matéria (cada vaga com o seu botão) e as telas do carrossel. Quem comenta APP recebe o link desta página.
Liga e desliga em araraquara/vagas-config.json. Teste sem publicar: python araraquara/vagas.py teste
"""
import email
import html
import imaplib
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.dirname(AQUI)
sys.path[:0] = [PASTA, AQUI, os.path.join(PASTA, "ferramentas")]

SP = timezone(timedelta(hours=-3))
ARQ_CONFIG = os.path.join(AQUI, "vagas-config.json")
ARQ_FEITAS = os.path.join(AQUI, "estado", "vagas-feitas.json")
ARQ_FILA = os.path.join(AQUI, "estado", "fila-pronta-sesc.json")
MINIMO, MAXIMO, HORA = 4, 12, "08:10"   # entra no site logo cedo para o carrossel sair por volta das 9h (Washington, 22/12/2026)
CAPAS = ["1UloXz7K2sdcfdMg2lSLP_L1S65jeIHM8", "18wOhhRr9aGsi3cNLoXnhTjKNYcxdGS5s", "1Qgex6LSXMSaH6V4ERwKJ2lLn6Z3CkNbM",
         "1qCjPyTCYP7HQZAlH5w2LBgKc8Q6gqNUQ", "14r5aYM81_U3jZdy-xHf1-faSBxtdVzpB", "1eFeinjuRUJQjFJMZt1rbYsKLWjtXGm99",
         "1QXQx_KD3A8XmgAMqQ4JH5mflsMujr_E9"]   # uma por dia da semana (biblioteca, já conferidas)
GUPY = {"assai": "assai", "piracanjuba": "piracanjuba"}   # empresas com página que abre para o robô
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}


# sites e agências que anunciam sem dizer quem contrata: nunca entram
SEM_EMPRESA = re.compile(r"jobbol|caderno nacional|lab vagas|confidencial|empresa parceira|nao informad", re.I)


def norm(t):
    t = unicodedata.normalize("NFD", (t or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


def ler(arq, padrao):
    try:
        with open(arq, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def gravar(arq, d):
    with open(arq, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def do_alerta(dias=3):
    m = imaplib.IMAP4_SSL("imap.gmail.com")
    m.login(os.environ["GMAIL_CONTA"], os.environ["GMAIL_SENHA_APP"].replace(" ", "").strip())
    m.select("INBOX", readonly=True)
    desde = (datetime.now() - timedelta(days=dias)).strftime("%d-%b-%Y")
    _, d = m.search(None, f'(FROM "notify-noreply@google.com" SINCE {desde})')
    vagas, vistas = [], set()
    for i in reversed(d[0].split()):
        msg = email.message_from_bytes(m.fetch(i, "(BODY.PEEK[])")[1][0][1])
        for p in msg.walk():
            if p.get_content_type() != "text/html":
                continue
            h = p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "replace")
            for bloco in re.findall(r"<a[^>]+href=[^>]*>(.*?)</a>", h, re.S):
                t = [html.unescape(x).strip() for x in re.split(r"<[^>]+>", bloco) if html.unescape(x).strip()]
                v = next((k for k, x in enumerate(t) if x.startswith("via ")), None)
                if v is None or v < 3 or "araraquara" not in t[v - 1].lower():
                    continue
                cargo, empresa = t[v - 3], t[v - 2]
                chave = norm(cargo + " " + empresa)
                if chave not in vistas:
                    vistas.add(chave)
                    vagas.append({"cargo": cargo, "empresa": empresa, "via": t[v][4:], "tipo": t[v + 2] if len(t) > v + 2 else "", "chave": chave})
    m.logout()
    return vagas


FERRAMENTA = {"name": "vagas", "description": "Organiza as vagas do dia.", "input_schema": {"type": "object", "properties": {
    "vagas": {"type": "array", "items": {"type": "object", "properties": {
        "n": {"type": "integer", "description": "número da vaga na lista"},
        "entra": {"type": "boolean"},
        "cargo": {"type": "string", "description": "nome do cargo limpo, até 45 caracteres"},
        "empresa": {"type": "string", "description": "nome conhecido da empresa, sem slogan nem razão social, até 32 caracteres"},
        "area": {"type": "string", "enum": ["Comércio e atendimento", "Escritório", "Indústria e manutenção", "Saúde e educação", "Outras áreas"]},
        "selo": {"type": "string", "enum": ["", "ESTÁGIO", "APRENDIZ", "VAGA PARA PCD"]}},
        "required": ["n", "entra", "cargo", "empresa", "area", "selo"]}},
    "destaques": {"type": "array", "maxItems": 3, "items": {"type": "integer"}, "description": "n das 3 vagas de empresas mais conhecidas do público, de empresas diferentes"}},
    "required": ["vagas", "destaques"]}}
INSTRUCAO = """Você organiza as vagas de emprego de Araraquara para o Araraquara News. Use só o que está na lista: não invente salário,
requisito, quantidade nem empresa. Limpe o nome do cargo (sem cidade, sem código, sem caixa alta, com acento) e o da empresa.
entra = false quando a "empresa" for só um site ou agência que não diz quem contrata (ex.: Caderno Nacional, Jobbol, Lab Vagas,
Confidencial), quando a vaga for em outra cidade, repetida, banco de talentos, ou tiver sinal de golpe (ganho fácil, renda extra)."""


def da_gupy(empresa, cache={}):
    """Vagas de Araraquara na página da empresa: lista, ou None se a empresa não tem página conhecida ou ela não abriu."""
    slug = next((s for k, s in GUPY.items() if k in norm(empresa)), None)
    if not slug:
        return None
    if slug not in cache:
        cache[slug] = None
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://{slug}.gupy.io/", headers=UA), timeout=25) as r:
                x = r.read().decode("utf-8", "replace")
            achadas = []

            def anda(o):
                if isinstance(o, dict):
                    if o.get("title") and o.get("id") and "workplace" in o and "araraquara" in json.dumps(o, ensure_ascii=False).lower():
                        achadas.append({"cargo": o["title"], "link": f"https://{slug}.gupy.io/jobs/{o['id']}"})
                    for v in o.values():
                        anda(v)
                elif isinstance(o, list):
                    for v in o:
                        anda(v)
            anda(json.loads(re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', x, re.S).group(1)))
            cache[slug] = achadas
        except Exception as e:
            print(f"  página da empresa {slug} não abriu ({type(e).__name__})")
    return cache[slug]


def palavras(t):
    return {w for w in norm(t).split() if w not in {"a", "o", "de", "do", "da", "e", "em", "sp", "araraquara"}}


def por_link(v):
    lista = da_gupy(v["empresa"])
    if lista is None:
        q = urllib.parse.quote_plus(f"{v['cargo']} {v['empresa']} Araraquara")
        return dict(v, link=f"https://www.google.com/search?q={q}&udm=8", direto=False)
    certa = next((g for g in lista if palavras(v["cargo"]) <= palavras(g["cargo"]) or palavras(v["cargo_original"]) <= palavras(g["cargo"])), None)
    if not certa:
        print(f"  fora: {v['cargo']} ({v['empresa']}) não está mais na página da empresa")
        return None
    return dict(v, link=certa["link"], direto=True)


def escolher(brutas):
    import robo
    pedido = "\n".join(f"{i}. {v['cargo']} | empresa: {v['empresa']} | tipo: {v['tipo']}" for i, v in enumerate(brutas))
    r = robo.enviar_claude(INSTRUCAO, pedido, FERRAMENTA, max_tokens=4000)
    prontas = []
    for x in r.get("vagas") or []:
        if not x.get("entra") or not 0 <= x.get("n", -1) < len(brutas):
            continue
        b = brutas[x["n"]]
        if SEM_EMPRESA.search(norm(b["empresa"])):
            continue
        if not (palavras(x["empresa"]) & palavras(b["empresa"]) or norm(x["empresa"]) in norm(b["empresa"])):
            continue      # empresa que não está no alerta não entra
        v = por_link({"cargo": x["cargo"].strip(), "cargo_original": b["cargo"], "empresa": x["empresa"].strip(), "area": x["area"], "selo": x["selo"], "via": b["via"],
                      "chave": b["chave"], "destaque": x["n"] in (r.get("destaques") or [])})
        if v:
            prontas.append(v)
    ordem = ["Comércio e atendimento", "Escritório", "Indústria e manutenção", "Saúde e educação", "Outras áreas"]
    return sorted(prontas[:MAXIMO], key=lambda v: ordem.index(v["area"]))


def titulo(vagas):
    nomes = list(dict.fromkeys(v["empresa"] for v in sorted(vagas, key=lambda v: -int(v["destaque"]))))
    for q in (3, 2, 1):
        n = nomes[:q]
        t = f"{len(vagas)} vagas de emprego em Araraquara: {', '.join(n[:-1]) + ' e ' + n[-1] if len(n) > 1 else n[0]}"
        if len(t) <= 70:
            return t
    return f"{len(vagas)} vagas de emprego em Araraquara"


def corpo(vagas):
    e = html.escape
    areas = [a.lower() for a in dict.fromkeys(v["area"] for v in vagas)]
    em = "; ".join(areas[:-1]) + "; e " + areas[-1] if len(areas) > 1 else areas[0]
    c = [f"<p>Esta lista reúne {len(vagas)} vagas anunciadas em Araraquara, com oportunidades em {em}. "
         "Toque no botão de cada vaga para ver os requisitos e se candidatar.</p>"]
    area = ""
    for v in vagas:
        if v["area"] != area:
            area = v["area"]
            c.append(f"<h2>{e(area)}</h2>")
        selo = f" ({v['selo'].capitalize().replace('pcd', 'PCD')})" if v["selo"] else ""
        texto = "Candidatar-se no site da empresa" if v["direto"] else "Ver a vaga e se candidatar"
        c.append(f'<p><strong>{e(v["cargo"])}</strong>{selo}<br>{e(v["empresa"])}<br>'
                 f'<a href="{e(v["link"], quote=True)}" target="_blank" rel="nofollow noopener" style="display:inline-block;color:#dc1e26;border:2px solid #dc1e26;'
                 f'padding:8px 16px;border-radius:8px;font-weight:bold;text-decoration:underline">👉 {texto}</a></p>')
    c.append("<h2>Antes de se candidatar</h2><p>As vagas podem ser preenchidas a qualquer momento. A seleção é feita pelas empresas, "
             "não pelo Araraquara News. Desconfie de quem pede dinheiro para participar do processo seletivo.</p>")
    return "".join(c)


# ---------------------------------------------------------------- telas do carrossel (layout aprovado em 22/12/2026)
def foto_da_empresa(vagas):
    """(endereço, crédito, foco) da empresa mais conhecida que tem foto conferida; senão, a imagem de vagas do dia."""
    import fotos_empresas
    for v in sorted(vagas, key=lambda v: not v["destaque"]):
        f = fotos_empresas.da_empresa(v["empresa"])
        if f:
            v["destaque"] = 2      # a empresa da foto vem primeiro no título
            return f["id"], f["credito"], f["foco"]
    return CAPAS[datetime.now(SP).weekday()], "", 0.5


def telas(vagas, tit, foto_capa, destino, credito="", foco=0.5):
    import redes as R
    from PIL import Image, ImageDraw
    W, H, m, V = 1080, 1350, 80, R.COR_VERMELHO
    os.makedirs(destino, exist_ok=True)

    def base():
        i = Image.new("RGB", (W, H), R.COR_FUNDO)
        return i, ImageDraw.Draw(i)
    saida = []

    def guardar(i):
        saida.append(f"tela-{len(saida) + 1}.jpg")
        i.save(os.path.join(destino, saida[-1]), "JPEG", quality=90)
    # capa sem barra preta (Washington, 22/12/2026): foto da empresa mais conhecida, que escurece aos poucos até o título
    alt_foto = 930
    im = foto_capa.convert("RGB")
    esc = max(W / im.width, alt_foto / im.height)
    im = im.resize((round(im.width * esc) + 1, round(im.height * esc) + 1), Image.LANCZOS)
    x = min(max(round(im.width * foco - W / 2), 0), im.width - W)
    im = im.crop((x, 0, x + W, alt_foto))
    i, d = base()
    sombra = Image.new("L", (1, alt_foto), 255)
    for y in range(alt_foto):
        q = max(0, (y - alt_foto * 0.60) / (alt_foto * 0.40))
        sombra.putpixel((0, y), round(255 * (1 - q) ** 1.4))
    i.paste(im, (0, 0), sombra.resize((W, alt_foto)))
    d.rectangle((0, 0, W, 16), fill=V)
    numero, resto = tit.split(" em Araraquara", 1)
    numero = numero.replace(" de emprego", "")
    fn = R.fonte("extra", 150)
    d.text((m, 770), numero, font=fn, fill="white", stroke_width=2, stroke_fill=(0, 0, 0))
    d.rectangle((m, 965, m + 150, 975), fill=V)
    nomes = resto.lstrip(": ").strip()
    f, linhas = R.caber(d, f"em Araraquara{': ' + nomes if nomes else ''}", "extra", 68, W - 2 * m, 250)
    y = 1000
    for t in linhas:
        d.text((m, y), t, font=f, fill="white")
        y += f.size * 1.16
    d.text((m, H - 62), "Arraste para ver as vagas", font=R.fonte("media", 32), fill=R.COR_CINZA)
    if credito:
        fc = R.fonte("media", 22)
        d.text((W - 24 - d.textlength("Foto: " + credito, font=fc), 28), "Foto: " + credito, font=fc, fill="white", stroke_width=2, stroke_fill=(0, 0, 0))
    guardar(i)
    grupos = []
    for v in vagas:      # até 4 por tela, sem misturar áreas quando dá
        if grupos and grupos[-1][0] == v["area"] and len(grupos[-1][1]) < 4:
            grupos[-1][1].append(v)
        else:
            grupos.append((v["area"], [v]))
    juntos = []
    for a, vs in grupos:  # tela com uma vaga só junta com a anterior
        if juntos and (len(vs) == 1 or len(juntos[-1][1]) == 1) and len(juntos[-1][1]) + len(vs) <= 4:
            juntos[-1] = ("Mais oportunidades", juntos[-1][1] + vs)
        else:
            juntos.append((a, vs))
    for k, (a, vs) in enumerate(juntos):
        i, d = base()
        d.rectangle((0, 0, W, 16), fill=V)
        d.text((m, 70), "VAGAS EM ARARAQUARA", font=R.fonte("forte", 34), fill=V)
        fa, la = R.caber(d, a, "extra", 70, W - 2 * m, 84)
        d.text((m, 115), la[0], font=fa, fill="white")
        y, gap = 250, 26
        alt = min((H - 370 - gap * (len(vs) - 1)) // len(vs), 330)
        for v in vs:
            d.rounded_rectangle((m, y, W - m, y + alt), 24, fill=(32, 32, 32))
            d.rectangle((m, y + 28, m + 12, y + alt - 28), fill=V)
            fc, lc = R.caber(d, v["cargo"], "extra", 56, W - 2 * m - 90, alt - 120 - (44 if v["selo"] else 0))
            yy = y + (alt - len(lc) * fc.size * 1.12 - 58 - (54 if v["selo"] else 0)) / 2
            if v["selo"]:
                fz = R.fonte("forte", 28)
                d.rounded_rectangle((m + 50, yy, m + 82 + d.textlength(v["selo"], font=fz), yy + 42), 10, fill=V)
                d.text((m + 66, yy + 3), v["selo"], font=fz, fill="white")
                yy += 54
            for t in lc:
                d.text((m + 50, yy), t, font=fc, fill="white")
                yy += fc.size * 1.12
            d.text((m + 50, yy + 12), v["empresa"], font=R.fonte("media", 40), fill=(205, 205, 205))
            y += alt + gap
        d.text((m, H - 80), "Arraste para ver mais" if k < len(juntos) - 1 else "Digite APP e receba onde se candidatar", font=R.fonte("media", 34), fill=R.COR_CINZA)
        guardar(i)
    i = Image.open(os.path.join(AQUI, "assets", "tela-app-an.jpg")).convert("RGB")
    d = ImageDraw.Draw(i)
    d.rectangle((100, 380, W, 610), fill=R.COR_FUNDO)
    y = H * 0.30
    for t in ("Quer saber onde se", "candidatar?"):
        d.text((140, y), t, font=R.fonte("forte", 68), fill="white")
        y += 82
    guardar(i)
    return saida


def do_post(tit):
    """Usado pelo robô das redes: endereços das telas prontas da matéria de vagas com este título (ou None)."""
    import difflib
    posts = ler(ARQ_FEITAS, {}).get("posts", {})
    achado = difflib.get_close_matches(norm(tit), list(posts), 1, 0.9)      # aguenta um acento trocado no título
    f = posts[achado[0]] if achado else None
    return [f"https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/{f['pasta']}/{t}" for t in f["telas"]] if f else None


def main():
    teste = "teste" in sys.argv
    agora = datetime.now(SP)
    dia = f"{agora:%Y-%m-%d}"
    feitas = ler(ARQ_FEITAS, {"dias": [], "vagas": {}, "posts": {}, "tentativas": {}})
    if not teste:
        if not ler(ARQ_CONFIG, {}).get("ligado") or f"{agora:%H:%M}" < HORA or agora.hour >= 18 or dia in feitas["dias"] or feitas["tentativas"].get(dia, 0) >= 3:
            return
    corte = f"{agora - timedelta(days=10):%Y-%m-%d}"
    feitas["vagas"] = {k: d for k, d in feitas["vagas"].items() if d >= corte}
    brutas = [v for v in do_alerta() if v["chave"] not in feitas["vagas"]][:25]
    print(f"Vagas: {len(brutas)} novas no alerta.")
    if len(brutas) < MINIMO:
        return print("Vagas: poucas por enquanto; espera o próximo alerta.")
    if not teste:      # só conta tentativa quando gasta o Claude; com poucas vagas cedo, espera o alerta do dia chegar
        feitas["tentativas"] = {dia: feitas["tentativas"].get(dia, 0) + 1}
        gravar(ARQ_FEITAS, feitas)
    vagas = escolher(brutas)
    if len(vagas) < MINIMO:
        return print(f"Vagas: só {len(vagas)} com empresa e link confiáveis; juntam com as de amanhã.")
    foto, credito, foco = foto_da_empresa(vagas)
    tit = titulo(vagas)
    if teste:
        return print("@@@JSON " + json.dumps({"titulo": tit, "vagas": vagas}, ensure_ascii=False))
    import io
    import triagem_an as TA
    from PIL import Image
    with urllib.request.urlopen(urllib.request.Request(f"https://lh3.googleusercontent.com/d/{foto}", headers=UA), timeout=40) as r:
        capa = Image.open(io.BytesIO(r.read())).convert("RGB")
    rel = f"araraquara/materias/vagas-{dia}"
    if os.path.exists(os.path.join(PASTA, rel)):      # refeita no mesmo dia: pasta nova, para a foto não contar como repetida
        rel += f"-{agora:%H%M}"
    nomes = telas(vagas, tit, capa, os.path.join(PASTA, rel), credito, foco)
    capa.save(os.path.join(PASTA, rel, "foto-1.jpg"), "JPEG", quality=90)
    dest = ", ".join(dict.fromkeys(v["cargo"].lower() for v in vagas if v["destaque"])) or vagas[0]["cargo"].lower()
    m = {"titulo": tit, "linha_fina": f"Lista reúne vagas de {dest} e outras funções. Veja a empresa, a área e onde se candidatar em cada uma.",
         "corpo_html": corpo(vagas), "categoria": "cotidiano", "cidade_do_fato": "Araraquara", "tema_foto": "nenhum", "nota": 9, "prioridade": "alta",
         "publicar_em": "", "arrobas": [], "link_fonte": TA.SITE}
    pronta = TA.montar(m, [(TA.RAW + rel + "/foto-1.jpg", "")], credito or "Arquivo Araraquara News", None, f"vagas-{dia}", TA.SITE)
    pronta.update(fonte_nome="Vagas do Araraquara News", veiculo="site", serie_fixa=True)
    fila = ler(ARQ_FILA, [])
    fila.append(pronta)
    gravar(ARQ_FILA, fila[-100:])
    feitas["dias"] = (feitas["dias"] + [dia])[-30:]
    feitas["vagas"].update({v["chave"]: dia for v in vagas})
    feitas["posts"] = dict(list({**feitas["posts"], norm(tit): {"pasta": rel, "telas": nomes}}.items())[-20:])
    gravar(ARQ_FEITAS, feitas)
    print(f"Vagas: na fila com {len(vagas)} vagas: {tit}")


if __name__ == "__main__":
    main()
