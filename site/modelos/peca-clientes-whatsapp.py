import json,os,sys
from playwright.sync_api import sync_playwright
C=json.load(open('/tmp/cl/clientes.json'))['clientes']; alvo=sys.argv[1:] 
for c in C:
    for k in('imagem','logo'): c[k]='file:///tmp/cl/'+os.path.basename(c[k])
def html(c):
    b=lambda n,t,s:f'<div class=b><i>{n}</i><div><b>{t}</b><span>{s}</span></div></div>'
    return f'''<meta charset=utf-8><style>*{{box-sizing:border-box;margin:0;font-family:Poppins,Arial}}body{{width:1080px;height:1350px;background:#0e0e0e;color:#fff;padding:52px 56px;position:relative;overflow:hidden;border-top:16px solid #dc1e26}}
.t{{display:flex;align-items:center;gap:18px;font-weight:700;font-size:28px}}.t img{{width:74px;border-radius:50%}}h1{{font-size:52px;line-height:1.12;font-weight:800;margin:20px 0 12px}}h1 em{{color:#ff3b43;font-style:normal}}
.m{{display:flex;gap:44px}}.p{{width:440px;height:596px;border:10px solid #333;border-radius:44px;background:#fff;color:#111;overflow:hidden;padding:20px 18px;flex:none}}.p p{{font-size:16px;color:#888;line-height:1.5}}
.k{{border:1px solid #ddd;border-radius:14px;overflow:hidden;margin-top:6px}}.k .h{{display:flex;gap:12px;align-items:center;padding:11px}}.k .h img{{width:46px;height:46px;border-radius:50%;object-fit:cover}}.k .f{{width:100%;height:310px;object-fit:contain;background:#f3f3f3;display:block}}
.bt{{display:flex;gap:8px;padding:4px 12px 14px}}.bt a{{flex:1;text-align:center;font-size:14px;font-weight:600;padding:9px 4px;border-radius:8px;border:1px solid #ccc;color:#444}}.bt a+a{{background:#dc1e26;border-color:#dc1e26;color:#fff}}
.sub{{font-size:25px;color:#ccc;margin-bottom:22px}}.num{{position:absolute;left:56px;right:56px;bottom:172px;display:flex;gap:16px}}.num div{{flex:1;background:#1c1c1c;border-radius:16px;padding:16px 18px;font-size:20px;line-height:1.3;color:#ccc}}.num b{{display:block;font-size:38px;color:#fff;line-height:1.2}}.b{{display:flex;gap:18px;margin-bottom:22px}}.b i{{flex:none;width:52px;height:52px;border-radius:50%;background:#dc1e26;font-style:normal;font-weight:800;font-size:27px;display:flex;align-items:center;justify-content:center}}.b b{{display:block;font-size:28px;line-height:1.2;margin-bottom:6px}}.b span{{font-size:22px;line-height:1.35;color:#ccc;display:block}}
.r{{position:absolute;left:56px;right:56px;bottom:36px;font-size:25px;line-height:1.35;background:#dc1e26;border-radius:16px;padding:18px 26px;color:#fff}}.r b{{color:#fff;font-size:29px;display:block}}</style>
<div class=t><img src="file:///tmp/prev/wa/logo.png">Araraquara News</div><h1>{c['nome']}, seu próximo {'visitante' if c['usuario'].startswith('seicho') else 'cliente'} <em>está lendo a notícia</em></h1><div class=sub>Nova tecnologia para divulgar seu Instagram e {'atrair mais gente' if c['usuario'].startswith('seicho') else 'ajudar você a vender mais'}</div>
<div class=m><div class=p><p>...fim da notícia que o morador acabou de ler.</p><p style="font-size:12px;margin-top:10px">PUBLICIDADE</p><div class=k><div class=h><img src="{c['logo']}"><div><b style="font-size:18px">{c['nome']}</b><div style="font-size:14px;color:#777">@{c['usuario']}</div></div></div><img class=f src="{c['imagem']}"><div style="padding:12px;font-size:15px;line-height:1.4;max-height:78px;overflow:hidden">{c['texto']}</div><div class=bt><a>Ver no Instagram</a><a>Divulgue sua loja</a></div></div></div>
<div style="padding-top:16px">{b(1,'Atualização em tempo real','Postou no Instagram, o site atualiza sozinho, a cada 15 minutos. Sem arte e sem trabalho para você.')}{b(2,'Para quem é daqui','Sua marca diante de quem mora na região e pode '+('conhecer você.' if c['usuario'].startswith('seicho') else 'comprar de você.'))}{b(3,'Clicou e vê seu Instagram','Um toque leva o leitor direto para a sua publicação.')}{b(4,'Na hora da atenção','Seu post aparece para quem está lendo, e não perdido no meio de mil outros.')}</div></div>
<div class=num><div><b>10 milhões</b>de acessos por mês no site</div><div><b>1,4 milhão</b>de visualizações no Instagram em 30 dias</div><div><b>Quase 16 mil</b>seguidores, e crescendo todo dia</div></div><div class=r><b>Inédito em Araraquara.</b> E em 2027 vem mais novidade para quem está com a gente.</div>'''
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1350})
    for c in C:
        if alvo and c['usuario'] not in alvo: continue
        open('/tmp/prev/wa/x.html','w').write(html(c)); g.goto('file:///tmp/prev/wa/x.html'); g.wait_for_timeout(300); n='/tmp/prev/wa/araraquara-news-'+c['usuario'].replace('.','-')+'.png'; g.screenshot(path=n); print(n)
    b.close()
