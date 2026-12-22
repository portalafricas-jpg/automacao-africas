import sys
from playwright.sync_api import sync_playwright
h='''<meta charset=utf-8><style>*{box-sizing:border-box;margin:0;font-family:Poppins,Arial}body{width:1080px;height:1350px;background:#0e0e0e;color:#fff;border-top:16px solid #dc1e26;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:70px}
img{width:400px;height:400px;border-radius:50%}.n{font-size:62px;font-weight:800;margin-top:34px}.l{width:120px;height:8px;background:#dc1e26;margin:50px 0}h1{font-size:66px;line-height:1.15;font-weight:800}h1 em{font-style:normal;color:#ff3b43}p{font-size:32px;color:#ccc;margin-top:34px;line-height:1.4}</style>
<img src="file://%s"><div class=n>Araraquara News</div><div class=l></div><h1>Nova tecnologia para <em>divulgar você</em></h1><p><b style="color:#fff">Inédito em Araraquara.</b><br>Seu Instagram dentro do nosso site, atualizado sozinho.</p>'''.replace('%s',sys.argv[1])
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1350}); open('/tmp/prev/wa/c.html','w').write(h); g.goto('file:///tmp/prev/wa/c.html'); g.wait_for_timeout(300); g.screenshot(path='/tmp/prev/wa/1-capa-araraquara-news.png'); b.close()
