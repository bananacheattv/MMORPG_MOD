import os
# mixage.py (v3 : MUSIC=/chemin/trailer.wav START=0 MVOL=1.2 ; sans musique : MVOL=0) video_muette.mp4 sortie.mp4 : musique + bruitages calés sur le montage
import subprocess, sys
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../src/main/resources/assets/mmorpg/sounds/')
import os
m0=os.environ.get('MUSIC','aeloria_theme.ogg'); music=m0 if m0.startswith('/') else S+'music/'+m0; start=float(os.environ.get('START','40')); dur=29.6
fx=[ # (fichier, instant, volume)
 ('whoosh',3.72,0.7),('whoosh',6.15,0.5),('boom',8.12,1.0),('growl',8.5,0.6),('warrior',9.3,0.5),
 ('arcane',11.6,0.6),('whoosh',13.45,0.7),('whoosh',16.40,0.5),('rise',18.4,0.5),('coins',19.9,0.6),('fanfare',20.3,0.45),
 ('chime',21.77,0.4),('chime',22.26,0.4),('chime',22.75,0.4),('chime',23.24,0.4),('chime',23.73,0.4),('chime',24.22,0.4),
 ('boom',25.25,0.8),('levelup',25.4,0.5)]
args=['ffmpeg','-y','-loglevel','error','-i',sys.argv[1],'-ss',str(start),'-t',str(dur),'-i',music]
mv=os.environ.get('MVOL','0.9'); flt=[f'[1:a]volume={mv},afade=t=in:d=0.2,afade=t=out:st={dur-1.0}:d=1.0[m]']
for i,(n,t,v) in enumerate(fx):
    args+=['-i',S+f'sfx/{n}.ogg']
    d=int(t*1000)
    flt.append(f'[{i+2}:a]volume={v},adelay={d}|{d}[f{i}]')
flt.append('[m]'+''.join(f'[f{i}]' for i in range(len(fx)))+f'amix=inputs={len(fx)+1}:normalize=0:duration=first,alimiter=limit=0.95,volume=0.75[a]')
args+=['-filter_complex',';'.join(flt),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[2]]
subprocess.run(args,check=True)
