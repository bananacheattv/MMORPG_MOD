# mix_short.py timeline.json video_muette.mp4 sortie.mp4
# Mixe : musique (baissee sous la voix), voix IA, bruitages ; tout est decrit dans timeline["audio"].
import json, os, subprocess, sys
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/main/resources/assets/mmorpg/sounds/')
tl=json.load(open(sys.argv[1])); a=tl['audio']; dur=sum(s['dur'] for s in tl['segments'])
mus=a.get('music')
if mus:
    mus=mus if mus.startswith('/') else S+'music/'+mus
    args=['ffmpeg','-y','-loglevel','error','-i',sys.argv[2],'-ss',str(a.get('start',0)),'-t',str(dur),'-i',mus]
    flt=[f"[1:a]volume={a.get('mvol',0.8)},afade=t=in:d=0.15,afade=t=out:st={dur-1.2}:d=1.2[m0]"]
else:   # sans musique : piste muette (le son tendance est ajoute dans l'application)
    args=['ffmpeg','-y','-loglevel','error','-i',sys.argv[2],'-f','lavfi','-t',str(dur),'-i','anullsrc=r=48000:cl=stereo']
    flt=['[1:a]anull[m0]']
n=2; mixin=[]
if a.get('voice'):
    args+=['-i',a['voice']]; d=int(a.get('voiceAt',0.3)*1000)
    flt.append(f"[{n}:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume={a.get('vvol',1.9)},adelay={d}|{d},apad,asplit=2[v][vk]"); n+=1
    flt.append("[m0][vk]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[m]"); mixin.append('[v]')
else: flt.append('[m0]anull[m]')
for i,(name,t,v) in enumerate(a.get('sfx',[])):
    args+=['-i',S+f'sfx/{name}.ogg']; d=int(t*1000)
    flt.append(f'[{n}:a]volume={v},adelay={d}|{d}[f{i}]'); mixin.append(f'[f{i}]'); n+=1
flt.append('[m]'+''.join(mixin)+f'amix=inputs={len(mixin)+1}:normalize=0:duration=first,atrim=0:{dur},loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000[a]')
args+=['-filter_complex',';'.join(flt),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[3]]
subprocess.run(args,check=True)
