# build3.py : shorts de 30 s+ tournes dans le spawn, accroche des la 1re seconde, coupes rapides, sans musique (son tendance ajoute dans TikTok) ; coupes calees sur les mots de la voix (mot-cle -> plan), sous-titres au mot
import json, re, os, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); VID=os.path.dirname(HERE)
V=os.environ.get('VOIX', VID+'/voix/'); OUT=HERE+'/tl/'; os.makedirs(OUT,exist_ok=True)
FR=VID+'/montage/frames/'
LEN={c:len(os.listdir(FR+c))/30 for c in os.listdir(FR) if not c.startswith('w_')}
HL={'aeloria','mmorpg','minecraft','citadelle','vide','dragon','hub','monde','guerrier','mage','archer','paladin','tank','talents','cent','cent.','ignis','quatre','phases','brutale','titan','néant','boss','dévastateurs','archimage','vingt-sept','montures','lion','mammouth','griffon','sept','mythique','spectaculaire','fou','trente-six','panoplies','3d','vingt','gladiateur','quarante','monstres','minotaures','hydre','familiers','phénix','ailes','auras','style','forge','alchimie','métiers','pêche','donjons','guildes','pvp','bio','bio.','énormes','rareté','dangereuses','équipe'}
VI={'laquelle','lequel','combien','quoi','attends','avis','commentaire','commentaire.','tente'}
def ts(x):h,m,s=x.split(':');return int(h)*3600+int(m)*60+float(s)
def vtt(f):return [(ts(a),ts(b),w.strip()) for a,b,w in re.findall(r'(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)\s*\n(.+)',open(f,encoding='utf-8').read())]
def dur(f):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def norm(w):return re.sub(r"^(?:[ldjnmtsc]|qu)['’]",'',w.lower()).strip('.,?!:;…«»"\'')
def caps(words,at):
    out=[];cur=[]
    for i,(a,b,w) in enumerate(words):
        cur.append((a,b,w)); nxt=words[i+1][0] if i+1<len(words) else None
        txt=' '.join(x[2] for x in cur)
        if len(cur)>=3 or w[-1] in '.,?!:…' or nxt is None or nxt-b>0.28 or len(txt)>15: out.append(cur);cur=[]
    res=[]
    for k,c in enumerate(out):
        t0=c[0][0]+at-0.05; t1=(out[k+1][0][0]+at-0.05) if k+1<len(out) else c[-1][1]+at+0.5
        t1=min(t1,c[-1][1]+at+0.7); ws=[]
        for a,b,w in c:
            lw=norm(w); mark='*' if lw in HL else ('_' if lw in VI else '')
            ws.append(mark+w.rstrip(',.:…'))
        txt=' '.join(ws).replace('*','').replace('_','')
        res.append({'t0':round(t0,3),'t1':round(t1,3),'text':' '.join(ws),'wt':[round(a-c[0][0],3) for a,b,w in c],'y':1150,'size':100 if len(txt)<14 else 88})
    return res
