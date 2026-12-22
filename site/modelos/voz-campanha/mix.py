import json,subprocess
P='/tmp/prev/camp/';T=json.load(open(P+'voz/tempos.json'));t=.5;ini=[]
for x in T: ini.append(t);t+=x['dur']+.65
dur=t+1.3;ent=[];f=''
for i,a in enumerate(ini): ent+=['-i',P+f'voz/fala{i}.wav'];d=int(a*1000);f+=f'[{i}:a]aformat=channel_layouts=stereo,adelay={d}|{d}[v{i}];'
f+=''.join(f'[v{i}]' for i in range(6))+f'amix=6:normalize=0,apad,atrim=0:{dur},highpass=f=70,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-15:TP=-1.5,aresample=48000,asplit[v][k];[6:a]aresample=48000,atrim=0:{dur},loudnorm=I=-24:TP=-3,aresample=48000,afade=t=in:d=0.3,afade=t=out:st={dur-1.6}:d=1.6[m];[m][k]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500[mm];[v][mm]amix=2:normalize=0,alimiter=limit=0.84[o]'
subprocess.run(['ffmpeg','-y','-v','error',*ent,'-i','/home/claude/automacao-africas/musicas/afrobeat-1.mp3','-filter_complex',f,'-map','[o]','-ar','48000','-b:a','192k',P+'narracao-com-musica-e-respiro.mp3'],check=True);print(round(dur,1),[round(a,1) for a in ini])
