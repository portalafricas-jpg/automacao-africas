"""Araraquara News: publica no RSS da categoria uma matéria pronta (araraquara/materias/<pasta>/materia.json),
com as fotos extras no corpo. Só roda com o "sim" do Washington."""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
pasta = os.path.join(robo_an.AQUI, "materias", sys.argv[1])
m = json.load(open(os.path.join(pasta, "materia.json"), encoding="utf-8"))
# espera a matéria anterior da mesma categoria ficar 25 minutos no RSS, para o site ler as duas (até 40 minutos)
import re, time, subprocess
from email.utils import parsedate_to_datetime
arq_feed = os.path.join(robo_an.PASTA_FEEDS, f"{m['categoria']}.xml")
for _ in range(0 if "--ja" in sys.argv else 40):  # --ja: o site já leu a anterior
    subprocess.run(["git", "pull", "-q", "--rebase"], check=False)
    txt = open(arq_feed, encoding="utf-8").read()
    d = re.search(r"<pubDate>(.*?)</pubDate>", txt.split("<item>", 1)[1]) if "<item>" in txt else None
    if not d or (datetime.now(timezone.utc) - parsedate_to_datetime(d.group(1))).total_seconds() > 25 * 60:
        break
    print("Esperando a matéria anterior ser lida pelo site...")
    time.sleep(60)
corpo = m["corpo_html"]
for f in m.get("fotos_extras", []):
    corpo += f'<p><img src="{f["url"]}" alt="{f["legenda"]}"></p><p><em>{f["legenda"]} (Foto: {f["credito"]})</em></p>'
agora = datetime.now(timezone.utc).isoformat()
urgente = bool(m.get("urgente") or m.get("agora") or m.get("prioridade") == "breaking")
m.update({"corpo_html": corpo, "titulo_original": m["titulo"], "prioridade": "breaking" if urgente else "alta", "nota": 8,
          "data_original": agora, "publicado_em": agora})
# urgente sai sozinho: o app só mostra no bloco Urgente o que tem "Urgente" no título (ou morte, ao vivo etc.)
if urgente and not m["titulo"].lower().startswith("urgente"):
    m["titulo"] = "Urgente: " + m["titulo"]
open(os.path.join(robo_an.PASTA_FEEDS, f"{m['categoria']}.xml"), "w", encoding="utf-8").write(robo_an.montar_rss(m))
pub = robo_an.robo.ler_json(robo_an.ARQ_PUBLICADAS, [])
pub.append(m)
robo_an.robo.salvar_json(robo_an.ARQ_PUBLICADAS, pub[-500:])
print("Publicada no RSS", m["categoria"], ":", m["titulo"])