# plans : 'clip' ou 'clip@in' ou 'ui:nom'
S={
'01_hub':dict(hook3='Ce serveur Minecraft est un *vrai *MMORPG',open='dragon@.5',music='aeloria_theme.ogg',start=36,hook='Bienvenue à Aeloria',first='drone',pool=['drone','sp_marche','sp_port','dragon','heros','sp_chateau'],
  cues=[('bienvenue','drone@1'),('château','sp_chateau'),('port','sp_port'),('marché','sp_marche'),('forges','sp_marche@2.5'),('auberge','sp_halles'),('dragon','dragon'),('spawn','drone@3.5'),('monde','final@1.5'),('régions','sp_moulin'),('monstres','bestiaire2'),('secrets','heros'),('prêt','dragon@2.5'),('lien','final@0.5')]),
'02_classes':dict(hook3='Quelle *classe tu prends ?',open='classe_guerrier@1',music=VID+'/musique_84s.wav',start=13.5,hook='Quelle classe ?',first='heros',pool=['armures','classe_guerrier','classe_mage','classe_archer','classe_tank'],
  cues=[('choisis','ui:classes'),('guerrier','classe_guerrier'),('mage','classe_mage'),('archer','classe_archer'),('paladin','classe_tank'),('protège','armures'),('talents','ui:talents'),('spécialité','classe_mage@2'),('niveau','classe_guerrier@2'),('laquelle','classe_archer@2'),('commentaire','classe_tank@2')]),
'03_boss':dict(hook3='Ce boss a *4 *phases...',open='boss@2.6',music='donjon_forteresse_infernale.ogg',start=40,hook='Boss · 4 phases',first='boss',pool=['boss','boss_titan','boss_neant','heros'],
  cues=[('rigole','boss@2'),('quatre','boss@3.4'),('brutale','boss_titan@.5'),('rapide','boss@4.6'),('enragé','boss_neant@.5'),('équipe','heros'),('titan','boss_titan@2.5'),('avatar','boss_neant@2.5'),('donjons','ui:donjons'),('combien','boss@1'),('tester','boss_titan@3.5')]),
'04_mage':dict(hook3='Le mage est *trop *fort ?',open='mage@1',music='aeloria_mines.ogg',start=35,hook='Le Mage',first='classe_mage',pool=['mage','classe_mage','armures'],
  cues=[('mage','mage'),('sorts','mage@2'),('visée','classe_mage@1'),('nettoyer','mage@1'),('talents','ui:talents'),('robes','classe_mage@2.5'),('archimage','mage@3'),('dévastateurs','classe_mage@.5'),('puissant','mage@.5'),('lien','classe_mage@3')]),
'05_montures':dict(hook3='On peut voler à dos de *dragon',open='dragon@1',music='aeloria_hub.ogg',start=75,hook='27 montures',first='montures',pool=['montures','dragon'],
  cues=[('lion','montures@0'),('éléphant','montures@1.8'),('griffon','montures@3.4'),('modèle','montures@4.4'),('dragon','dragon@0'),('citadelle','dragon@2.5'),('laquelle','montures@2'),('commentaire','dragon@1'),('lien','montures@3')]),
'06_caisses':dict(hook3='Ouverture de la caisse *mythique',open='caisses@2.2',music=VID+'/musique_84s.wav',start=37.5,hook='Ouverture de caisses',first='caisses',pool=['caisses','ui:cosmetiques'],
  cues=[('commune','caisses@.3'),('mythique','caisses@1.2'),('animé','caisses@2'),('spectaculaire','caisses@2.8'),('récompenses','ui:cosmetiques'),('fou','caisses@3.5'),('ouvre','caisses@0'),('roue','caisses@1.5'),('avis','caisses@3'),('chance','caisses@4'),('lien','caisses@2')]),
'07_armures':dict(hook3='*36 *armures en 3D dans Minecraft',open='armures@.5',music='aeloria_cite.ogg',start=55,hook='36 panoplies',first='armures',pool=['armures'],
  cues=[('guerrier','classe_guerrier'),('paladin','classe_tank'),('mage','classe_mage'),('archer','classe_archer'),('modélisée','armures@2'),('pvp','armures@4.5'),('laquelle','armures@6'),('commentaire','classe_guerrier@2')]),
'08_bestiaire':dict(hook3='*+40 *monstres en 3D',open='boss_titan@1',music='donjon_crypte_gobeline.ogg',start=150,hook='+40 monstres',first='bestiaire2',pool=['bestiaire','bestiaire2','boss_titan','boss_neant'],
  cues=[('attaques','bestiaire@0'),('minotaures','bestiaire@1.5'),('hydre','bestiaire@3'),('roi','bestiaire2@1.5'),('région','bestiaire2@3'),('dangereuses','boss_titan@0'),('boss','boss_neant@0'),('bestiaire','ui:bestiaire'),('peur','boss@2'),('commentaire','boss_titan@3')]),
'09_style':dict(hook3='Le perso le plus *stylé ?',open='ailes@1',music='aeloria_plaines.ogg',start=80,hook='Ton style',first='heros',pool=['familiers','ailes','heros'],
  cues=[('familiers','familiers@0'),('phénix','familiers@3.4'),('ailes','ailes@0'),('auras','heros@1'),('apparence','armures@1'),('résultat','ailes@2.5'),('quoi','familiers@1.5'),('commentaire','heros@2.5')]),
'10_tout':dict(hook3='Tout ça dans *Minecraft ?!',open='boss@3',music=VID+'/musique_84s.wav',start=50,hook='Un vrai MMORPG',first='drone',pool=['drone','dragon','heros','final','boss'],
  cues=[('classes','ui:classes'),('talents','ui:talents'),('forge','ui:forge'),('alchimie','ui:alchimie'),('métiers','ui:metiers'),('donjons','ui:donjons'),('boss','boss@3'),('guildes','heros'),('arène','boss_titan'),('montures','montures@1'),('familiers','familiers@1'),('caisses','caisses@1'),('monde','drone@2'),('attends','dragon'),('lien','final')]),
}
for name,d in S.items():
    vf=V+('01_cite' if name=='01_hub' else name)
    if not os.path.exists(vf+'.vtt'): print('  voix absente', name); continue
    at=0.3; words=vtt(vf+'.vtt'); vd=dur(vf+'.mp3')
    t0=round(at+vd+0.2,2); total=max(30.5,round(t0+1.6,2)); t0=round(total-1.6,2)
    # instants de coupe sur les mots-cles
    marks=[(0.0,d['open']),(1.6,d['first'])]; wi=0
    for kw,clip in d['cues']:
        for j in range(wi,len(words)):
            if norm(words[j][2]).startswith(kw):
                tc=round(words[j][0]+at-0.08,3)
                if tc-marks[-1][0]>=0.7: marks.append((tc,clip))
                wi=j+1; break
        else: print('  !! mot introuvable', name, kw)
    marks.append((total,None))
    cur={}; segs=[]; pi=0
    def seg(spec,dd):
        global pi
        if spec.startswith('ui:'): return {'ui':'ui/'+spec[3:]+'.png','in':0,'dur':dd,'tilt':8}
        c,_,i=spec.partition('@'); L=LEN[c]
        i=float(i) if i else cur.get(c,0.0)
        s={'clip':c,'dur':dd,'zoom':[1.0,1.07]}
        if dd>L-0.1: s['in']=0; s['speed']=round((L-0.1)/dd,3)
        else: s['in']=round(min(i,L-dd-0.05),3)
        cur[c]=(s['in']+dd*s.get('speed',1))%max(L-1,1); return s
    for k in range(len(marks)-1):
        a,spec=marks[k]; b=marks[k+1][0]; span=b-a
        # plan trop long -> on alterne avec les plans de remplissage
        parts=max(1,int(span/1.7+0.5))
        for p in range(parts):
            dd=round(span/parts,3)
            sp=spec if p==0 else d['pool'][pi%len(d['pool'])]
            if p>0: pi+=1
            segs.append(seg(sp,dd))
    # dernier plan : fondu vers le logo
    segs[-1]['punch']=0; segs[0]['shake']=[0.05]; segs[0]['punch']=0.25
    cuts=[];a=0
    for s in segs[:-1]: a+=s['dur']; cuts.append(round(a,3))
    sfx=[('boom',0.02,.7),('whoosh',1.48,.4)]+[('whoosh',max(0,c-.12),.22) for c in cuts[1:]]+[('boom',t0-.05,.55),('levelup',t0+.1,.35)]
    cp=[c for c in caps(words,at) if c['t0']>=2.1]; cp.insert(0,{'t0':0,'t1':2.25,'text':d['hook3'],'y':420,'size':112,'per':.07,'chip':d['hook'],'chipY':330})
    tl={'segments':segs,'captions':cp,'outro':{'t0':t0,'sub':'Lien en <span style="color:#ffcf4a">bio</span>'},'bar':True,
        'audio':{'music':None,'voice':vf+'.mp3','voiceAt':at,'sfx':sfx}}
    json.dump(tl,open(OUT+name+'.json','w'),ensure_ascii=False,indent=1)
    print(name,round(sum(s['dur'] for s in segs),2),'s',len(segs),'plans')
