"""Teste SÓ DE LEITURA do site do Sesc Araraquara.

Não publica nada. Confere:
1. as regras para robôs (robots.txt);
2. se existe a porta de dados do WordPress (wp-json) ou RSS;
3. quais atividades de Araraquara aparecem.
Grava o resultado em testes/relatorio-sesc-araraquara.md.
Depois, se aprovado, vira fonte do Araraquara News.
"""
import json
import re
import urllib.request
from datetime import datetime, timezone

BASE = "https://www.sescsp.org.br"
UNIDADE = BASE + "/unidades/araraquara/"
UA = "Mozilla/5.0 (compatible; robo-africas/1.0; +https://africas.com.br)"
SAIDA = "testes/relatorio-sesc-araraquara.md"

linhas = []


def anota(t=""):
    print(t)
    linhas.append(t)


def baixar(url, limite=400000):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read(limite).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, "", ""
    except Exception as e:  # noqa
        return 0, str(e), ""


anota("# Teste do site do Sesc Araraquara (só leitura)")
anota(f"Rodado em {datetime.now(timezone.utc).strftime('%d/%m/%Y %H:%M')} UTC")
anota()

# 1. Regras para robôs
anota("## 1. Regras para robôs (robots.txt)")
st, _, txt = baixar(BASE + "/robots.txt")
anota(f"Código: {st}")
anota("```")
anota(txt[:3000] or "(vazio)")
anota("```")
anota()

# 2. Porta de dados e RSS
anota("## 2. Porta de dados (wp-json) e RSS")
for nome, url in [
    ("Raiz da porta de dados", BASE + "/wp-json/"),
    ("Tipos de conteúdo", BASE + "/wp-json/wp/v2/types"),
    ("RSS geral", BASE + "/feed/"),
    ("RSS da unidade", UNIDADE + "feed/"),
]:
    st, tipo, corpo = baixar(url)
    anota(f"- {nome}: código {st}, tipo {tipo.split(';')[0]}, {len(corpo)} caracteres")
    if "types" in url and st == 200:
        try:
            tipos = json.loads(corpo)
            anota("  Tipos encontrados: " + ", ".join(
                f"{k} ({v.get('rest_base','')})" for k, v in tipos.items()))
        except Exception:
            anota("  (resposta não é JSON)")
    if "wp-json/" == url[-8:] and st == 200:
        try:
            raiz = json.loads(corpo)
            rotas = [r for r in raiz.get("routes", {}) if "wp/v2" not in r]
            anota("  Rotas próprias do site (primeiras 40): " + ", ".join(rotas[:40]))
        except Exception:
            anota("  (resposta não é JSON)")
anota()

# 3. Página da unidade: atividades que aparecem
anota("## 3. Página da unidade Araraquara")
st, tipo, html = baixar(UNIDADE, limite=3000000)
anota(f"Código: {st}, {len(html)} caracteres")
links = sorted(set(re.findall(r'href="(https?://[^"]*sescsp\.org\.br/(?:programacao|atividade|eventos?)[^"]*)"', html)))
anota(f"Links de programação/atividade encontrados: {len(links)}")
for l in links[:60]:
    anota(f"- {l}")
apis = sorted(set(re.findall(r'(https?://[^"\'\s]*(?:api|wp-json)[^"\'\s]*)', html)))
anota()
anota(f"Endereços de dados citados no código da página: {len(apis)}")
for a in apis[:30]:
    anota(f"- {a}")

with open(SAIDA, "w", encoding="utf-8") as f:
    f.write("\n".join(linhas) + "\n")
