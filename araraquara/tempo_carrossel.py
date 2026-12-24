# Previsão do tempo de Araraquara (4 telas aprovadas em 23/12/2026): grava a matéria no RSS do site.
# O redes_an.py publica o carrossel nas redes quando a matéria entra no site (função do_post).
import json, os, shutil, sys
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageOps
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import tempo as T

W, H = 1080, 1350
VERMELHO = (200, 30, 40); AMARELO = (245, 197, 24); BRANCO = (255, 255, 255); CINZA = (225, 225, 225)
RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/"
ARQ_FEITO = os.path.join(AQUI, "estado", "tempo-feito.json")
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

def data_curta(dia):
    d = datetime.strptime(dia, "%Y-%m-%d")
    return f"{d.day} {MESES[d.month - 1]}"

def fundo(ara):
    p = ara["chuva_prob"]
    nome = "chuva" if p >= 70 else ("nublado" if p >= 40 else "sol")
    arq = os.path.join(RAIZ, "tempo", "fotos", f"{nome}-1.jpg")
    if not os.path.exists(arq):
        arq = os.path.join(RAIZ, "tempo", "fundos", "nublado.jpg")
    im = ImageOps.fit(Image.open(arq).convert("RGB"), (W, H), Image.LANCZOS).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(H // 2, H):
        gd.line([(0, y), (W, y)], fill=(0, 0, 0, int(210 * (y - H // 2) / (H // 2))))
    im = Image.alpha_composite(im, g)
    im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), 0.25).convert("RGBA")
    return im

def faixa(d, txt):
    s = 90
    while True:
        fn = T.fonte("Bold", s); l, t, r, b = fn.getbbox(txt)
        if r - l <= 840 or s < 40: break
        s -= 2
    d.rectangle([80, 90, 1000, 90 + (b - t) + 60], fill=VERMELHO)
    d.text(((540) - (r - l) // 2 - l, 120 - t), txt, font=fn, fill=BRANCO)

def centro(d, y, t, fn, cor=BRANCO):
    d.text(((W - d.textlength(t, font=fn)) / 2, y), t, font=fn, fill=cor)

def telas(ara, regiao, dia_extenso, pasta):
    os.makedirs(pasta, exist_ok=True)
    # 1. capa
    im = fundo(ara); d = ImageDraw.Draw(im)
    faixa(d, dia_extenso)
    d.text((60, 520), f"{ara['max']}°", font=T.fonte("ExtraBold", 460), fill=BRANCO)
    d.text((80, 1080), "CHANCE DE CHUVA", font=T.fonte("Medium", 40), fill=CINZA)
    d.text((80, 1120), f"{ara['chuva_prob']}%", font=T.fonte("Bold", 150), fill=BRANCO)
    d.text((80, 1290), f"Araraquara · {ara['texto'].lower()} · mín {ara['min']}°", font=T.fonte("Medium", 40), fill=CINZA)
    im.convert("RGB").save(os.path.join(pasta, "1.jpg"), quality=92)
    # 2. manhã, tarde e noite
    im = fundo(ara); d = ImageDraw.Draw(im)
    faixa(d, dia_extenso)
    for k, (nome, rot) in enumerate((("manha", "Manhã"), ("tarde", "Tarde"), ("noite", "Noite"))):
        y = 330 + k * 300; h = ara["horas"][nome]
        d.rounded_rectangle([80, y, 1000, y + 260], radius=36, fill=(20, 20, 20), outline=AMARELO, width=3)
        d.text((130, y + 50), rot, font=T.fonte("Bold", 70), fill=AMARELO)
        d.text((130, y + 150), f"chuva {h['chuva']}%", font=T.fonte("Medium", 44), fill=CINZA)
        t = f"{h['temp']}°"
        d.text((960 - d.textlength(t, font=T.fonte("Bold", 140)), y + 50), t, font=T.fonte("Bold", 140), fill=BRANCO)
    im.convert("RGB").save(os.path.join(pasta, "2.jpg"), quality=92)
    # 3. região: cidade, mín, máx, chuva
    im = fundo(ara); d = ImageDraw.Draw(im)
    faixa(d, "NA REGIÃO")
    cols = {"cidade": 120, "min": 480, "max": 650, "chuva": 800}
    for k, t in {"cidade": "cidade", "min": "mín", "max": "máx", "chuva": "chuva"}.items():
        d.text((cols[k], 300), t, font=T.fonte("Medium", 38), fill=CINZA)
    for k, c in enumerate(regiao[:4]):
        y = 370 + k * 200
        d.rounded_rectangle([80, y, 1000, y + 160], radius=30, fill=(20, 20, 20))
        nome, tam = c["cidade"], 54
        if d.textlength(nome, font=T.fonte("Bold", tam)) > 340:      # nome longo vai em duas linhas, sem invadir a coluna
            nome, tam = nome.replace(" ", "\n", 1), 46
        d.multiline_text((120, y + 85), nome, font=T.fonte("Bold", tam), fill=BRANCO, anchor="lm", spacing=0)
        d.text((480, y + 50), f"{c['min']}°", font=T.fonte("Bold", 54), fill=CINZA)
        d.text((650, y + 50), f"{c['max']}°", font=T.fonte("Bold", 54), fill=AMARELO)
        d.text((800, y + 50), f"{c['chuva_prob']}%", font=T.fonte("Bold", 54), fill=BRANCO)
    im.convert("RGB").save(os.path.join(pasta, "3.jpg"), quality=92)
    # 4. tela final padrão do Araraquara News (fundo preto), a mesma dos outros carrosséis
    shutil.copy(os.path.join(AQUI, "assets", "tela-app-an.jpg"), os.path.join(pasta, "4.jpg"))

def corpo_materia(ara, regiao, urls):
    partes = [
        f"<p>A previsão para Araraquara nesta {T.data_extenso(ara['dia']).lower()}, é de {ara['texto'].lower()}, com máxima de {ara['max']}° e mínima de {ara['min']}°. "
        f"A chance de chuva é de {ara['chuva_prob']}%.</p>",
        f"<img src='{urls[1]}' alt='Previsão por período'>",
        "<p>Veja como fica ao longo do dia: a manhã, a tarde e a noite.</p>",
        f"<img src='{urls[2]}' alt='Previsão nas cidades da região'>",
        "<p>Na região: " + "; ".join(f"{c['cidade']}, de {c['min']}° a {c['max']}°, com {c['chuva_prob']}% de chance de chuva" for c in regiao) + ".</p>",
        f"<img src='{urls[3]}' alt='Digite APP e receba mais informações no direct'>",
    ]
    return "\n".join(partes)

def publicar_site(ara, regiao, urls, pasta):
    import robo_an
    dia = ara["dia"]
    titulo = f"Previsão do tempo em Araraquara para {data_curta(dia)}"
    m = {"titulo": titulo, "linha_fina": f"Máxima de {ara['max']}° e chance de chuva de {ara['chuva_prob']}%",
         "corpo_html": corpo_materia(ara, regiao, urls), "categoria": "cotidiano",
         "link": f"https://www.araraquaranews.com.br/previsao-do-tempo/{dia}-araraquara",
         "imagem": urls[0], "credito_imagem": "Arte Araraquara News", "titulo_original": titulo,
         "fonte_nome": "Previsão do tempo", "prioridade": "alta", "nota": 8,
         "data_original": datetime.now(timezone.utc).isoformat(), "publicado_em": datetime.now(timezone.utc).isoformat()}
    open(os.path.join(robo_an.PASTA_FEEDS, "cotidiano.xml"), "w", encoding="utf-8").write(robo_an.montar_rss(m))
    pub = robo_an.robo.ler_json(robo_an.ARQ_PUBLICADAS, [])
    pub.append(m)
    robo_an.robo.salvar_json(robo_an.ARQ_PUBLICADAS, pub[-500:])
    json.dump({"dia": dia, "titulo": titulo, "telas": urls, "publicado_em": m["publicado_em"]}, open(ARQ_FEITO, "w"), ensure_ascii=False)
    print("Site: previsão publicada no RSS de Cidade:", titulo)

def do_post(titulo):
    """Telas do carrossel quando a matéria do site é a previsão do dia (usado pelo redes_an.py)."""
    try:
        f = json.load(open(ARQ_FEITO))
        return f.get("telas") if titulo.strip() == f.get("titulo") else None
    except Exception:
        return None

def main():
    ara = T.previsao("Araraquara")
    regiao = [T.previsao(c) for c in T.CIDADES_REGIAO][:4]
    pasta = os.path.join(AQUI, "previas", "tempo", ara["dia"])
    dia = T.data_extenso(ara["dia"]).split(",")[0] + ", " + data_curta(ara["dia"])
    telas(ara, regiao, dia.upper(), pasta)
    rel = os.path.relpath(pasta, RAIZ)
    publicar_site(ara, regiao, [f"{RAW}{rel}/{i}.jpg" for i in range(1, 5)], pasta)

if __name__ == "__main__":
    main()
