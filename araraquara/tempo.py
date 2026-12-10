"""Araraquara News: previsão do tempo do dia seguinte (MODELO para validar; não publica nada).

Gera em araraquara/previas/tempo/<data>/:
- dados.json: números usados (Araraquara pelo Climatempo quando der para ler; região pelo Open-Meteo, grátis e sem chave)
- 1.png a 4.png: carrossel 1080x1350 (Araraquara em destaque, região resumida)
- materia.html: texto para o site (categoria Cotidiano)
"""
import json
import math
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUSO = timezone(timedelta(hours=-3))
CLIMATEMPO = "https://www.climatempo.com.br/previsao-do-tempo/15-dias/cidade/397/araraquara-sp"
CIDADES_REGIAO = ["Matão", "Américo Brasiliense", "São Carlos", "Ibaté", "Taquaritinga", "Ibitinga"]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

WMO = {0: ("Céu limpo", "sol"), 1: ("Poucas nuvens", "sol_nuvem"), 2: ("Parcialmente nublado", "sol_nuvem"), 3: ("Nublado", "nuvem"),
       45: ("Nevoeiro", "nuvem"), 48: ("Nevoeiro", "nuvem"), 51: ("Garoa fraca", "chuva"), 53: ("Garoa", "chuva"), 55: ("Garoa forte", "chuva"),
       61: ("Chuva fraca", "chuva"), 63: ("Chuva moderada", "chuva"), 65: ("Chuva forte", "chuva"), 80: ("Pancadas de chuva", "chuva"),
       81: ("Pancadas de chuva", "chuva"), 82: ("Pancadas fortes de chuva", "chuva"), 95: ("Tempestade", "raio"), 96: ("Tempestade com granizo", "raio"),
       99: ("Tempestade com granizo", "raio")}


def baixar(url, json_=True):
    import time
    for tentativa in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9"})
            with urllib.request.urlopen(req, timeout=40) as r:
                dados = r.read().decode("utf-8", errors="replace")
            return json.loads(dados) if json_ else dados
        except Exception:
            if tentativa == 3:
                raise
            time.sleep(5 * (tentativa + 1))


def coordenadas(cidade):
    q = urllib.parse.urlencode({"name": cidade, "count": 10, "language": "pt", "countryCode": "BR"})
    for r in baixar(f"https://geocoding-api.open-meteo.com/v1/search?{q}").get("results", []):
        if r.get("admin1") == "São Paulo":
            return r["latitude"], r["longitude"]
    raise ValueError(f"cidade não encontrada: {cidade}")


def previsao(cidade):
    lat, lon = coordenadas(cidade)
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "timezone": "America/Sao_Paulo", "forecast_days": 3,
                                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
                                "hourly": "temperature_2m,precipitation_probability,weather_code,relative_humidity_2m"})
    d = baixar(f"https://api.open-meteo.com/v1/forecast?{q}")
    i = 1  # amanhã
    dia = d["daily"]["time"][i]
    horas = {}
    for nome, h in (("manha", "09:00"), ("tarde", "15:00"), ("noite", "21:00")):
        k = d["hourly"]["time"].index(f"{dia}T{h}")
        horas[nome] = {"temp": round(d["hourly"]["temperature_2m"][k]), "chuva": d["hourly"]["precipitation_probability"][k],
                       "codigo": d["hourly"]["weather_code"][k]}
    umid = [d["hourly"]["relative_humidity_2m"][k] for k, t in enumerate(d["hourly"]["time"]) if t.startswith(dia)]
    cod = d["daily"]["weather_code"][i]
    return {"cidade": cidade, "dia": dia, "max": round(d["daily"]["temperature_2m_max"][i]), "min": round(d["daily"]["temperature_2m_min"][i]),
            "chuva_prob": d["daily"]["precipitation_probability_max"][i], "chuva_mm": d["daily"]["precipitation_sum"][i],
            "vento": round(d["daily"]["wind_speed_10m_max"][i]), "umidade_min": min(umid), "umidade_max": max(umid),
            "codigo": cod, "texto": WMO.get(cod, ("Tempo variável", "sol_nuvem"))[0], "horas": horas, "fonte": "Open-Meteo"}


