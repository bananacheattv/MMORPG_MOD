// 20 PNJ de quete (un par voix, voir tools/voix) : modeles Blockbench articules (python3 tools/gen_quest_npc_atlas.py d'abord).
const fs=require('node:fs'),path=require('node:path');const{Rig,ROOT}=require('./yggdrasil/rig.cjs');
const ART=path.join(ROOT,'art/quest-npcs');const NAMES=JSON.parse(fs.readFileSync(path.join(ART,'materials.json')));
const m=n=>{const i=NAMES.indexOf(n);if(i<0)throw Error('Matiere inconnue '+n);return i;};
const TEXTURE='mmorpg:textures/entity/quest_npcs/atlas.png';
class NpcRig extends Rig{tile(i){return[(i%8)*128+2,Math.floor(i/8)*128+2,124];}}

/* skin, hair, style, beard, hat, top, legs, outfit ; h = taille, w = carrure */
function make(id,o){
 const r=new NpcRig(id,0,{kind:'guides',art:'art/quest-npcs/models',texture:TEXTURE});
 r.groups.get('body').origin=[0,16,0];
 const B=(n,c,s,mat,p='body',g=false)=>{let k=n,i=0;while(r.elements.some(e=>e.name===k))k=n+'_'+(++i);return r.box(k,c,...s,m(mat),p,g);};
 const S=[-1,1],skin=o.skin,hair=o.hair,top=o.top,trim=o.trim||'leather',w=o.w||1,hy=29,ty=18;
 r.group('head',[0,25,0],'body');
 // Tete et visage
 B('face',[0,hy,0],[8,7.4,7.4],skin,'head');B('neck',[0,25,0],[3,2,3],skin);
 for(const s of S){
  B('ear',[s*4.3,hy-.2,.2],[.9,2,1.4],skin,'head');
  B('eye_white',[s*1.9,hy+.3,-3.78],[1.9,1,.2],'white','head');B('iris',[s*1.7,hy+.3,-3.92],[.95,1,.15],o.eyes||'iris_brown','head');
  B('pupil',[s*1.7,hy+.25,-4.01],[.4,.55,.1],'black','head');B('glint',[s*1.7-.22,hy+.55,-4.07],[.25,.25,.08],'white','head');
  B('brow',[s*2,hy+1.45,-3.85],[2.4,.55,.4],o.brow||hair,'head');
  if(o.blush)B('blush',[s*2.8,hy-1.2,-3.72],[1.3,.8,.2],'rose','head');
 }
 B('nose',[0,hy-.65,-4.1],[1.2,1.7,1],skin,'head');B('mouth',[0,hy-2.25,-3.75],[2.2,.45,.2],'lip','head');
 // Coiffure
 const st=o.style;
 if(st!=='bald'){
  B('hair_top',[0,hy+3.9,.2],[8.8,1.4,8.2],hair,'head');B('hair_back',[0,hy+1,3.95],[8.8,5.4,1],hair,'head');
  for(const s of S){B('hair_side',[s*4.3,hy+1.7,1.6],[.9,4,5],hair,'head');B('fringe',[s*2.3,hy+3.2,-3.8],[4,1.1,1],hair,'head');}
  B('fringe_lock',[-1.2,hy+2.5,-3.95],[2.4,.9,.7],hair,'head');
 }else{for(const s of S)B('hair_ring',[s*4.3,hy-.2,2],[.9,2.4,4],hair,'head');B('hair_ring_back',[0,hy-.4,3.9],[8.4,2.6,.8],hair,'head');}
 if(st==='long'){B('mane',[0,hy-4,4.2],[8.4,7,1.6],hair,'head');B('mane_tip',[0,hy-8.4,4.4],[6.4,2.4,1.3],hair,'head');for(const s of S)B('mane_front',[s*3.9,hy-3.6,-2.6],[1.3,6,1.6],hair,'head');}
 if(st==='bun'){B('bun',[0,hy+3.2,5],[4,4,3],hair,'head');B('bun_pin',[0,hy+3.2,5],[6,.45,.45],'gold','head');}
 if(st==='pony'){B('tie',[0,hy+2.2,5],[2.4,2,1.4],o.ribbon||'red','head');for(let q=0;q<5;q++)B('pony',[0,hy+1-q*1.7,5.6+Math.sin(q*.7)*.7],[2.8-q*.3,2,2-q*.2],hair,'head');}
 if(st==='braid'){for(let q=0;q<7;q++)B('braid',[3.6+(q%2)*.35,hy-1.6-q*1.6,q<3?.8:-2.9],[1.7,1.8,1.7],hair,'head');B('braid_tie',[3.8,hy-12.6,-2.9],[1.9,.8,1.9],o.ribbon||'red','head');}
 if(st==='crop')for(let q=0;q<5;q++)B('spike',[(q-2)*1.6,hy+4.7+(q%2)*.5,-.5],[1.4,1.2,5],hair,'head');
 // Barbe
 const bd=o.beard;
 if(bd){for(const s of S)B('moustache',[s*1.45,hy-1.7,-4.15],[2.6,.85,.9],hair,'head');
  B('chin',[0,hy-3.4,-3.3],[6.4,1.6,1.6],hair,'head');for(const s of S)B('jaw',[s*3.7,hy-2,-1.8],[.9,3.4,3.4],hair,'head');
  if(bd==='long'||bd==='braided'){B('beard',[0,hy-5,-3.7],[5.4,2.6,1.5],hair,'head');B('beard_mid',[0,hy-7,-3.7],[3.8,2,1.3],hair,'head');B('beard_tip',[0,hy-8.6,-3.7],[2,1.6,1.1],hair,'head');}
  if(bd==='braided')for(const s of S){B('beard_braid',[s*2.3,hy-7,-4.4],[1.4,5,1.3],hair,'head');B('beard_ring',[s*2.3,hy-8.4,-4.4],[1.7,.7,1.6],'gold','head');}
 }
 // Torse
 B('chest',[0,ty+2,0],[8.6*w,8,5.2*w],top);B('waist',[0,ty-4,0],[8.2*w,4,5*w],top);
 B('belt',[0,ty-5.4,0],[8.9*w,1.5,5.7*w],trim);B('buckle',[0,ty-5.4,-2.95*w],[2,1.9,.7],o.metal||'gold');B('buckle_in',[0,ty-5.4,-3.35*w],[.8,.9,.2],'leather_dark');
 for(const s of S){B('collar',[s*1.6,ty+5.7,-2.55*w],[2.8,1.3,.8],o.collar||'linen');
  B('flank',[s*3.6*w,ty+1,-2.75*w],[1,9,.35],o.trim2||o.collar||'linen');}
 for(let q=0;q<4;q++)B('button',[0,ty+3.6-q*1.9,-2.72*w],[.55,.55,.35],o.metal||'gold');
 // Jambes et bras
 for(const s of S){
  const leg='leg_'+s,arm='arm_'+s,x=s*(4.3*w+1.8),ay=23;
  r.group(leg,[s*2.2*w,12,0],'body');r.group(arm,[x,ay,0],'body');
  B('thigh',[s*2.2*w,8.4,0],[3.9*w,7.4,4.1],o.legs||'brown',leg);B('boot',[s*2.2*w,3,-.3],[4.4*w,3.8,4.8],o.boots||'leather_dark',leg);
  B('boot_toe',[s*2.2*w,1.6,-3],[4.2*w,2,1.4],o.boots||'leather_dark',leg);B('sole',[s*2.2*w,.4,-.8],[4.7*w,.9,6.2],'black',leg);B('boot_cuff',[s*2.2*w,5,-.3],[4.8*w,1,5.2],trim,leg);
  B('shoulder',[x,ay-.6,0],[4.1,3,4.6],o.shoulder||top,arm);B('sleeve',[x,ay-3.8,0],[3.5,5,4],o.sleeve||top,arm);
  B('forearm',[x,ay-7.4,0],[3.2,2.6,3.6],o.bare?skin:(o.sleeve||top),arm);B('cuff',[x,ay-8.7,0],[3.8,1.1,4.2],o.bare?trim:(o.collar||'linen'),arm);
  B('hand',[x,ay-10.2,-.1],[3,2.2,3],o.gloves||skin,arm);B('thumb',[x-s*1.7,ay-9.9,-.9],[.9,1.6,1.3],o.gloves||skin,arm);
  r.gait(leg,s);r.gait(arm,-s);
 }
 const armx=4.3*w+1.8,L=-armx,R=armx,hand=12.8;
 // Vetements
 if(o.robe){const c=o.robe;for(let q=0;q<4;q++){const y=12-q*2.9,gw=8.8*w+q*.8,gd=5.6*w+q*.55;B('robe',[0,y,0],[gw,3,gd],c);if(q===3){B('hem',[0,y-1,0],[gw+.3,.9,gd+.3],o.hem||'gold');}}
  B('robe_front',[0,7,-3.9*w],[2.6,11,.5],o.stole||o.collar||'linen');}
 if(o.apron){B('apron_bib',[0,ty+.5,-2.9*w],[5.6*w,6,.5],o.apron);B('apron',[0,9.5,-3.2*w],[7.8*w,8.5,.6],o.apron);B('apron_pocket',[1.6,9.8,-3.65*w],[3,2.4,.4],trim);
  for(const s of S)B('apron_strap',[s*2.4,ty+4.8,-2.95*w],[.8,3,.5],trim);}
 if(o.coat)for(const s of S){B('coat_tail',[s*3.1*w,9,0],[2.6,8,6*w],o.coat);B('coat_back',[s*1.6,9,2.9*w],[3,8,.6],o.coat);B('coat_edge',[s*1.75*w,9,-3.05*w],[.6,8,.5],'gold');B('lapel',[s*2.6*w,ty+3,-2.9*w],[2,5,.5],o.coat);}
 if(o.cape){for(let q=0;q<7;q++)B('cape',[(q-3)*1.45*w,13.5-(q%2)*.6,3.5*w+Math.abs(q-3)*.14],[1.55*w,19+(q%2),.7],o.cape);B('cape_top',[0,23.6,2.6*w],[10*w,1.8,2.6],o.cape);for(const s of S)B('cape_clasp',[s*3.2,23.6,-2.8*w],[1.4,1.4,.6],'gold');}
 if(o.shawl){B('shawl',[0,23.2,0],[11*w,2.4,6.4*w],o.shawl);B('shawl_v',[0,20.8,-3.2*w],[5,2.6,.6],o.shawl);B('shawl_tip',[0,18.8,-3.3*w],[2.4,1.6,.5],o.shawl);B('brooch',[0,22.4,-3.7*w],[1.4,1.4,.5],'gem_amber','body',true);}
 if(o.scarf){B('scarf',[0,24.6,-.2],[7,2,6],o.scarf);B('scarf_tail',[2.4,21,-3.2*w],[1.8,5,.7],o.scarf);}
 if(o.armor){B('breastplate',[0,ty+1.8,-3*w],[8*w,7.6,1],o.armor);B('ridge',[0,ty+1.8,-3.65*w],[1,7.6,.5],'gold');B('gorget',[0,23.7,-2*w],[6,1.4,3],o.armor);
  for(const s of S){const a='arm_'+s,x=s*armx;for(let q=0;q<3;q++)B('pauldron',[x+s*q*.45,23.8-q*1.1,0],[5.2-q*.5,1.2,5.8-q*.35],q===1?'gold':o.armor,a);
   B('vambrace',[x,15.2,0],[4.2,3,4.6],o.armor,a);B('knee',[s*2.2*w,8,-2.4],[3.2,2.6,.9],o.armor,'leg_'+s);B('tasset',[s*2.8*w,10.4,-2.9*w],[3,3.6,.8],o.armor);}}
 // Couvre-chefs
 const H=(n,c,s,mat,g)=>B(n,c,s,mat,'head',g),hm=o.hatMat;
 switch(o.hat){
  case'circlet':H('circlet',[0,hy+2.4,0],[9.3,.8,8.6],'gold');H('circlet_gem',[0,hy+2.9,-4.45],[1.3,1.7,.5],o.gem||'gem_cyan',true);break;
  case'hood':H('hood_top',[0,hy+4.5,.4],[10,1.6,9.6],hm);H('hood_back',[0,hy+.5,4.9],[10,8,1.2],hm);for(const s of S){H('hood_side',[s*4.9,hy+.8,.8],[1.1,7.6,8],hm);H('hood_rim',[s*4.9,hy+1,-3.6],[1.3,7,.8],o.hatTrim||trim);}H('hood_brim',[0,hy+4.4,-4.4],[10.2,1.4,.9],o.hatTrim||trim);H('hood_point',[0,hy+3,6],[4,3,1.6],hm);break;
  case'straw':H('brim',[0,hy+3.7,0],[14,.8,14],'straw');H('crown',[0,hy+5.4,0],[8.6,2.8,8.6],'straw');H('band',[0,hy+4.5,0],[8.9,.9,8.9],hm||'red');break;
  case'wide':H('brim',[0,hy+3.8,0],[13,.7,12],hm);H('crown',[0,hy+5.6,.3],[8.4,3.2,8],hm);H('band',[0,hy+4.6,.3],[8.7,.9,8.3],'gold');for(let q=0;q<4;q++)H('plume',[4.6+q*.5,hy+5+q*.9,1],[1.3,1.4,.5],o.plume||'red');break;
  case'cap':H('cap',[0,hy+4.7,.2],[9.2,2,8.8],hm);H('cap_band',[0,hy+3.9,0],[9.4,.8,9],trim);H('visor',[0,hy+3.8,-5],[7,.6,2],hm);for(let q=0;q<5;q++)H('feather',[4.7,hy+4.6+q*.8,.4+q*.7],[.5,1.4,1.4],o.plume||'white');break;
  case'beret':H('beret',[.7,hy+4.8,.3],[10,1.8,9.4],hm);H('beret_band',[0,hy+3.9,0],[9.2,.8,8.8],trim);H('beret_stem',[1,hy+6,.3],[.8,.8,.8],trim);break;
  case'toque':H('toque_band',[0,hy+4.3,0],[9.2,1.8,8.8],'white');H('toque',[0,hy+6.6,0],[8.4,3,8],'white');H('toque_puff',[0,hy+8.6,0],[10,2,9.4],'white');break;
  case'bandana':H('bandana',[0,hy+3.6,0],[9.3,1.8,8.8],hm);H('knot',[3,hy+3,5],[1.8,1.8,1.4],hm);H('knot_tail',[3.4,hy+1.2,5.1],[1,2.6,.7],hm);break;
  case'veil':H('veil_top',[0,hy+4.4,.6],[10,1,9],hm);H('veil_back',[0,hy-2,4.9],[10,12,.8],hm);for(const s of S)H('veil_side',[s*4.9,hy,1.6],[.7,9,6.4],hm);H('veil_band',[0,hy+3.6,-4.1],[9.6,.9,.7],'gold');for(let q=-2;q<=2;q++)H('veil_coin',[q*1.7,hy+2.8,-4.35],[.8,.9,.35],'gold');break;
  case'helm':H('helm',[0,hy+4,0],[9.6,2.4,9],o.armor);H('helm_back',[0,hy+.6,4.4],[9.4,4.6,1],o.armor);for(const s of S)H('helm_cheek',[s*4.6,hy,0],[.9,6,6],o.armor);H('helm_brow',[0,hy+2.9,-4.6],[9.8,1,.8],'gold');H('helm_nasal',[0,hy+1.3,-4.5],[.9,2.6,.6],o.armor);for(let q=0;q<6;q++)H('crest',[0,hy+6+Math.sin(q/5*Math.PI)*1.2,-3+q*1.4],[1.4,2.4,1.5],o.plume||'red');break;
  case'miner':H('helm',[0,hy+4.3,0],[9.6,2.6,9],'bronze');H('helm_rim',[0,hy+3.2,0],[10.6,.8,10],'iron');H('lamp',[0,hy+4.6,-4.9],[2.6,2.4,1.2],'iron');H('lamp_light',[0,hy+4.6,-5.6],[1.6,1.5,.4],'gem_amber',true);break;
  case'leaves':for(let q=0;q<12;q++){const a=q*Math.PI/6;H('wreath',[Math.cos(a)*4.7,hy+3.2+(q%2)*.4,Math.sin(a)*4.4],[2,1.2,2],'leaf');if(q%3===0)H('flower',[Math.cos(a)*5.3,hy+3.7,Math.sin(a)*5],[1,1,1],'rose');}break;
  case'goggles':H('strap',[0,hy+2.8,0],[9.3,.9,8.6],'leather_dark');for(const s of S){H('rim',[s*2.1,hy+2.9,-4.45],[2.8,2.3,.8],'bronze');H('lens',[s*2.1,hy+2.9,-4.95],[1.8,1.4,.3],'gem_green',true);}break;
 }
 if(o.glasses){for(const s of S){H('glass_top',[s*1.9,hy+1,-4.3],[2.6,.3,.25],'gold');H('glass_low',[s*1.9,hy-.55,-4.3],[2.6,.3,.25],'gold');for(const t of S)H('glass_side',[s*1.9+t*1.2,hy+.22,-4.3],[.3,1.7,.25],'gold');}H('glass_bridge',[0,hy+.7,-4.3],[1.4,.3,.25],'gold');}
 // Objets (mains et dos)
 const I={
  staff(){const a='arm_1';B('staff',[R,15,-2],[1,30,1],'wood_dark',a);B('staff_foot',[R,.6,-2],[1.5,1.2,1.5],'gold',a);for(const s of S){B('staff_claw',[R+s*1.6,31,-2],[.8,4,.9],'gold',a);B('staff_base',[R+s*.9,29.4,-2],[1.4,.8,.9],'gold',a);}B('staff_gem',[R,31.6,-2],[2.2,3.2,2.2],o.gem||'gem_cyan',a,true);},
  cane(){const a='arm_1';B('cane',[R,6.6,-2.2],[1,13,1],'wood',a);B('cane_grip',[R,13.4,-3],[1.3,1.1,3],'wood_dark',a);B('cane_tip',[R,.4,-2.2],[1.3,.8,1.3],'iron',a);},
  walking(){const a='arm_1';B('pole',[R,13,-2],[1,26,1],'wood_light',a);B('pole_wrap',[R,hand,-2],[1.4,2.6,1.4],'leather',a);B('pole_charm',[R+1.2,23,-2],[.6,2.4,.6],'red',a);B('pole_knot',[R,26.4,-2],[1.8,1.6,1.8],'wood_dark',a);},
  basket(){const a='arm_-1';B('basket',[L,9,-2.6],[5.4,3.4,4],'straw',a);B('basket_rim',[L,11,-2.6],[5.8,.8,4.4],'wood',a);for(const s of S)B('handle_side',[L+s*2.4,12.6,-2.6],[.6,2.6,.8],'wood',a);B('handle',[L,14,-2.6],[5.4,.6,.8],'wood',a);
   for(let q=0;q<3;q++)B('goods',[L+(q-1)*1.6,11.9,-2.6+(q%2)],[1.5,1.6,2.8],o.goods||'bread',a);},
  book(){const a='arm_-1';B('book',[L,13,-2.8],[4.8,6,1.4],o.bookMat||'red',a);B('pages',[L,13,-3.6],[4.1,5.2,.4],'parchment',a);B('spine',[L-2.5,13,-2.8],[.5,6,1.7],'gold',a);B('latch',[L+2.1,13,-3.9],[1,1,.4],'gold',a);},
  scroll(){const a='arm_-1';B('scroll',[L,hand,-2.4],[6,2,2],'parchment',a);for(const s of S)B('scroll_end',[L+s*3.4,hand,-2.4],[.9,2.6,2.6],'wood',a);B('seal',[L,hand,-3.6],[1.3,1.3,.5],'gem_red',a);},
  map(){const a='arm_-1';B('map',[L+1.5,14,-3],[7,5.4,.4],'parchment',a);B('map_river',[L+.6,14.4,-3.3],[3.6,.5,.2],'sky',a);B('map_path',[L+2.8,13,-3.3],[2.8,.4,.2],'brown',a);B('map_cross',[L+3.4,15.2,-3.3],[.9,.9,.2],'gem_red',a);},
  hammer(){const a='arm_1';B('shaft',[R,12,-4],[1.3,1.3,11],'wood',a);B('head',[R,13,-10],[4.4,7,4.4],'iron',a);for(const s of S)B('band',[R,13+s*3.6,-10],[4.8,1,4.8],'steel',a);B('rune',[R+2.35,13,-10],[.3,2.4,1.6],'gem_amber',a,true);},
  saw(){const a='arm_1';B('saw_grip',[R,hand,-2],[1.4,3,2.4],'wood',a);B('saw_blade',[R,9,-6],[.4,3.6,8],'steel',a);for(let q=0;q<6;q++)B('tooth',[R,7,-9.2+q*1.3],[.35,.8,.6],'iron',a);},
  bow(){const a='arm_-1';for(let k=0;k<11;k++)B('limb',[L-.2,hand+(k-5)*2,-2.4+Math.pow(k-5,2)*.14],[1,2.2,1],'wood_dark',a);B('string',[L-.2,hand,1.2],[.2,20,.2],'white',a);B('grip',[L-.2,hand,-2.4],[1.4,2.6,1.4],'leather_tan',a);},
  quiver(){B('quiver',[2.4,19,4.4],[3.2,10,2.6],'leather_tan');B('quiver_rim',[2.4,24.2,4.4],[3.6,.9,3],'gold');for(let k=0;k<4;k++){B('arrow',[1.3+k*.75,26,4.4],[.3,4,.3],'wood_light');B('fletch',[1.3+k*.75,28,4.4],[.6,1.8,.9],k%2?'white':'red');}},
  halberd(){const a='arm_1';B('pole',[R,18,-2],[1,36,1],'wood_dark',a);B('spike',[R,38,-2],[.8,5,.8],'steel',a);B('blade',[R,33,-4.2],[.5,5.4,3.4],'steel',a);B('blade_edge',[R,33,-6.2],[.4,3.6,.8],'white',a);B('hook',[R,33,-.3],[.5,1.4,2.4],'steel',a);B('ferrule',[R,30,-2],[1.6,1.2,1.6],'gold',a);B('pennant',[R,28,-.2],[.3,3,2.6],o.plume||'red',a);},
  letter(){const a='arm_-1';B('letter',[L,hand,-2.6],[4.6,3,.5],'parchment',a);B('wax',[L,hand,-3],[1.1,1.1,.3],'gem_red',a);},
  satchel(){B('satchel',[-5.2*w,11,-.4],[2.4,4.6,4.8],'leather_tan');B('satchel_flap',[-6.5*w,12.2,-.4],[.6,2.4,5],'leather');for(let q=0;q<7;q++)B('strap',[-3.9*w+q*1.35*w,13+q*1.7,-3.05*w],[1.3,1.9,.45],'leather');},
  rod(){const a='arm_1';for(let k=0;k<9;k++)B('rod',[R,hand+k*2.6,-2-k*1.2],[.8,3,.8],'wood_light',a);B('line',[R,21,-12],[.15,25,.15],'white',a);B('float',[R,9,-12],[1.2,1.6,1.2],'red',a);B('reel',[R+1,hand+1,-2],[1,1.8,1.8],'bronze',a);},
  fish(){const a='arm_-1';B('string',[L,11.5,-2],[.2,2.6,.2],'linen',a);B('fish',[L,7.8,-2],[1.6,5,2.6],'fish',a);B('tail',[L,4.6,-2],[.6,1.6,3.6],'fish',a);B('fish_eye',[L-.9,9,-2.6],[.3,.7,.7],'black',a);},
  tankard(){const a='arm_1';B('tankard',[R,13.6,-2.8],[3.4,4.4,3.4],'wood',a);for(const y of[12,15])B('hoop',[R,y,-2.8],[3.7,.6,3.7],'iron',a);B('foam',[R,16.3,-2.8],[3.6,1.3,3.6],'white',a);B('handle',[R+2.3,13.6,-2.8],[.7,2.8,.9],'iron',a);},
  pack(){B('pack',[0,19,6],[10,11,5],'leather_tan');B('pack_flap',[0,24,6.6],[10.6,3,5.4],'leather');B('roll',[0,27,5.8],[13,3.4,3.4],o.roll||'green');for(const s of S){B('pack_strap',[s*3.4,19,8.7],[.9,11,.5],'leather_dark');B('pocket',[s*5.9,17,6],[2,5,3.6],'leather');B('front_strap',[s*3.2,20.5,-2.95*w],[.9,7,.45],'leather_dark');}B('pan',[6.8,21,8],[1,4,4],'copper');B('lantern',[-6.8,19,7],[2,3,2],'gem_amber','body',true);B('lantern_top',[-6.8,21,7],[2.4,.8,2.4],'iron');},
  purse(){B('purse',[4.2*w,10,-3*w],[2.6,3,2],'leather');B('purse_tie',[4.2*w,11.8,-3*w],[1.8,.8,1.4],'gold');B('coin',[4.2*w,10,-4.2*w],[1.3,1.3,.3],'gold');},
  keys(){B('ring',[-3.4,11.6,-3.3*w],[2,.5,.4],'gold');for(let q=0;q<3;q++){B('key',[-4+q*.7,9.8,-3.3*w],[.35,3,.35],'gold');B('key_bit',[-3.75+q*.7,8.6,-3.3*w],[.7,.5,.35],'gold');}},
  potions(){for(let q=0;q<4;q++){const g=['gem_violet','gem_green','gem_red','gem_cyan'][q],x=-3.3+q*2.2;B('flask',[x,10.6,-3.4*w],[1.3,2,1.2],g,'body',true);B('cork',[x,12,-3.4*w],[.7,.8,.7],'wood');}},
  flask(){const a='arm_1';B('bulb',[R,13,-3],[3.4,3.2,3.4],o.gem||'gem_violet',a,true);B('neck',[R,15.4,-3],[1.2,2,1.2],'white',a);B('cork',[R,16.8,-3],[1.5,1,1.5],'wood',a);},
  orb(){const a='arm_-1';B('orb_base',[L,13,-3],[3,1,3],'gold',a);B('orb',[L,15.6,-3],[4,4,4],o.gem||'gem_violet',a,true);B('orb_glint',[L-1,16.8,-5.1],[1,1,.2],'white',a,true);},
  backsword(){for(let q=0;q<9;q++)B('back_blade',[-3.4+q*.85,13+q*1.55,4.6*w],[1.7,1.9,.6],q<7?'leather_dark':'iron');B('guard',[4,27.6,4.6*w],[3.6,.8,1.2],'gold');B('grip',[4.8,29,4.6*w],[1.1,2.6,1.1],'leather');B('pommel',[5.3,30.6,4.6*w],[1.6,1.4,1.6],'gold');},
  bandage(){B('bandage',[0,hy+2.3,0],[8.5,1.3,7.9],'white','head');B('bandage_stain',[2.4,hy+2.3,-4],[1.4,1,.2],'rose','head');B('scar',[-2.6,hy-1,-3.8],[.35,2,.15],'lip','head');},
  pickaxe(){const a='arm_1';B('haft',[R,13,-6],[1.2,1.2,12],'wood',a);B('pick',[R,13,-11.6],[1.6,8,1.6],'iron',a);for(const s of S){B('pick_tip',[R,13+s*4.6,-11],[1.2,1.8,1.2],'steel',a);}},
  crystal(){const a='arm_-1';B('crystal',[L,14,-2.6],[1.8,4,1.8],'gem_cyan',a,true);B('crystal_small',[L-1.2,13,-2.2],[1.2,2.4,1.2],'gem_violet',a,true);},
  ladle(){const a='arm_1';B('ladle',[R,16,-2.4],[.8,10,.8],'wood_light',a);B('bowl',[R,22,-2.6],[3,2,2.4],'wood',a);B('soup',[R,23.1,-2.6],[2.4,.3,1.8],'ochre',a);},
  pot(){const a='arm_-1';B('pot',[L,9.4,-2.6],[5,4,5],'iron',a);B('pot_rim',[L,11.6,-2.6],[5.6,.6,5.6],'steel',a);B('pot_handle',[L,13,-2.6],[5,.5,.6],'iron',a);B('stew',[L,11.9,-2.6],[4,.4,4],'orange',a);},
  pitchfork(){const a='arm_1';B('fork_pole',[R,15,-2],[1,30,1],'wood_light',a);B('fork_bar',[R,30.4,-2],[5,1,1],'iron',a);for(const x of[-2,0,2])B('tine',[R+x,33,-2],[.6,4.6,.6],'steel',a);},
  mortar(){const a='arm_-1';B('herbs',[L,13.6,-2.6],[3.6,3.2,3.2],'leaf',a);B('herb_flower',[L-1,15.6,-2.6],[1,1,1],'gem_violet',a);B('herb_flower2',[L+1.2,15,-3.6],[1,1,1],'white',a);B('herb_tie',[L,11.8,-2.6],[2,1,2],'linen',a);}
 };
 for(const item of o.items||[]){if(!I[item])throw Error(id+' : objet inconnu '+item);I[item]();}
 if(o.patches){B('patch',[2.4,ty-1,-2.75*w],[2.4,2.4,.3],'olive');B('patch',[-2.2*w,7,-2.2],[2.2,2,.3],'tan','leg_-1');}
 if(o.extra)o.extra(B,{L,R,hy,ty,w});

 // Tete un peu plus large, puis taille du personnage
 const h=o.h||1,fat=o.fat||1;
 for(const e of r.groups.get('head').children)if(e.vertices)for(const v of Object.values(e.vertices)){v[0]*=1.12;v[2]*=1.12;v[1]=hy+(v[1]-hy)*1.08;}
 if(o.belly){B('belly',[0,13.6,-2.6*w],[7.6*w,6,2.4],o.apron||top);}
 for(const e of r.elements)for(const v of Object.values(e.vertices)){v[0]*=h*fat;v[1]*=h;v[2]*=h*fat;}
 for(const g of r.groups.values())g.origin=[g.origin[0]*h*fat,g.origin[1]*h,g.origin[2]*h*fat];
 r.anim('idle','head','r',[[0,0,-6,0],[1.5,2,5,0],[3,0,-6,0]]);r.idle('body',.14);
 r.anim('idle','arm_-1','r',[[0,-3,0,2],[1.5,-7,0,3],[3,-3,0,2]]);r.anim('idle','arm_1','r',[[0,0,0,-2],[1.5,-3,0,-4],[3,0,0,-2]]);
 const report=r.finish();
 // La grille de matieres fait 1024 px : corriger la resolution ecrite par Rig.
 for(const [file,bb] of[[path.join(ROOT,'src/main/resources/assets/mmorpg/bbmodels/guides',id+'.json'),false],[path.join(ART,'models',id+'.bbmodel'),true]]){
  const d=JSON.parse(fs.readFileSync(file));d.resolution={width:1024,height:1024};
  if(bb)d.textures=[{path:'../atlas.png',relative_path:'../atlas.png',name:'atlas.png',uuid:d.textures[0].uuid,id:'0',width:1024,height:1024,uv_width:1024,uv_height:1024}];
  fs.writeFileSync(file,JSON.stringify(d));}
 return report;
}

