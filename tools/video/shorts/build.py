# shorts/build.py : genere les timelines des 10 shorts (voix IA + sous-titres au mot) -> shorts/tl/NN.json (voix edge-tts .mp3 + .vtt au mot dans tools/video/voix/ ou $VOIX ; musique_29s.wav = musique_bande_annonce.py)
import json, re, os, subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); VID=os.path.dirname(HERE)
V=os.environ.get('VOIX', VID+'/voix/'); OUT=HERE+'/tl/'; os.makedirs(OUT,exist_ok=True)
HL={'aeloria','citadelle','vide','guerrier','mage','archer','paladin','talents','cent.','ignis','quatre','phases','brutale','énormes','archimage','vingt-sept','montures','dragon','sept','mythique','trente-six','panoplies','style','quarante','monstres','3d','peur','familiers','ailes','auras','mmorpg','minecraft','bio','forge','alchimie','donjons','guildes','commentaire','lion','griffon','mammouth','caisses','sorts','dégâts','voler'}
VI={'laquelle','combien','lequel','avis','tente'}
def ts(x):h,m,s=x.split(':');return int(h)*3600+int(m)*60+float(s)
def vtt(f):
    return [(ts(a),ts(b),w.strip()) for a,b,w in re.findall(r'(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)\n(.+)',open(f,encoding='utf-8').read())]
def dur(f):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def caps(words,at):
    out=[];cur=[]
    for i,(a,b,w) in enumerate(words):
        cur.append((a,b,w)); nxt=words[i+1][0] if i+1<len(words) else None
        txt=' '.join(x[2] for x in cur)
        if len(cur)>=3 or w[-1] in '.,?!' or nxt is None or nxt-b>0.28 or len(txt)>15:
            out.append(cur);cur=[]
    res=[]
    for k,c in enumerate(out):
        t0=c[0][0]+at-0.05; t1=(out[k+1][0][0]+at-0.05) if k+1<len(out) else c[-1][1]+at+0.5
        t1=min(t1,c[-1][1]+at+0.7)
        ws=[]
        for a,b,w in c:
            lw=w.lower().strip('.,?!'); mark='*' if lw in HL or lw+'.' in HL else ('_' if lw in VI else '')
            ws.append(mark+w.rstrip(',.'))
        res.append({'t0':round(t0,3),'t1':round(t1,3),'text':' '.join(ws),'wt':[round(a-c[0][0],3) for a,b,w in c],'y':1150,'size':100 if len(' '.join(ws))<14 else 88})
    return res
# (clip|ui:nom, in, dur, options) ; dur None = remplit jusqu'a la fin
S={
'01_hub':dict(music='aeloria_theme.ogg',start=40,hook='Bienvenue à Aeloria',segs=[('drone',0,3.6,{}),('dragon',.3,2.0,{}),('heros',.5,1.6,{}),('final',0,None,{'punch':0})]),
'02_classes':dict(music=VID+'/musique_29s.wav',start=6,hook='Quelle classe ?',segs=[('classe_guerrier',.5,1.1,{}),('classe_mage',.8,.62,{}),('classe_archer',.8,.41,{}),('classe_tank',.6,1.6,{}),('ui:talents',0,1.6,{}),('classe_guerrier',1.6,1.7,{}),('classe_mage',1.8,1.4,{}),('classe_archer',1.8,1.3,{}),('classe_tank',1.5,None,{})]),
'03_boss':dict(music='donjon_forteresse_infernale.ogg',start=48,hook='Boss · 4 phases',segs=[('boss',0,2.8,{'shake':[1.2]}),('boss_titan',.5,1.5,{}),('boss_neant',.5,1.5,{}),('boss',2.8,2.6,{'shake':[.4,1.6]}),('heros',.5,None,{})]),
'04_mage':dict(music='aeloria_mines.ogg',start=41,hook='Le Mage',segs=[('mage',0,2.4,{}),('classe_mage',0,2.2,{}),('mage',2.4,2.0,{}),('classe_mage',2.2,None,{})]),
'05_montures':dict(music='aeloria_hub.ogg',start=81,hook='27 montures',segs=[('montures',0,2.6,{}),('dragon',.3,2.4,{}),('montures',3.2,1.8,{}),('montures',1.0,None,{'punch':.08})]),
'06_caisses':dict(music=VID+'/musique_29s.wav',start=16,hook='Ouverture de caisses',segs=[('caisses',0,3.4,{}),('ui:cosmetiques',0,1.2,{}),('caisses',3.0,None,{'punch':0})]),
'07_armures':dict(music='aeloria_cite.ogg',start=60,hook='36 panoplies',segs=[('armures',0,6.0,{'punch':.06}),('classe_tank',.5,1.6,{}),('classe_guerrier',.5,None,{})]),
'08_bestiaire':dict(music='donjon_crypte_gobeline.ogg',start=163,hook='+40 monstres',segs=[('bestiaire2',0,2.6,{}),('bestiaire',0,2.2,{}),('boss_titan',0,2.0,{}),('boss_neant',0,None,{})]),
'09_style':dict(music='aeloria_plaines.ogg',start=87,hook='Ton style',segs=[('familiers',0,2.2,{}),('ailes',0,2.4,{}),('heros',0,2.0,{}),('familiers',2.4,None,{})]),
'10_tout':dict(music=VID+'/musique_29s.wav',start=4,hook='Un vrai MMORPG',segs=[('ui:forge',0,.75,{}),('ui:alchimie',0,.75,{}),('ui:metiers',0,.75,{}),('ui:donjons',0,.75,{}),('ui:cosmetiques',0,.8,{}),('ui:bestiaire',0,.9,{}),('drone',0,1.6,{}),('boss',2.8,1.6,{'shake':[.3]}),('dragon',.5,1.6,{}),('final',0,None,{'punch':0})]),
}
for name,d in S.items():
    at=0.35; vd=dur(V+name+'.mp3'); t0=round(at+vd+0.3,2); total=round(t0+2.4,2)
    segs=[];acc=0
    for clip,i,dd,o in d['segs']:
        if dd is None: dd=round(total-acc,3)
        s={'in':i,'dur':dd,'zoom':o.get('zoom',[1.0,1.08])}
        if clip.startswith('ui:'): s['ui']='ui/'+clip[3:]+'.png'
        else: s['clip']=clip
        for k in ('shake','punch'):
            if k in o: s[k]=o[k]
        segs.append(s); acc+=dd
    cuts=[];a=0
    for s in segs[:-1]: a+=s['dur']; cuts.append(round(a,3))
    sfx=[('whoosh',max(0,c-.12),.28) for c in cuts]+[('boom',t0-.05,.55),('levelup',t0+.1,.35)]
    cp=caps(vtt(V+name+'.vtt'),at)
    cp.insert(0,{'t0':0,'t1':2.2,'text':'','chip':d['hook'],'chipY':330,'y':330,'size':10})
    tl={'segments':segs,'captions':cp,'outro':{'t0':t0,'sub':'Lien en <span style="color:#ffcf4a">bio</span>'},
        'audio':{'music':d['music'],'start':d['start'],'mvol':0.55,'voice':V+name+'.mp3','voiceAt':at,'sfx':sfx}}
    json.dump(tl,open(OUT+name+'.json','w'),ensure_ascii=False,indent=1)
    print(name,total,'s',len(cp),'captions')
