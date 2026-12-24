"""Araraquara News: lê a previsão do dia seguinte (Open-Meteo, grátis) e chama o carrossel aprovado em 23/12/2026
(tempo_carrossel.py) às 19h30. A versão antiga, vermelha, das 18h, foi apagada em 24/12/2026."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import ImageFont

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


def data_extenso(dia):
    x = datetime.strptime(dia, "%Y-%m-%d")
    return f"{DIAS[x.weekday()].capitalize()}, {x.day} de {MESES[x.month - 1]}"


def main():
    """Chamado pelo robô a cada 15 min: das 19h30 às 23h, uma vez por dia. A arte e a matéria são do tempo_carrossel.py."""
    agora = datetime.now(FUSO)
    amanha = (agora + timedelta(days=1)).strftime("%Y-%m-%d")
    try:
        feito = json.load(open(os.path.join(AQUI, "estado", "tempo-feito.json")))
    except Exception:
        feito = {}
    if not "19:30" <= agora.strftime("%H:%M") < "23:00" or (feito.get("dia") == amanha and feito.get("telas")):
        print("Previsão do tempo: fora do horário (19h30) ou já publicada.")
        return
    sys.path.insert(0, AQUI)
    import tempo_carrossel
    tempo_carrossel.main()


if __name__ == "__main__":
    main()