def climatempo_araraquara():
    """Tenta ler a previsão de amanhã no link do Climatempo que o Washington passou."""
    try:
        p = baixar(CLIMATEMPO, json_=False)
    except Exception as e:
        return {"ok": False, "erro": str(e)[:150]}
    amanha = (datetime.now(FUSO) + timedelta(days=1)).strftime("%d/%m")
    trecho = ""
    i = p.find(amanha)
    if i >= 0:
        trecho = re.sub(r"<[^>]+>", " ", p[i:i + 6000])
        trecho = re.sub(r"\s+", " ", trecho)[:800]
    temps = re.findall(r"(-?\d{1,2})°", trecho)
    return {"ok": True, "tamanho": len(p), "achou_data": i >= 0, "trecho": trecho, "temperaturas": temps[:6]}


# ---------------- Arte ----------------
def fonte(peso, tam):
    caminho = os.path.join("/tmp", f"Poppins-{peso}.ttf")
    if not os.path.exists(caminho):
        urllib.request.urlretrieve(f"https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-{peso}.ttf", caminho)
    return ImageFont.truetype(caminho, tam)


# Cores da marca Araraquara News: vermelho (azul é do concorrente). O tom é tirado do logo no Drive quando possível.
VERMELHO_PADRAO = (200, 16, 46)
LOGO_BRANCO = "https://lh3.googleusercontent.com/d/1fxZmGd2Xuhg5HOXjfa_pBto3goqBapw0"   # Banner ANews/logoBco.png
LOGO_COR = "https://lh3.googleusercontent.com/d/1vDgaWFPoewG0V6iZgSik8dHA-ZggxCDT"      # logo anews.jpg (para tirar o vermelho)


def vermelho_da_marca():
    try:
        caminho = "/tmp/logo-cor.jpg"
        urllib.request.urlretrieve(LOGO_COR, caminho)
        im = Image.open(caminho).convert("RGB").resize((200, 200))
        vermelhos = [px for px in im.getdata() if px[0] > 140 and px[1] < 80 and px[2] < 90]
        if len(vermelhos) > 200:
            vermelhos.sort()
            return vermelhos[len(vermelhos) // 2]
    except Exception:
        pass
    return VERMELHO_PADRAO


VERMELHO = vermelho_da_marca()
AZUL = tuple(int(c * 0.55) for c in VERMELHO)   # tom escuro do vermelho (nome antigo mantido para o desenho)
AZUL_ESCURO = (28, 8, 12)
AMARELO, BRANCO, CINZA = (255, 210, 60), (255, 255, 255), (240, 215, 215)


def fundo():
    im = Image.new("RGB", (1080, 1350), AZUL_ESCURO)
    d = ImageDraw.Draw(im)
    for y in range(1350):
        t = y / 1350
        cor = tuple(int(VERMELHO[c] * (1 - t) * 0.9 + AZUL_ESCURO[c] * t) for c in range(3))
        d.line([(0, y), (1080, y)], fill=cor)
    return im, d


def icone(d, tipo, cx, cy, r):
    def sol(x, y, rr):
        for k in range(8):
            a = k * math.pi / 4
            d.line([(x + math.cos(a) * rr * 1.25, y + math.sin(a) * rr * 1.25), (x + math.cos(a) * rr * 1.6, y + math.sin(a) * rr * 1.6)],
                   fill=AMARELO, width=max(3, int(rr / 7)))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=AMARELO)

    def nuvem(x, y, rr, cor=BRANCO):
        d.ellipse([x - rr * 1.6, y - rr * 0.5, x - rr * 0.2, y + rr * 0.9], fill=cor)
        d.ellipse([x - rr * 0.9, y - rr * 1.1, x + rr * 0.7, y + rr * 0.6], fill=cor)
        d.ellipse([x + rr * 0.1, y - rr * 0.6, x + rr * 1.6, y + rr * 0.9], fill=cor)
        d.rectangle([x - rr * 0.9, y + rr * 0.1, x + rr * 0.9, y + rr * 0.9], fill=cor)

    if tipo == "sol":
        sol(cx, cy, r)
    elif tipo == "sol_nuvem":
        sol(cx - r * 0.45, cy - r * 0.45, r * 0.7)
        nuvem(cx + r * 0.15, cy + r * 0.25, r * 0.75)
    elif tipo == "nuvem":
        nuvem(cx, cy, r * 0.85, CINZA)
    else:
        nuvem(cx, cy - r * 0.25, r * 0.8, CINZA)
        for k in range(3):
            x = cx - r * 0.6 + k * r * 0.6
            if tipo == "raio" and k == 1:
                d.polygon([(x, cy + r * 0.55), (x - r * 0.2, cy + r * 1.0), (x, cy + r * 0.95), (x - r * 0.15, cy + r * 1.4),
                           (x + r * 0.2, cy + r * 0.85), (x, cy + r * 0.9)], fill=AMARELO)
            else:
                d.line([(x, cy + r * 0.6), (x - r * 0.15, cy + r * 1.05)], fill=(120, 190, 255), width=max(4, int(r / 8)))


