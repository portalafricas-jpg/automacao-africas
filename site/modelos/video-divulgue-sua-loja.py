"""python monta.py ver|final  -> usa tempos.json se existir; senão, tempos estimados"""
import json,os,sys,subprocess,base64,re
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
FT=subprocess.run(['fc-match','-f','%{file}','Poppins:bold'],capture_output=True,text=True).stdout
P='/tmp/prev/camp/'; U='file://'+P
falas=["Sua loja posta todo dia no Instagram. Mas quem é de Araraquara está vendo?","Agora, o seu post também aparece dentro das notícias do Araraquara News.","A pessoa lê a notícia, encontra a sua loja e, com um toque, já está no seu Instagram.","E você não tem trabalho nenhum. Postou, o site atualiza sozinho, a cada quinze minutos.","É a força de quem teve mais de um milhão e quatrocentas mil visualizações em trinta dias, só no Instagram.","Quer a sua loja aqui? Comente loja e receba tudo no direct."]
if os.path.exists(P+'voz/tempos.json'): T=json.load(open(P+'voz/tempos.json'))
else:
    T=[]
    for f in falas:
        w=f.split(); d=len(f)*.066; k=d/sum(map(len,w)); t=0; pp=[]
        for x in w: pp.append((t,t+len(x)*k)); t+=len(x)*k
        T.append({'texto':f,'dur':d,'palavras':pp})
VIRA={0:'Mas',2:'toque,',5:'Comente'}
F=[];leg=[];t=.15
for i,x in enumerate(T):
    ini=t; w=x['texto'].split(); pal=[(ini+a,ini+b) for a,b in x['palavras']]
    f={'cena':0 if i==0 else ini-.2,'fala':ini}
    if i in VIRA: f['vira']=pal[w.index(VIRA[i])][0]
    if i==2: f['en']=pal[w.index('encontra')][0]
    F.append(f)
    g=[]
    def fecha():
        global g
        if g: leg.append({'a':g[0]['a']-.05,'b':g[-1]['b']+.25,'p':g}); g=[]
    for j,(z,(a,b)) in enumerate(zip(w,pal)):
        b2=pal[j+1][0] if j+1<len(pal) else b+.1
        lim=z.strip('.,?').upper() if i==5 and z=='loja' and w[j-1]=='Comente' else z.strip('.')
        g.append({'t':lim,'a':a,'b':max(b,b2)})
        if len(g)==4 or z[-1] in '.?!' or z[-1]==',' and len(g)>1: fecha()
    fecha(); t=ini+x['dur']+(.3 if i<5 else 0)
for a,b in zip(leg,leg[1:]): a['b']=min(a['b'],b['a'])
dur=t+1.6
K={'falas':F,'leg':leg,'dur':dur,'rola':860,'cli':[
 dict(nome='Galpão Estofados',arroba='@galpaoestofados',logo=U+'galpaoestofados-logo.jpg',foto=U+'galpaoestofados-DhLQf2zBKZO.jpg',pos='50% 62%'),
 dict(nome='Unimed Araraquara',arroba='@unimedararaquara',logo=U+'unimedararaquara-logo.jpg',foto=U+'unimedararaquara-DgpUZKCBtwD.jpg',pos='50% 100%'),
 dict(nome='Skinão da Construção',arroba='@skinaodaconstrucao_',logo=U+'skinao-logo.jpg',foto=U+'skinao-DgxOkU9BOtv.jpg',pos='50% 60%')]}
h=open(P+'video.html').read().replace('FOTO1',U+'museu1.jpg').replace('FOTO2',U+'museu2.jpg').replace('LOGO','file:///tmp/prev/wa/logo.png').replace('DADOS',json.dumps(dict(K,g2=dict(K['cli'][0],foto=U+'galpaoestofados-DhK4YU5Qk2_.jpg',pos='50% 66%')),ensure_ascii=False)); open(P+'v.html','w').write(h)
print('duração',round(dur,1),[round(f['cena'],1) for f in F])
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1920}); g.on('pageerror',lambda e:print('ERRO',e)); g.goto('file://'+P+'v.html'); g.wait_for_timeout(700)
    if sys.argv[1]=='ver':
        cs=[f['cena'] for f in F]+[dur]; ts=[1.4,F[0]['vira']+.9,cs[1]+1,cs[1]+3.3,F[2]['en']+.5,F[2]['vira']-.02,F[2]['vira']+1.1,cs[3]+1.2,cs[3]+4.8,cs[4]+5.8,F[5]['vira']+.6]
        W=Image.new('RGB',(4*450+10,3*850),'white')
        for i,x in enumerate(ts): g.evaluate(f'quadro({x})'); g.evaluate("i=>{if(i==9)document.getElementById('leg').innerHTML=''}",i); g.screenshot(path='/tmp/q.jpg',type='jpeg',quality=80); W.paste(Image.open('/tmp/q.jpg').resize((440,782)),((i%4)*450+10,(i//4)*850+58)); ImageDraw.Draw(W).text(((i%4)*450+230,(i//4)*850+30),str(i+1),fill='#dc1e26',anchor='mm',font=ImageFont.truetype(FT,42))
        W.save(P+'ver.jpg')
    else:
        ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',P+'mudo.mp4'],stdin=subprocess.PIPE)
        for i in range(int(dur*30)): g.evaluate(f'quadro({i/30})'); ff.stdin.write(g.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); ff.wait()
        ent=[];fil='';
        for i,f in enumerate(F): ent+=['-i',P+f'voz/fala{i}.wav']; d=int(f['fala']*1000); fil+=f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[v{i}];'
        fil+=''.join(f'[v{i}]' for i in range(6))+f'amix=6:normalize=0,apad,atrim=0:{dur},highpass=f=70,acompressor=threshold=-20dB:ratio=3,asplit[v][k];[6:a]aresample=48000,atrim=0:{dur},volume=0.32,afade=t=out:st={dur-1.5}:d=1.5[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mm];[v][mm]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[o]'
        subprocess.run(['ffmpeg','-y','-v','error',*ent,'-i','/home/claude/automacao-africas/musicas/noticias-1.mp3','-i',P+'mudo.mp4','-filter_complex',fil,'-map','7:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',str(dur),P+'divulgue-sua-loja.mp4'],check=True)
    b.close()