const NPCS={
 selene:{skin:'skin_light',hair:'hair_brown',style:'bun',eyes:'iris_blue',glasses:true,h:.98,top:'navy',robe:'navy',hem:'gold',stole:'cream',collar:'cream',shawl:'sky',items:['book']},
 kael:{skin:'skin_tan',hair:'hair_blond',style:'crop',eyes:'iris_green',h:.98,top:'green',legs:'tan',hat:'bandana',hatMat:'red',scarf:'olive',gloves:'leather',items:['bow','quiver','satchel']},
 borin:{skin:'skin_tan',hair:'hair_red',style:'short',beard:'braided',w:1.3,fat:1.08,h:.78,top:'brown',legs:'charcoal',apron:'leather_dark',hat:'goggles',bare:true,items:['hammer']},
 elyra:{skin:'skin_light',hair:'hair_white',style:'long',eyes:'iris_blue',h:1.04,top:'teal',legs:'navy',armor:'steel',hat:'circlet',cape:'teal',items:['staff','scroll']},
 neria:{skin:'skin_dark',hair:'hair_black',style:'pony',ribbon:'gold',w:1.05,top:'burgundy',legs:'charcoal',armor:'bronze',cape:'red',bare:true,items:['backsword','halberd'],plume:'red'},
 maelys:{skin:'skin_light',hair:'hair_blond',style:'pony',eyes:'iris_blue',blush:true,h:.95,top:'rose',collar:'white',robe:'rose',hem:'white',apron:'cream',items:['basket']},
 orin:{skin:'skin_tan',hair:'hair_grey',style:'short',beard:'short',top:'olive',legs:'brown',apron:'leather_tan',hat:'beret',hatMat:'brown',items:['saw'],bare:true,
  extra:(B)=>{for(let q=0;q<3;q++)B('plank',[-2.6+q*2.6,20+q*.6,4.4],[2.2,18,.9],'wood_light');B('pencil',[4.9,30,-1],[.4,.4,3.4],'ochre','head');}},
 lysandre:{skin:'skin_light',hair:'hair_black',style:'bun',eyes:'iris_green',glasses:true,top:'burgundy',coat:'burgundy',legs:'charcoal',collar:'white',items:['book','keys'],bookMat:'navy'},
 erian:{skin:'skin_tan',hair:'hair_brown',style:'short',eyes:'iris_green',top:'olive',legs:'leather_dark',hat:'hood',hatMat:'green',cape:'green',scarf:'brown',gloves:'leather',items:['bow','quiver']},
 vael:{skin:'skin_tan',hair:'hair_grey',style:'short',beard:'short',h:1.06,w:1.08,top:'blue',legs:'navy',armor:'steel',hat:'helm',plume:'blue',cape:'blue',gloves:'leather_dark',items:['halberd']},
 thorgal:{skin:'skin_dark',hair:'hair_black',style:'bald',beard:'braided',h:1.18,w:1.3,top:'charcoal',legs:'brown',apron:'leather_dark',bare:true,gloves:'leather',items:['hammer']},
 brenn:{skin:'skin_tan',hair:'hair_brown',style:'short',beard:'long',w:1.12,top:'leather_tan',legs:'olive',hat:'cap',hatMat:'olive',plume:'orange',cape:'fur_brown',gloves:'leather_dark',items:['walking','satchel'],
  extra:(B,{w})=>{B('fur_collar',[0,23.4,0],[11.4*w,2.6,7*w],'fur_brown');for(let q=0;q<3;q++)B('pelt',[-3+q*3,10,-3.3*w],[1.8,3.4,1.2],q%2?'fur_grey':'fur_brown');}},
 orion:{skin:'skin_old',hair:'hair_black',style:'long',eyes:'iris_blue',h:1.05,top:'black',robe:'navy',hem:'gem_violet',stole:'purple',hat:'hood',hatMat:'black',hatTrim:'purple',cape:'black',shoulder:'purple',gem:'gem_violet',items:['staff','orb']},
 sora:{skin:'skin_light',hair:'hair_black',style:'braid',eyes:'iris_brown',h:.95,top:'parchment',robe:'parchment',hem:'ochre',stole:'teal',shawl:'ochre',hat:'veil',hatMat:'teal',gem:'gem_amber',items:['cane','flask']},
 ashe:{skin:'skin_dark',hair:'hair_red',style:'crop',beard:'short',eyes:'iris_brown',top:'charcoal',coat:'red',legs:'leather_dark',scarf:'orange',gloves:'leather_dark',items:['bow','quiver','purse'],
  extra:(B,{w})=>{for(let q=0;q<4;q++)B('ember',[-3+q*2,13.4+(q%2),-3.5*w],[.9,.9,.6],'gem_amber','body',true);B('ash_mark',[-2.6,28,-3.85],[1.6,.5,.15],'charcoal','head');}},
 maitre_classes:{skin:'skin_old',hair:'hair_white',style:'long',beard:'long',eyes:'iris_blue',h:1.04,top:'cream',robe:'cream',hem:'gold',stole:'burgundy',cape:'burgundy',hat:'circlet',gem:'gem_amber',items:['staff','book'],bookMat:'blue'},
 master_guerrier:{skin:'skin_tan',hair:'hair_black',style:'crop',beard:'short',h:1.1,w:1.22,top:'red',legs:'charcoal',armor:'iron',cape:'red',bare:true,items:['backsword','hammer']},
 master_mage:{skin:'skin_light',hair:'hair_grey',style:'long',eyes:'iris_green',top:'purple',robe:'purple',hem:'gold',stole:'navy',hat:'wide',hatMat:'navy',plume:'gem_violet',cape:'navy',gem:'gem_violet',items:['staff','orb'],
  extra:(B,{hy})=>{for(let q=0;q<4;q++)B('hat_cone',[q*.35,hy+8+q*1.5,.4],[6-q*1.4,1.6,5.6-q*1.3],'navy','head');B('hat_star',[0,hy+7,-3],[1,1,.4],'gem_amber','head',true);}},
 master_archer:{skin:'skin_light',hair:'hair_blond',style:'braid',eyes:'iris_green',ribbon:'leaf',h:1.02,top:'sage',legs:'green',coat:'green',hat:'circlet',gem:'gem_green',gloves:'leather_tan',items:['bow','quiver'],
  extra:(B,{hy})=>{for(const s of[-1,1])for(let q=0;q<3;q++)B('elf_ear',[s*(4.7+q*.5),hy+.6+q*.9,.3],[.7,1.2,1],'skin_light','head');}},
 master_paladin:{skin:'skin_dark',hair:'hair_brown',style:'short',beard:'short',h:1.1,w:1.15,top:'cream',legs:'grey',armor:'steel',cape:'blue',hat:'helm',plume:'gold',gloves:'iron',items:['halberd'],
  extra:(B,{L})=>{B('shield',[L-1.8,14,-3],[7,10,1],'steel','arm_-1');B('shield_rim',[L-1.8,19.2,-3],[7.4,.8,1.3],'gold','arm_-1');B('shield_low',[L-1.8,8.4,-3],[4,1.6,1],'steel','arm_-1');B('shield_cross_v',[L-1.8,14,-3.7],[1.2,8,.4],'gold','arm_-1');B('shield_cross_h',[L-1.8,15.5,-3.7],[5,1.2,.4],'gold','arm_-1');}},
};
// Les personnages refaits en « héros » (tools/hero_npc/<id>.py) ne sont plus écrasés ici.
const reports=Object.entries(NPCS).filter(([id])=>!fs.existsSync(path.join(__dirname,'hero_npc',id+'.py'))).map(([id,o])=>make(id,o));
console.log(reports.map(r=>r.id+': '+r.meshes+' cubes').join('\n'));