def centro(d, y, texto, f, cor=BRANCO):
    w = d.textlength(texto, font=f)
    d.text(((1080 - w) / 2, y), texto, font=f, fill=cor)


def rodape(d, im=None):
    d.rectangle([0, 1250, 1080, 1350], fill=VERMELHO)
    logo = None
    try:
        if not os.path.exists("/tmp/logo-branco.png"):
            urllib.request.urlretrieve(LOGO_BRANCO, "/tmp/logo-branco.png")
        logo = Image.open("/tmp/logo-branco.png").convert("RGBA")
    except Exception:
        pass
    if logo is not None and im is not None:
        logo.thumbnail((420, 76))
        im.paste(logo, ((1080 - logo.width) // 2, 1300 - logo.height // 2), logo)
    else:
        centro(d, 1272, "ARARAQUARA NEWS", fonte("ExtraBold", 44), BRANCO)


def data_extenso(dia):
    x = datetime.strptime(dia, "%Y-%m-%d")
    return f"{DIAS[x.weekday()].capitalize()}, {x.day} de {MESES[x.month - 1]}"


def arte(ara, regiao, pasta):
    tipo = WMO.get(ara["codigo"], ("", "sol_nuvem"))[1]
    # 1. capa
    im, d = fundo()
    centro(d, 70, "PREVISÃO DO TEMPO", fonte("Bold", 46), AMARELO)
    centro(d, 130, "ARARAQUARA", fonte("ExtraBold", 110))
    centro(d, 270, data_extenso(ara["dia"]), fonte("Medium", 44), CINZA)
    icone(d, tipo, 540, 520, 150)
    centro(d, 720, f"{ara['max']}°", fonte("ExtraBold", 230))
    centro(d, 980, f"mínima de {ara['min']}°", fonte("Medium", 52), CINZA)
    centro(d, 1060, ara["texto"], fonte("Bold", 60), AMARELO)
    centro(d, 1150, f"Chance de chuva: {ara['chuva_prob']}%", fonte("Medium", 46))
    rodape(d, im)
    im.save(os.path.join(pasta, "1.png"))
    # 2. ao longo do dia
    im, d = fundo()
    centro(d, 70, "ARARAQUARA AO LONGO DO DIA", fonte("Bold", 52), AMARELO)
    centro(d, 145, data_extenso(ara["dia"]), fonte("Medium", 40), CINZA)
    for k, (nome, rot) in enumerate((("manha", "Manhã"), ("tarde", "Tarde"), ("noite", "Noite"))):
        y = 260 + k * 300
        h = ara["horas"][nome]
        d.rounded_rectangle([70, y, 1010, y + 260], radius=36, fill=(70, 14, 22), outline=(150, 60, 70), width=3)
        icone(d, WMO.get(h["codigo"], ("", "sol_nuvem"))[1], 210, y + 120, 70)
        d.text((340, y + 40), rot, font=fonte("Bold", 58), fill=BRANCO)
        d.text((340, y + 130), f"Chuva: {h['chuva']}%", font=fonte("Medium", 40), fill=CINZA)
        t = f"{h['temp']}°"
        d.text((970 - d.textlength(t, font=fonte("ExtraBold", 120)), y + 55), t, font=fonte("ExtraBold", 120), fill=AMARELO)
    centro(d, 1170, f"Umidade de {ara['umidade_min']}% a {ara['umidade_max']}%  •  Vento até {ara['vento']} km/h", fonte("Medium", 34), CINZA)
    rodape(d, im)
    im.save(os.path.join(pasta, "2.png"))
    # 3. região
    im, d = fundo()
    centro(d, 70, "NA REGIÃO", fonte("ExtraBold", 80), AMARELO)
    centro(d, 175, data_extenso(ara["dia"]), fonte("Medium", 40), CINZA)
    d.text((620, 250), "mín", font=fonte("Medium", 34), fill=CINZA)
    d.text((760, 250), "máx", font=fonte("Medium", 34), fill=CINZA)
    d.text((890, 250), "chuva", font=fonte("Medium", 34), fill=CINZA)
    for k, c in enumerate(regiao):
        y = 310 + k * 145
        d.line([(70, y - 12), (1010, y - 12)], fill=(150, 60, 70), width=2)
        icone(d, WMO.get(c["codigo"], ("", "sol_nuvem"))[1], 130, y + 55, 42)
        nome = c["cidade"] if len(c["cidade"]) <= 16 else c["cidade"].replace("Américo", "Am.")
        d.text((200, y + 22), nome, font=fonte("Bold", 46), fill=BRANCO)
        d.text((620, y + 22), f"{c['min']}°", font=fonte("Bold", 50), fill=CINZA)
        d.text((760, y + 22), f"{c['max']}°", font=fonte("ExtraBold", 50), fill=AMARELO)
        d.text((900, y + 22), f"{c['chuva_prob']}%", font=fonte("Bold", 46), fill=BRANCO)
    rodape(d, im)
    im.save(os.path.join(pasta, "3.png"))
    # 4. final
    im, d = fundo()
    centro(d, 380, "Notícias de Araraquara", fonte("Bold", 64))
    centro(d, 470, "e região, todo dia", fonte("Bold", 64))
    centro(d, 640, "araraquaranews.com.br", fonte("ExtraBold", 70), AMARELO)
    centro(d, 1150, "Previsão: Open-Meteo", fonte("Medium", 30), CINZA)
    rodape(d, im)
    im.save(os.path.join(pasta, "4.png"))


def materia(ara, regiao):
    dia = data_extenso(ara["dia"]).lower()
    titulo = f"Previsão: {DIAS[datetime.strptime(ara['dia'], '%Y-%m-%d').weekday()]} de {ara['texto'].lower()} em Araraquara"
    linha = (f"Máxima de {ara['max']} graus e mínima de {ara['min']} graus, com {ara['chuva_prob']}% de chance de chuva. "
             f"Veja como fica o tempo nas cidades da região.")
    h = ara["horas"]
    mm = f", com até {ara['chuva_mm']:.0f} milímetros" if ara["chuva_mm"] >= 1 else ""
    corpo = (f"<p>A previsão para Araraquara nesta {dia} é de {ara['texto'].lower()}, com temperatura máxima de "
             f"<strong>{ara['max']} graus</strong> e mínima de <strong>{ara['min']} graus</strong>. A chance de chuva é de "
             f"{ara['chuva_prob']}%{mm}.</p>"
             f"<p>De manhã, os termômetros devem marcar {h['manha']['temp']} graus; à tarde, {h['tarde']['temp']} graus; "
             f"e à noite, {h['noite']['temp']} graus. A umidade do ar varia de {ara['umidade_min']}% a {ara['umidade_max']}%, "
             f"e o vento pode chegar a {ara['vento']} quilômetros por hora.</p>"
             f"<h2>Na região</h2><p>" + "; ".join(f"<strong>{c['cidade']}</strong>: mínima de {c['min']} e máxima de {c['max']} graus, "
                                                   f"{c['chuva_prob']}% de chance de chuva" for c in regiao) + ".</p>")
    return titulo[:60], linha, corpo


RAW = "https://raw.githubusercontent.com/portalafricas-jpg/automacao-africas/main/araraquara/"


def publicar_no_rss(dados, pasta):
    """Grava a matéria da previsão no RSS de Cidade (cotidiano) do Araraquara News."""
    sys.path.insert(0, AQUI)
    import robo_an
    rel = os.path.relpath(pasta, AQUI).replace(os.sep, "/")
    corpo = open(os.path.join(pasta, "corpo.html"), encoding="utf-8").read()
    m = {"titulo": dados["titulo"], "linha_fina": dados["linha_fina"], "corpo_html": corpo, "categoria": "cotidiano",
         "link": f"https://www.araraquaranews.com.br/previsao-do-tempo/{dados['araraquara']['dia']}",
         "imagem": RAW + rel + "/1.png", "credito_imagem": "Arte Araraquara News", "titulo_original": dados["titulo"],
         "fonte_nome": "Previsão do tempo", "prioridade": "alta", "nota": 8,
         "data_original": datetime.now(timezone.utc).isoformat(), "publicado_em": datetime.now(timezone.utc).isoformat()}
    open(os.path.join(robo_an.PASTA_FEEDS, "cotidiano.xml"), "w", encoding="utf-8").write(robo_an.montar_rss(m))
    pub = robo_an.robo.ler_json(robo_an.ARQ_PUBLICADAS, [])
    pub.append(m)
    robo_an.robo.salvar_json(robo_an.ARQ_PUBLICADAS, pub[-500:])
    json.dump({"dia": dados["araraquara"]["dia"], "publicado_em": m["publicado_em"]},
              open(os.path.join(robo_an.PASTA_ESTADO, "tempo-feito.json"), "w"))
    print("Previsão publicada no RSS de Cidade:", m["titulo"])


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "previa"
    agora = datetime.now(FUSO)
    if modo == "automatico":
        feito = {}
        try:
            feito = json.load(open(os.path.join(AQUI, "estado", "tempo-feito.json")))
        except Exception:
            pass
        amanha = (agora + timedelta(days=1)).strftime("%Y-%m-%d")
        if not (agora.hour == 18 and agora.minute < 15) or feito.get("dia") == amanha:
            print("Previsão do tempo: fora do horário (18h) ou já publicada.")
            return
    ara = previsao("Araraquara")
    ct = climatempo_araraquara()
    regiao = [previsao(c) for c in CIDADES_REGIAO]
    pasta = os.path.join(AQUI, "previas", "tempo", ara["dia"])
    os.makedirs(pasta, exist_ok=True)
    arte(ara, regiao, pasta)
    titulo, linha, corpo = materia(ara, regiao)
    open(os.path.join(pasta, "corpo.html"), "w", encoding="utf-8").write(corpo)
    open(os.path.join(pasta, "materia.html"), "w", encoding="utf-8").write(
        f"<h1>{titulo}</h1>\n<p><em>{linha}</em></p>\n{corpo}\n")
    json.dump({"araraquara": ara, "climatempo": ct, "regiao": regiao, "titulo": titulo, "linha_fina": linha},
              open(os.path.join(pasta, "dados.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"titulo": titulo, "vermelho": VERMELHO, "climatempo": {k: v for k, v in ct.items() if k != "trecho"}}, ensure_ascii=False))
    if modo in ("publicar", "automatico"):
        publicar_no_rss({"araraquara": ara, "titulo": titulo, "linha_fina": linha}, pasta)


if __name__ == "__main__":
    main()
