# Previsão do tempo de Araraquara em carrossel (4 telas aprovadas), publicada no Instagram e no Facebook.
import os, sys, subprocess
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageOps
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import tempo as T
import redes_an as R

W, H = 1080, 1350
VERMELHO = (200, 30, 40); AMARELO = (245, 197, 24); BRANCO = (255, 255, 255); CINZA = (225, 225, 225)
REPO = "portalafricas-jpg/automacao-africas"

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
        nome = c["cidade"] if len(c["cidade"]) <= 14 else c["cidade"][:14]
        d.text((120, y + 50), nome, font=T.fonte("Bold", 54), fill=BRANCO)
        d.text((480, y + 50), f"{c['min']}°", font=T.fonte("Bold", 54), fill=CINZA)
        d.text((650, y + 50), f"{c['max']}°", font=T.fonte("Bold", 54), fill=AMARELO)
        d.text((800, y + 50), f"{c['chuva_prob']}%", font=T.fonte("Bold", 54), fill=BRANCO)
    im.convert("RGB").save(os.path.join(pasta, "3.jpg"), quality=92)
    # 4. fechamento do app
    im = Image.new("RGB", (W, H), (120, 14, 24)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(200 * (1 - t) + 60 * t), int(16 * (1 - t) + 8 * t), int(46 * (1 - t) + 14 * t)))
    centro(d, 330, "DIGITE APP", T.fonte("Bold", 120), AMARELO)
    centro(d, 500, "e receba mais informações", T.fonte("Bold", 56))
    centro(d, 580, "no direct", T.fonte("Bold", 56))
    centro(d, 700, "notícias de Araraquara e região", T.fonte("Medium", 44), CINZA)
    d.rounded_rectangle([140, 860, 500, 980], radius=24, fill=BRANCO); d.text((200, 890), "App Store", font=T.fonte("Bold", 50), fill=(20, 20, 20))
    d.rounded_rectangle([580, 860, 940, 980], radius=24, fill=BRANCO); d.text((620, 890), "Google Play", font=T.fonte("Bold", 50), fill=(20, 20, 20))
    im.convert("RGB").save(os.path.join(pasta, "4.jpg"), quality=92)

def subir(pasta):
    rel = os.path.relpath(pasta, RAIZ)
    subprocess.run(["git", "config", "user.name", "robo-tempo"], cwd=RAIZ, check=True)
    subprocess.run(["git", "config", "user.email", "robo-tempo@users.noreply.github.com"], cwd=RAIZ, check=True)
    subprocess.run(["git", "add", "-f", rel], cwd=RAIZ, check=True)
    subprocess.run(["git", "commit", "-m", f"tempo: telas do carrossel {os.path.basename(pasta)}"], cwd=RAIZ)
    for _ in range(3):
        if subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=RAIZ).returncode == 0 and subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=RAIZ).returncode == 0:
            break
    base = f"https://raw.githubusercontent.com/{REPO}/main/{rel}"
    return [f"{base}/{i}.jpg" for i in range(1, 5)]

def corpo_materia(ara, regiao, urls):
    partes = [
        f"<p>Araraquara terá {ara['texto'].lower()} amanhã, com máxima de {ara['max']}° e mínima de {ara['min']}°. "
        f"A chance de chuva é de {ara['chuva_prob']}%.</p>",
        f"<img src='{urls[1]}' alt='Previsão por período'>",
        "<p>Veja como fica ao longo do dia: a manhã, a tarde e a noite.</p>",
        f"<img src='{urls[2]}' alt='Previsão nas cidades da região'>",
        "<p>Na região, as cidades seguem com temperaturas parecidas, com a mesma chance de chuva.</p>",
        f"<img src='{urls[3]}' alt='Digite APP e receba mais informações no direct'>",
        "<p>Para receber mais informações, digite APP no direct do Araraquara News.</p>",
    ]
    return "\n".join(partes)

def publicar_site(ara, regiao, urls, pasta):
    import robo_an
    dia = ara["dia"]
    d = datetime.strptime(dia, "%Y-%m-%d")
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    titulo = f"Previsão do tempo em Araraquara para {d.day} {meses[d.month - 1]}"
    m = {"titulo": titulo, "linha_fina": f"Máxima de {ara['max']}° e chance de chuva de {ara['chuva_prob']}%",
         "corpo_html": corpo_materia(ara, regiao, urls), "categoria": "cotidiano",
         "link": f"https://www.araraquaranews.com.br/previsao-do-tempo/{dia}",
         "imagem": urls[0], "credito_imagem": "Arte Araraquara News", "titulo_original": titulo,
         "fonte_nome": "Previsão do tempo", "prioridade": "alta", "nota": 8,
         "data_original": datetime.now(timezone.utc).isoformat(), "publicado_em": datetime.now(timezone.utc).isoformat()}
    open(os.path.join(robo_an.PASTA_FEEDS, "cotidiano.xml"), "w", encoding="utf-8").write(robo_an.montar_rss(m))
    pub = robo_an.robo.ler_json(robo_an.ARQ_PUBLICADAS, [])
    pub.append(m)
    robo_an.robo.salvar_json(robo_an.ARQ_PUBLICADAS, pub[-500:])
    print("Site: previsão publicada no RSS de Cidade")

def facebook_album(pag, tok, urls, legenda):
    ids = [R.meta("POST", f"{pag}/photos", tok, {"url": u, "published": "false"})["id"] for u in urls]
    dados = {"message": legenda}
    for i, fid in enumerate(ids):
        dados[f"attached_media[{i}]"] = '{"media_fbid":"%s"}' % fid
    return R.meta("POST", f"{pag}/feed", tok, dados)["id"]

def main():
    ara = T.previsao("Araraquara")
    regiao = [T.previsao(c) for c in T.CIDADES_REGIAO][:4]
    pasta = os.path.join(RAIZ, "tempo", "telas", ara["dia"])
    telas(ara, regiao, T.data_extenso(ara["dia"]).upper(), pasta)
    urls = subir(pasta)
    publicar_site(ara, regiao, urls, pasta)
    legenda = (f"Araraquara terá {ara['texto'].lower()} amanhã, com máxima de {ara['max']}° e mínima de {ara['min']}°. "
               f"Chance de chuva de {ara['chuva_prob']}%. Digite APP e receba mais informações no direct.")
    contas = R.contas()
    ig, tok = contas["instagram"]
    print("IG carrossel:", R.ig_carrossel(ig, tok, urls, legenda))
    if "facebook" in contas:
        pag, tok_fb = contas["facebook"]
        print("FB álbum:", facebook_album(pag, tok_fb, urls, legenda))

if __name__ == "__main__":
    main()
