import json,subprocess,numpy as np,wave,os
D='/tmp/prev/camp/voz2/';O='/tmp/prev/camp/voz/';SR=48000
T=json.load(open(D+'tempos.json'));CORTE={1:'Agora,',2:'Com',3:'O',4:'E,',5:'Comente'};EXTRA=.45
for i,x in enumerate(T):
    vel=.88 if i==1 else .94
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f'fala{i}.wav','-af',f'atempo={vel}','-ar',str(SR),'-ac','1','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
    p=[[s/vel,e/vel] for s,e in x['palavras']]; w=x['texto'].split()
    e=np.array([np.sqrt((a[k:k+480]**2).mean()) for k in range(0,len(a)-480,480)])/32768      # passos de 10 ms
    if i==1:      # a medição das palavras falhou: reparte por letras dentro de cada frase
        q=[k for k in range(60,len(e)-60)]; 
    if i in CORTE:
        j=w.index(CORTE[i]) if i!=2 else w.index('Com')
        alvo=p[j][0] if i!=1 else 1.25/vel
        lo,hi=int(max(0,alvo-.45)*100),int((alvo+.35)*100); m=np.convolve(e,np.ones(12)/12,'same'); c=(lo+int(np.argmin(m[lo:hi])))/100
        if i==1:
            fim=len(a)/SR-.35
            for ini,f2,idx in((0,c-.1,range(j)),(c+.1,fim,range(j,len(w)))):
                tot=sum(len(w[k]) for k in idx);t=ini
                for k in idx: d=(f2-ini)*len(w[k])/tot;p[k]=[t,t+d];t+=d
        n=int(c*SR);a=np.concatenate([a[:n],np.zeros(int(EXTRA*SR),np.float32),a[n:]]);
        p=[[s+EXTRA,f+EXTRA] if k>=j else [s,min(f,c)] for k,(s,f) in enumerate(p)]; print(i,'corte',round(c,2),'nível',round(float(m[int(c*100)]),4),w[j-1],'|',w[j])
    f=wave.open(O+f'fala{i}.wav','wb');f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(a.astype(np.int16).tobytes());f.close()
    x['dur']=len(a)/SR;x['palavras']=p
json.dump(T,open(O+'tempos.json','w'),ensure_ascii=False)
