"""Araraquara News: publica no RSS da categoria uma matéria pronta (araraquara/materias/<pasta>/materia.json),
com as fotos extras no corpo. Só roda com o "sim" do Washington."""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robo_an
pasta = os.path.join(robo_an.AQUI, "materias", sys.argv[1])
m = json.load(open(os.path.join(pasta, "materia.json"), encoding="utf-8"))
corpo = m["corpo_html"]
for f in m.get("fotos_extras", []):
    corpo += f'<p><img src="{f["url"]}" alt="{f["legenda"]}"></p><p><em>{f["legenda"]} (Foto: {f["credito"]})</em></p>'
agora = datetime.now(timezone.utc).isoformat()
m.update({"corpo_html": corpo, "titulo_original": m["titulo"], "prioridade": "alta", "nota": 8,
          "data_original": agora, "publicado_em": agora})
open(os.path.join(robo_an.PASTA_FEEDS, f"{m['categoria']}.xml"), "w", encoding="utf-8").write(robo_an.montar_rss(m))
pub = robo_an.robo.ler_json(robo_an.ARQ_PUBLICADAS, [])
pub.append(m)
robo_an.robo.salvar_json(robo_an.ARQ_PUBLICADAS, pub[-500:])
print("Publicada no RSS", m["categoria"], ":", m["titulo"])
