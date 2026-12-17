"""Monta public/filmes.json a partir da matéria semanal "Cinema em Araraquara" (Moviecom, Sesc e Mostra).
Roda no robô da prévia do app antes de publicar. Ordem: a da matéria (estreia da semana primeiro)."""
import glob, html, json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
pastas = sorted(glob.glob(os.path.join(AQUI, '..', '..', 'araraquara', 'materias', '*moviecom-semana*')))
saida = {'semana': '', 'filmes': []}
if pastas:
    m = json.load(open(os.path.join(pastas[-1], 'materia.json'), encoding='utf-8'))
    corpo = m.get('corpo_html', '')
    saida['semana'] = m.get('titulo', '')
    saida['materia'] = m.get('link_site', '')
    for bloco in re.split(r'<h2>', corpo)[1:]:
        nome = html.unescape(re.sub(r'<[^>]+>', '', bloco.split('</h2>')[0])).strip()
        resto = bloco.split('</h2>', 1)[1] if '</h2>' in bloco else ''
        trailer = re.search(r'youtube(?:-nocookie)?\.com/embed/([\w-]{11})', resto)
        paras = [html.unescape(re.sub(r'<[^>]+>', '', p)).strip() for p in re.findall(r'<p>(.*?)</p>', resto, re.S)]
        texto = '\n\n'.join(p for p in paras if p)
        if trailer:
            saida['filmes'].append({'nome': nome, 'trailer': trailer.group(1), 'texto': texto})
destino = os.path.join(AQUI, '..', 'public', 'filmes.json')
json.dump(saida, open(destino, 'w', encoding='utf-8'), ensure_ascii=False)
print('filmes:', len(saida['filmes']), '|', saida['semana'][:80])
