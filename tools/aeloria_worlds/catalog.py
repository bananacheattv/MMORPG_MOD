"""Catalogue des blocs mmorpg: verifies dans le code : python catalog.py SORTIE.md"""
import json,re,os,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
R=os.path.join(ROOT,'src/main/resources/assets/mmorpg')
lang=json.load(open(R+'/lang/fr_fr.json',encoding='utf-8'))
ids=sorted(f[:-5] for f in os.listdir(R+'/blockstates'))
java=open(ROOT+'/src/main/java/com/mmorpg/registry/DecorCitadelList.java').read()+open(ROOT+'/src/main/java/com/mmorpg/registry/DecorBlockbenchList.java').read()
light={m.group(1):int(m.group(2)) for m in re.finditer(r'Entry\("([a-z_0-9]+)",(?:[^,]+,){6}\s*(\d+)\)',java)}
light.update({'dalle_runique':7,'cristal_azur':13,'cristal_arcane':13,'cristal_ambre':13,'feu_de_camp':13,'potion_etoilee':9})
# usage: what & where
MAT={'marbre':('Pierre de construction blanche','Sanctuary, Aetherfall, temples'),
'marbre_poli':('Pierre polie (sols, façades)','Sanctuary, château'),
'marbre_dore':('Marbre veiné d\'or (accents)','Sanctuary, Void Sanctuary'),
'colonne_marbre':('Colonne (pilier orientable)','Sanctuary, temples, Necropolis'),
'pierre_azur':('Pierre bleutée','Sanctuary (sanctuaire magique), Frostheim'),
'pierre_solaire':('Pierre sable doré','Starting Lands, Acid Haven (vieux quartier)'),
'dalle_runique':('Dalle lumineuse bleue (7)','Portails, sanctuaires, arènes'),
'cristal_azur':('Cristal bleu lumineux (13)','Frostheim, Sanctuary'),
'cristal_arcane':('Cristal violet lumineux (13)','The Void, Cinder Rift, Sanctuary'),
'cristal_ambre':('Cristal orange lumineux (13)','Ignis, Cinder Rift'),
'tuile_azur':('Toiture bleue','Sanctuary, Riverwatch'),
'tuile_pourpre':('Toiture violette','Sanctuary, Void Sanctuary'),
'tuile_ecarlate':('Toiture rouge','Ignis, Goblin Hold (bâtiments humains)'),
'tuile_sylve':('Toiture verte','Greenhaven, Starting Lands'),
'tuile_givre':('Toiture glacée','Frostheim'),
'bois_ancien':('Bois sombre ancien','Villages, Goblin Territory, colombages'),
'or_ouvrage':('Or travaillé (ornements)','Château, statues, Void'),
'roche_celeste':('Roche grise céleste','Crown Pass, forteresses, Void (îles)'),
'fer_noirci':('Métal sombre','Acid Wastes (ruines industrielles), Ignis forges')}
def cat(i):
    b=re.sub(r'_(stairs|slab)$','',i)
    if b in MAT: return 'Matériau'+(' (escalier)' if i.endswith('stairs') else ' (dalle)' if i.endswith('slab') else '')
    if i.startswith('deco_cat_'): return 'Décor cathédrale'
    if i.startswith(('deco_','decob_')): return 'Décor monumental'
    if i.startswith(('classement_','caisse_','lucky','culture_','minerai_')) or i in('veine_epuisee',): return 'Gameplay (ne pas poser au hasard)'
    if i in ('forge_arcanique','presse_compression','banque_aeloria','hdv_aeloria','quetes_hebdo','boite_aux_lettres','teleporteur','autel_invocation','coffre_donjon','panneau_quetes','camp_aeloria'): return 'Service MMO (emplacement PNJ/service)'
    if i in ('bloc_lumiere','relais_lumiere','structure_part','decor_part'): return 'Technique'
    return 'Accessoire'
def where(i):
    b=re.sub(r'_(stairs|slab)$','',i)
    if b in MAT: return MAT[b][1]
    if i.startswith('deco_cat_'): return 'Necropolis, cathédrales sombres (Bone Kingdom), Sanctuary (sanctuaire)'
    k=i
    for keys,w in [(('cristal','arcane','runique','invocation','globe','phare','pylone','totem','sphere','geode','portail'),'Sanctuary, The Void, portails'),
        (('fontaine','bassin','puits','jardin','parterre','haie','buisson','saule','arbre'),'Sanctuary (jardins), villes'),
        (('trone','lit_royal','fauteuil','lustre','dais','armure','statue','escalier_monumental','banquet'),'Château du Sanctuary, Necropolis'),
        (('etal','chariot','comptoir','tonneau','caisses','lanterne','lampadaire','banc','horloge','etendard','drapeau'),'Quartier marchand, villages'),
        (('baliste','canon','creneau','herse','tourelle','tente','ratelier','torche','brasero','enclume'),'Forteresses, Goblin Hold, Ignis'),
        (('gargouille','obelisque','stele','sablier','dragon'),'Ruines, Bone Kingdom, Void')]:
        if any(x in k for x in keys): return w
    return 'Intérieurs, villes'
rows=[]
for i in ids:
    if i in ('structure_part','decor_part'): continue
    rows.append((cat(i),i,lang.get('block.mmorpg.'+i,'—'),light.get(i,''),where(i)))
rows.sort()
out=['# Catalogue des blocs d\'Aeloria (vérifiés dans le code)','',
'Source : `src/main/resources/assets/mmorpg/blockstates` + `lang/fr_fr.json` du mod `mmorpg` . Seul mod installé : **aucun autre mod de blocs n\'est présent**. Identifiant complet = `mmorpg:<id>`.','',
f'Total : {len(rows)} blocs.','','| Catégorie | Identifiant | Nom en jeu | Lumière | Où l\'utiliser |','|---|---|---|---|---|']
for c,i,n,l,w in rows: out.append(f'| {c} | `mmorpg:{i}` | {n} | {l} | {w} |')
out+=['','Vanilla en complément (26.3) : deepslate/blackstone/tuff (forteresses, Ignis), améthyste (Void), packed/blue ice (Frostheim), mud bricks/moss (Acid, marais), copper (Acid), bois sombre/spruce (Goblin).']
open(sys.argv[1],'w',encoding='utf-8').write('\n'.join(out)+'\n')
from collections import Counter;print(Counter(r[0] for r in rows))
