"""Fase 4 (Ônibus): transforma as páginas públicas da NovoCard (app-an/estado/novocard/linha-*.html, baixadas pelo
robô app-an-onibus-ler.yml) na tabela do app: app-an/public/onibus.json.
Cada linha: nome, operadora, horários por dia (útil, sábado, domingo) e por sentido, siglas (ex.: AI = atendimento ao
Arco Íris), itinerário com as ruas de cada sentido e o mapa do Google da linha.
Roda sozinho no robô; também dá para rodar à mão: python3 servidor/montar_onibus.py"""
import glob, html, json, os, re, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, '..', 'estado', 'novocard')
SAIDA = os.path.join(AQUI, '..', 'public', 'onibus.json')
HORA = re.compile(r'(\d{1,2})\s*[:;]\s*(\d{2})(?!\d)\s*([A-Z]{1,4}\b)?')


def sem_acento(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn').upper()


def texto(h, ini, fim):
    i = h.find(ini)
    if i < 0:
        return []
    j = h.find(fim, i)
    s = h[i + len(ini):j if j > 0 else None]
    s = re.sub(r'<br\s*/?>|</p>|</tr>|</td>|</li>|</div>', '\n', s)
    s = html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\xa0', ' ')
    return [re.sub(r'\s+', ' ', x).strip(' .') for x in s.split('\n') if re.sub(r'\W', '', x)]


SIGLAS = {'CAT', 'TCI', 'UPA', 'IFSP', 'SESI', 'SENAI', 'SEST', 'SENAT', 'CR', 'CECAP', 'CEDEFACE', 'II', 'III', 'IV',
          'UNESP', 'UNIARA', 'UFSCAR', 'SP', 'DAAE', 'USF', 'CDHU', 'CEU'}
MINUSC = {'DE', 'DA', 'DO', 'DAS', 'DOS', 'E', 'VIA', 'AO', 'A', 'EM', 'NA', 'NO'}


def bonito(t):
    """CAIXA ALTA -> Título, mantendo as siglas conhecidas (CAT, TCI, UPA, SESI...)."""
    t = re.sub(r'S[ÃA]O ?PAULO', 'SÃO PAULO', t, flags=re.I)
    t = re.sub(r'\s*[/_]\s*', ' / ', t)
    t = re.sub(r'(\w)\(', r'\1 (', t)
    primeira = [True]

    def troca(m):
        w = m.group(0)
        up = sem_acento(w)
        if up in SIGLAS:
            r = w.upper()
        elif up in MINUSC and not primeira[0]:
            r = w.lower()
        elif up in ('JD', 'AV', 'PQ', 'VL', 'DR', 'DRA'):
            r = w.capitalize()
        else:
            r = w.capitalize() if (w.isupper() or w.islower()) else w
        primeira[0] = False
        return r
    s = re.sub(r"[^\W\d_]+", troca, t)
    s = re.sub(r'\b(Jd|Av|Pq|Vl|Dr|Dra)\b\.?', r'\1.', s)
    return re.sub(r'\s+', ' ', s).strip()


def dia_de(l):
    u = sem_acento(l)
    if re.match(r'^(HORARIOS? )?(DIAS? UTEIS|SEGUNDA)', u):
        return 'util'
    if re.match(r'^(HORARIOS? )?SABADO', u):
        return 'sabado'
    if re.match(r'^(HORARIOS? )?DOMINGO', u):
        return 'domingo'
    return None


def ler_linha(caminho, nome_lista):
    h = open(caminho, encoding='utf-8').read()
    hs = texto(h, 'id="divhorarios">', 'id="exemplo2"')
    it = texto(h, 'class="linhas_itinerario">', 'class="map"')
    mapa = (re.findall(r'maps/d/[^"]*?mid=([\w-]+)', h) or [''])[0]
    linha = {'id': os.path.basename(caminho)[6:-5], 'nome': bonito(nome_lista.strip()), 'operadora': '',
             'util': [], 'sabado': [], 'domingo': [], 'siglas': {}, 'itinerario': [], 'mapa': mapa, 'notas': []}
    corujao = 'CORUJ' in sem_acento(nome_lista)
    dia, sentido, em_corujao = None, None, False
    for l in hs:
        u = sem_acento(l)
        if u.startswith('LINHA:'):
            continue
        if u.startswith('LINHA OPERADA'):
            linha['operadora'] = 'CAT' if 'CAT' in u else bonito(l.split('PELA', 1)[-1].strip()) if 'PELA' in u else ''
            continue
        d = dia_de(l)
        if d:
            dia, sentido, em_corujao = d, None, False
            continue
        if 'CORUJ' in u and not corujao:
            em_corujao = True          # aviso do Corujão dentro de outra linha: vai para notas, não para a tabela
            continue
        horas = HORA.findall(l)
        resto = HORA.sub('', l)
        if horas and len(re.sub(r'[\W_HhAS]', '', resto)) <= 3 * len(horas) + 2:
            if em_corujao:
                continue
            if dia is None:
                dia = 'util'
            lista = [{'h': f'{int(a):02d}:{b}', **({'s': s} if s else {})} for a, b, s in horas if int(a) < 30]
            if not sentido:
                sentido = bonito(nome_lista)
            alvo = next((x for x in linha[dia] if x['sentido'] == sentido), None)
            if alvo:
                alvo['horas'] += lista
            else:
                linha[dia].append({'sentido': sentido, 'horas': lista})
            continue
        m = re.match(r'^\*?\s*([A-Z]{1,4})\s*[-=:]\s*(.{4,})$', l)
        if m and m.group(1) not in ('AV',):
            linha['siglas'][m.group(1)] = m.group(2).strip()
            continue
        if l.startswith('*') or len(l) > 60 or u.startswith('DEMAIS') or u.startswith('OBS'):
            if not em_corujao:
                linha['notas'].append(l.lstrip('* '))
            continue
        em_corujao = False
        sentido = bonito(l.rstrip(':').strip())
    # itinerário: "SENTIDO: rua, rua, rua"
    titulo_extra = ''
    for l in it:
        u = sem_acento(l)
        if u.startswith('ITINERARIO') and ':' not in l.rstrip(':'):
            titulo_extra = '' if u.rstrip(':') == 'ITINERARIO' else bonito(l.rstrip(':'))
            continue
        cab, ruas = '', l
        m = re.match(r'^([^,]{3,80}?):\s*(.+)$', l)
        if m and m.group(1).upper() == m.group(1):
            cab, ruas = bonito(m.group(1).strip()), m.group(2)
        lista = [re.sub(r'\s+', ' ', r).strip(' .') for r in ruas.split(',')]
        lista = [r[:1].upper() + r[1:] for r in lista if len(r) > 2]
        if len(lista) >= 2:
            linha['itinerario'].append({'sentido': cab or linha['nome'], 'ruas': lista, **({'obs': titulo_extra} if titulo_extra else {})})
    for d in ('util', 'sabado', 'domingo'):
        for s in linha[d]:
            s['horas'].sort(key=lambda x: (int(x['h'][:2]) + (24 if int(x['h'][:2]) < 4 else 0), x['h']))
    return linha


def simplificar(pts, tol=0.00012):
    """Douglas-Peucker em graus (~13 m): deixa o traçado leve sem mudar o desenho."""
    if len(pts) < 3:
        return pts
    import math
    (y1, x1), (y2, x2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy) or 1e-12
    pior, k = 0, 0
    for i in range(1, len(pts) - 1):
        y, x = pts[i]
        d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / n if n > 1e-12 else math.hypot(x - x1, y - y1)
        if d > pior:
            pior, k = d, i
    if pior <= tol:
        return [pts[0], pts[-1]]
    return simplificar(pts[:k + 1], tol)[:-1] + simplificar(pts[k:], tol)


def ler_kml(caminho):
    """Traçados (LineString) e pontos com nome (Point) do mapa da linha. Coordenadas do KML vêm como lon,lat."""
    if not os.path.exists(caminho):
        return [], []
    k = open(caminho, encoding='utf-8', errors='replace').read()
    tracados, pontos = [], []
    for pm in re.findall(r'<Placemark>(.*?)</Placemark>', k, re.S):
        nome = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', (re.findall(r'<name>(.*?)</name>', pm, re.S) or [''])[0])).strip()
        for c in re.findall(r'<LineString>.*?<coordinates>(.*?)</coordinates>', pm, re.S):
            pts = []
            for par in c.split():
                v = par.split(',')
                if len(v) >= 2:
                    pts.append((round(float(v[1]), 5), round(float(v[0]), 5)))
            if len(pts) >= 2:
                tracados.append({'nome': nome, 'pts': [list(x) for x in simplificar(pts)]})
        if '<LineString>' not in pm:
            for c in re.findall(r'<Point>.*?<coordinates>(.*?)</coordinates>', pm, re.S):
                v = c.strip().split(',')
                if len(v) >= 2:
                    pontos.append({'nome': nome, 'lat': round(float(v[1]), 5), 'lon': round(float(v[0]), 5)})
    return tracados, pontos


def main():
    nomes = {x['id']: x['nome'] for x in json.load(open(os.path.join(PASTA, 'linhas.json'), encoding='utf-8'))}
    linhas = []
    for c in sorted(glob.glob(os.path.join(PASTA, 'linha-*.html'))):
        i = os.path.basename(c)[6:-5]
        if i in nomes:
            l = ler_linha(c, nomes[i])
            l['tracado'], l['pontos'] = ler_kml(os.path.join(PASTA, 'kml', f'linha-{i}.kml'))
            linhas.append(l)
    linhas.sort(key=lambda l: sem_acento(l['nome']))
    # o que mudou desde a última tabela (o servidor avisa quem favoritou a linha)
    antes = {}
    try:
        velho = json.load(open(SAIDA, encoding='utf-8'))
        antes = {l['id']: json.dumps([l.get(d) for d in ('util', 'sabado', 'domingo')], sort_keys=True) for l in velho.get('linhas', [])}
        versao_antiga = velho.get('versao', '')
    except Exception:
        versao_antiga = ''
    mudou = [l['id'] for l in linhas if l['id'] in antes and antes[l['id']] != json.dumps([l.get(d) for d in ('util', 'sabado', 'domingo')], sort_keys=True)]
    import datetime
    versao = datetime.datetime.utcnow().strftime('%Y-%m-%d') if (mudou or not versao_antiga) else versao_antiga
    saida = {'fonte': 'NovoCard Araraquara (novocardararaquara.com.br/linhas_horarios.php)',
             'lido': max((os.path.getmtime(c) for c in glob.glob(os.path.join(PASTA, 'linha-*.html'))), default=0),
             'versao': versao, 'mudou': mudou if mudou else [], 'avisos': [], 'linhas': linhas}
    # traçados ficam num arquivo à parte (o app só baixa quando abre uma linha ou o "Perto de você")
    tracados = {l['id']: {'tracado': l.pop('tracado'), 'pontos': l.pop('pontos')} for l in linhas}
    json.dump(tracados, open(os.path.join(os.path.dirname(SAIDA), 'onibus-tracados.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(saida, open(SAIDA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    vazias = [l['nome'] for l in linhas if not (l['util'] or l['sabado'] or l['domingo'])]
    print(len(linhas), 'linhas;', 'sem horário:', vazias, '; com traçado:', sum(1 for v in tracados.values() if v['tracado']), '; pontos:', sum(len(v['pontos']) for v in tracados.values()))


if __name__ == '__main__':
    main()
