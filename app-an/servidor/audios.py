"""Áudio das matérias do Araraquara News (pedido do Washington em 17/12/2026).
Grava a matéria inteira com a voz do Radar (VoxCPM2, grátis, no próprio GitHub) e guarda no R2 (app-an-audios/m/<slug>.mp3).
O app mostra o "Ouvir a matéria" quando o áudio existe. Mais nova primeiro; para quando acaba o tempo da rodada.
Uso: python audios.py <minutos>"""
import html, json, os, re, subprocess, sys, time, unicodedata, urllib.request, inspect

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
ESTADO = os.path.join(AQUI, '..', 'estado', 'audios.json')
VOZ = os.path.join(RAIZ, 'vozes-padrao', 'masculina.wav')
TEXTO_VOZ = ("As escolas de samba do Grupo Especial do Rio de Janeiro apresentam minidesfiles na Cidade do Samba, "
             "na Zona Portuária. A entrada é solidária: basta levar um quilo de alimento não perecível. "
             "É a festa do samba, patrimônio da cultura negra brasileira, aberta para todo mundo.")
LIMITE = float(sys.argv[1] if len(sys.argv) > 1 else 50) * 60
INICIO = time.time()


def slug(t):
    t = unicodedata.normalize('NFD', t.replace('º', '').replace('ª', ''))
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


RODAPE = re.compile(r'privacidade|cookies|site de origem|termos de uso|leia (mais|tamb[ée]m) (em|no)|publicado originalmente', re.I)


def texto_plano(h):
    h = re.sub(r'<(figure|iframe|script|style)[\s\S]*?</\1>', ' ', h or '', flags=re.I)
    h = re.sub(r'<p\b[^>]*>[\s\S]*?</p>', lambda m: '' if RODAPE.search(m.group(0)) else m.group(0), h, flags=re.I)
    h = re.sub(r'</(p|h\d|li|blockquote)>', '\n', h, flags=re.I)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def para_fala(t):
    """Texto falado: sem siglas e símbolos que a voz lê errado."""
    t = re.sub(r'R\$\s?([\d.]+),(\d{2})', lambda m: f"{m.group(1)} reais e {int(m.group(2))} centavos" if int(m.group(2)) else f"{m.group(1)} reais", t)
    t = re.sub(r'R\$\s?([\d.]+)', r'\1 reais', t)
    for a, b in [(r'\bnº\s?', 'número '), (r'\bSP\b', 'São Paulo'), (r'\bkm\b', 'quilômetros'), (r'%', ' por cento'),
                 (r'\bPM\b', 'Polícia Militar'), (r'\bGCM\b', 'Guarda Civil Municipal'), (r'\bUPA\b', 'U P A'), (r'(\d)h(\d\d)', r'\1 horas e \2'), (r'(\d)h\b', r'\1 horas')]:
        t = re.sub(a, b, t)
    return re.sub(r'\s+', ' ', t).strip()


def frases(t, tam=280):
    partes, atual = [], ''
    for f in re.split(r'(?<=[.!?:;])\s+', t):
        if len(atual) + len(f) < tam: atual = (atual + ' ' + f).strip()
        else:
            if atual: partes.append(atual)
            atual = f
    if atual: partes.append(atual)
    return partes


def candidatas():
    lista = []
    try:
        pub = json.load(open(os.path.join(RAIZ, 'araraquara', 'estado', 'publicadas.json'), encoding='utf-8'))
        corte = time.time() - 2 * 86400
        for m in pub:
            if not m.get('titulo') or not m.get('publicado_em'): continue
            try:
                from datetime import datetime
                quando = datetime.fromisoformat(m['publicado_em'].replace('Z', '+00:00')).timestamp()
            except Exception:
                continue
            if quando > corte:
                lista.append((quando, m['titulo'], m.get('linha_fina', ''), m.get('corpo_html', '')))
    except Exception as e:
        print('publicadas:', e)
    try:
        xml = urllib.request.urlopen(urllib.request.Request('https://www.araraquaranews.com.br/noticias.xml', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode('utf-8', 'ignore')
        from email.utils import parsedate_to_datetime
        for it in xml.split('<item>')[1:]:
            pega = lambda tag: html.unescape(re.sub(r'^<!\[CDATA\[|\]\]>$', '', (re.search(rf'<{tag}[^>]*>([\s\S]*?)</{tag}>', it) or [None, ''])[1]).strip())
            if re.search('falecimento', pega('category'), re.I): continue
            try: quando = parsedate_to_datetime(pega('pubDate')).timestamp()
            except Exception: quando = time.time()
            lista.append((quando, re.sub('<[^>]+>', '', pega('title')), re.sub('<[^>]+>', '', pega('description')), pega('content:encoded')))
    except Exception as e:
        print('rss:', e)
    vistos, saida = set(), []
    for q, ti, lf, corpo in sorted(lista, reverse=True):
        s = slug(ti)
        if s in vistos or len(texto_plano(corpo)) < 200: continue
        vistos.add(s); saida.append((s, ti, lf, corpo))
    return saida


def main():
    feitas = set(json.load(open(ESTADO)))
    fila = [c for c in candidatas() if c[0] not in feitas]
    print(len(fila), 'matérias sem áudio')
    if not fila: return
    import soundfile as sf
    from voxcpm import VoxCPM
    modelo = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False)
    taxa = getattr(getattr(modelo, 'tts_model', None), 'sample_rate', 48000)
    codigo = ''
    for alvo in (modelo.generate, getattr(modelo, '_generate', None), getattr(getattr(modelo, 'tts_model', None), 'generate', None)):
        try: codigo += inspect.getsource(alvo) if alvo else ''
        except Exception: pass
    ref = {'prompt_wav_path': VOZ, 'prompt_text': TEXTO_VOZ} if 'prompt_text' in codigo else {}
    if 'reference_wav_path' in codigo: ref['reference_wav_path'] = VOZ
    os.makedirs('/tmp/aud', exist_ok=True)
    for s, ti, lf, corpo in fila:
        if time.time() - INICIO > LIMITE: print('tempo da rodada acabou'); break
        t0 = time.time()
        texto = para_fala(f"{ti}. {lf}. " + texto_plano(corpo))
        lista_wav = []
        for i, fr in enumerate(frases(texto)):
            w = modelo.generate(text=fr, cfg_value=2.0, inference_timesteps=10, **ref)
            arq = f'/tmp/aud/{i:03d}.wav'; sf.write(arq, w, taxa); lista_wav.append(arq)
        with open('/tmp/aud/lista.txt', 'w') as f:
            for a in lista_wav: f.write(f"file '{a}'\n")
        mp3 = f'/tmp/aud/{s}.mp3'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', '/tmp/aud/lista.txt',
                        '-af', 'loudnorm=I=-16:TP=-1.5', '-ac', '1', '-ar', '44100', '-b:a', '64k', mp3], check=True)
        subprocess.run(['npx', '-y', 'wrangler@4', 'r2', 'object', 'put', f'app-an-audios/m/{s}.mp3', '--file', mp3,
                        '--content-type', 'audio/mpeg', '--remote'], check=True, cwd=AQUI)
        for a in lista_wav: os.remove(a)
        feitas.add(s)
        json.dump(sorted(feitas), open(ESTADO, 'w'), ensure_ascii=False, indent=0)
        print(f'áudio pronto: {ti} ({int(time.time() - t0)} s)', flush=True)


main()
