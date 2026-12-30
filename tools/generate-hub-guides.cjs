// Ten authored cubic characters; original geometry and generated albedo atlas, no raster processing.
const fs=require('node:fs'),path=require('node:path');const{Rig,ROOT}=require('./yggdrasil/rig.cjs');
const art=path.join(ROOT,'art/hub-guides');fs.mkdirSync(art,{recursive:true});const target=path.join(ROOT,'src/main/resources/assets/mmorpg/textures/entity/hub_guides/material_atlas.png');fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(path.join(art,'material_atlas.png'),target);
const reports=[];const ids=['selene','kael','borin','elyra','neria','master_guerrier','master_mage','master_archer','master_paladin','master_epreuve'];
function make(id,index){const r=new Rig(id,0,{kind:'guides',art:'art/hub-guides/models',texture:'mmorpg:textures/entity/hub_guides/material_atlas.png'});r.groups.get('body').origin=[0,16,0];const dwarf=index===2,skin=index===4?1:index===2?2:0,cloth=[5,6,8,4,5,7,5,6,4,5][index],hair=index===2||index===8?13:index===3?13:14,metal=index===8||index===3?10:9;
const B=(n,c,s,m=cloth,p='body',g=false)=>r.box(n,c,...s,m,p,g), height=dwarf?27:34,headY=dwarf?24:29;
r.group('head',[0,headY-4,0],'body');B('Face',[0,headY,0],[8,7,7],skin,'head');B('Neck',[0,headY-4.1,0],[3,2,3],skin);
B('Hair_cap',[0,headY+3.7,.5],[8.6,1.6,7.8],hair,'head');for(const s of[-1,1]){
 B('Temple_'+s,[s*4.1,headY+1.6,1],[.8,4,5.7],hair,'head');B('Ear_'+s,[s*4.3,headY-.3,0],[.9,2,1.3],skin,'head');
 B('Eye_white_'+s,[s*2,headY+.4,-3.57],[1.8,.9,.15],4,'head');B('Iris_'+s,[s*1.85,headY+.4,-3.68],[.65,.85,.16],index===3?6:9,'head');B('Pupil_'+s,[s*1.85,headY+.4,-3.79],[.3,.65,.1],14,'head');
 B('Upper_lid_'+s,[s*2,headY+1,-3.7],[2.2,.35,.35],hair,'head');B('Brow_'+s,[s*2,headY+1.7,-3.6],[2.1,.45,.5],hair,'head');B('Cheek_'+s,[s*2.7,headY-1.25,-3.5],[1.4,1,.4],skin,'head');
}
B('Nose_bridge',[0,headY-.2,-3.8],[.9,1.8,.8],skin,'head');B('Nose_tip',[0,headY-1,-4],[1.3,.65,.8],skin,'head');B('Mouth',[0,headY-2.2,-3.56],[2,.35,.2],8,'head');B('Lower_lip',[0,headY-2.6,-3.6],[1.7,.3,.25],skin,'head');
const torsoY=dwarf?14:18, torsoH=dwarf?10:12;B('Tunic',[0,torsoY,0],[dwarf?11:8.5,torsoH,5.4]);B('Collar_left',[-1.3,torsoY+torsoH/2,-2.8],[2.5,1.7,1],4);B('Collar_right',[1.3,torsoY+torsoH/2,-2.8],[2.5,1.7,1],4);B('Belt',[0,torsoY-torsoH/2+.8,0],[dwarf?11.5:9,1.6,5.9],8);B('Buckle',[0,torsoY-torsoH/2+.8,-3.2],[2,1.8,.8],10);B('Buckle_hole',[0,torsoY-torsoH/2+.8,-3.7],[.8,.8,.2],9);
for(const s of[-1,1]){const leg='leg_'+s,arm='arm_'+s,ly=dwarf?5:6,ay=torsoY+torsoH/2-1,x=dwarf?7:6;r.group(leg,[s*2.4,ly*2,0],'body');B('Trousers_'+s,[s*2.4,ly,0],[dwarf?4.6:3.8,ly*2,4.1],index===4?4:8,leg);B('Boot_'+s,[s*2.4,1.6,-.6],[4.4,3.2,5.2],8,leg);B('Sole_'+s,[s*2.4,.4,-.6],[4.6,.8,5.4],9,leg);B('Boot_buckle_'+s,[s*2.4,2.3,-3.3],[1.6,1,.35],10,leg);
 r.group(arm,[s*x,ay,0],'body');B('Sleeve_'+s,[s*x,ay-3.5,0],[3.5,8,4],cloth,arm);B('Cuff_'+s,[s*x,ay-6.6,0],[3.9,1.2,4.4],metal,arm);B('Hand_'+s,[s*x,ay-8,0],[3.2,2.4,3],skin,arm);B('Thumb_'+s,[s*(x-1.6),ay-8,-.6],[.7,1.5,1.5],skin,arm);
 for(let f=0;f<3;f++)B('Finger_'+s+f,[s*x+(f-1)*.8,ay-9,-.8],[.65,1,1.8],skin,arm);
 for(let y=0;y<4;y++)B('Seam_'+s+y,[s*3.7,torsoY-3+y*2,-2.85],[.35,.7,.2],10);
 r.gait(leg,s);r.gait(arm,-s);
}
for(let y=0;y<4;y++)B('Tunic_button_'+y,[0,torsoY+3-y*1.6,-2.9],[.45,.45,.35],10);
function cape(mat,length=15){for(let n=0;n<7;n++)B('Cloak_fold_'+n,[(n-3)*1.3,torsoY-1,3.4+Math.abs(n-3)*.12],[1.4,length+(n%2),.8],mat);B('Cape_clasp',[0,torsoY+4,-3.3],[1.5,1.2,.5],10);}
function book(x,y,z,p='arm_-1'){B('Book_cover',[x,y,z],[4.8,6,1.3],5,p);B('Book_pages',[x,y,z-.75],[4.1,5.2,.4],11,p);for(let q=0;q<4;q++)B('Page_edge_'+q,[x,y-2+q*1.3,z-1],[3.4,.12,.1],8,p);B('Book_spine',[x-2.3,y,z],[.5,6,1.6],10,p);B('Book_latch',[x+2,y,z-1],[1,1,.4],10,p);}
function staff(x,mat=8){B('Staff',[x,15,-1],[1,29,1],mat,'arm_1');B('Staff_foot',[x,1,-1],[1.6,2,1.6],10,'arm_1');for(let a=0;a<4;a++){B('Staff_cage_'+a,[x+(a%2?1:-1)*1.4,29+Math.floor(a/2)*3,-1],[.6,3,.7],10,'arm_1');}B('Staff_gem',[x,30,-1],[2.5,3,2.5],15,'arm_1',true);}
function bow(){for(let k=0;k<9;k++)B('Bow_limb_'+k,[-7-Math.abs(k-4)*.35,15+(k-4)*2,-2],[.9,2.2,1],8,'arm_-1');B('Bowstring',[-7,15,-2],[.15,16,.15],4,'arm_-1');}
function backpack(){B('Backpack',[0,torsoY,4.2],[7,8,3],8);B('Pack_flap',[0,torsoY+3.5,5.2],[7.5,2,2],6);for(const s of[-1,1]){B('Pack_strap_'+s,[s*2.6,torsoY,5.9],[.6,8,.5],10);B('Pack_pocket_'+s,[s*4.3,torsoY-1,4.3],[2,4,2],8);}B('Bedroll',[0,torsoY+5,4.5],[9,2.8,3],4);}
function armor(){for(const s of[-1,1]){for(let k=0;k<3;k++)B('Pauldron_'+s+k,[s*(6+k*.55),torsoY+5-k*.7,0],[4-k*.6,1.2,5-k*.3],metal,'arm_'+s);B('Knee_plate_'+s,[s*2.4,5,-2.5],[3,3,.8],metal,'leg_'+s);for(let k=0;k<4;k++)B('Armor_rivet_'+s+k,[s*3.4,torsoY-3+k*2,-3.7],[.5,.5,.4],10);}
 B('Breastplate',[0,torsoY+1,-3],[8.6,8,1.5],metal);B('Central_ridge',[0,torsoY+1,-4],[1.2,8,.7],12);for(let k=0;k<5;k++)B('Fauld_'+k,[(k-2)*1.7,torsoY-6,-2.7],[1.6,4.5,1],metal);}
if(index===0){cape(5,18);book(-6,15,-2);for(const s of[-1,1]){B('Glasses_lens_'+s,[s*2,headY+.4,-3.9],[2.5,1.8,.2],10,'head');B('Lens_inset_'+s,[s*2,headY+.4,-4.05],[1.8,1,.15],11,'head');}B('Glasses_bridge',[0,headY+.5,-4],[1.5,.25,.3],10,'head');for(let q=0;q<5;q++)B('Braided_hair_'+q,[3.8,headY-2-q*1.5,2.3],[1.5,1.8,1.6],14,'head');B('Hair_ribbon',[3.8,headY-9,2.3],[2,1,2],7,'head');}
if(index===1||index===7){cape(6,13);backpack();bow();for(let k=0;k<5;k++){B('Quiver_arrow_'+k,[2+k*.45,torsoY+7,5.8],[.25,10,.25],8);B('Arrow_feather_'+k,[2+k*.45,torsoY+11,5.8],[.7,2,.3],4);}for(let k=0;k<4;k++)B('Hood_fold_'+k,[0,headY+3.8-k*.5,2+k*.6],[9-k,1.5,4],6,'head');B('Compass_case',[6,14,-1],[2.8,2.8,1.1],10,'arm_1');B('Compass_face',[6,14,-1.7],[2,2,.2],11,'arm_1');B('Compass_needle',[6,14,-1.9],[.25,1.7,.2],7,'arm_1');}
if(index===2){B('Apron',[0,12,-3.2],[9,11,1.2],8);for(let k=0;k<5;k++)B('Beard_braid_'+k,[(k-2)*1.3,headY-4.2-Math.abs(k-2)*.5,-3.8],[1.5,5.5,1.7],13,'head');for(const s of[-1,1])B('Moustache_'+s,[s*1.7,headY-1.6,-4.1],[3,.9,1],13,'head');B('Hammer_grip',[-7,10,-1],[1.1,8,1.1],8,'arm_-1');B('Hammer_head',[-7,14.3,-1],[7,4,4],9,'arm_-1');B('Hammer_cap',[-11,14.3,-1],[1.5,3.5,3.5],12,'arm_-1');for(let k=0;k<3;k++)B('Apron_tool_'+k,[3-k*2,10,-4],[.7,4,.8],12);B('Goggles_band',[0,headY+2.8,-3.7],[8,1.2,.5],8,'head');for(const s of[-1,1]){B('Goggle_rim_'+s,[s*2,headY+2.8,-4.1],[2.5,2.1,.8],10,'head');B('Goggle_lens_'+s,[s*2,headY+2.8,-4.6],[1.7,1.3,.2],15,'head');}}
if(index===3){cape(4,20);staff(6);for(const s of[-1,1])for(let k=0;k<5;k++)B('Antler_'+s+k,[s*(3.2+k*.7),headY+4+k*.65,1],[.7,1.5,.8],10,'head');for(let q=0;q<6;q++){B('Hair_lock_'+q,[(q-2.5)*1.5,headY-3,3],[1.4,10+(q%2),1.5],13,'head');B('Leaf_brooch_'+q,[(q-2.5)*.65,torsoY+3-Math.abs(q-2.5),-3.5],[.6,1.5,.4],6);}book(-6,15,-1);}
if(index===4){cape(5,16);B('Captain_brim',[0,headY+4,0],[12,1,9],5,'head');B('Captain_hat',[0,headY+5.5,.5],[8,3,6],5,'head');B('Hat_trim',[0,headY+4.2,-4.5],[10,.5,.4],10,'head');for(let q=0;q<6;q++)B('Hat_feather_'+q,[4+q*.4,headY+5+q*.6,1],[1.5,1,.4],4,'head');for(let q=0;q<8;q++){const a=q*Math.PI/4;B('Astrolabe_ring_'+q,[-6+Math.cos(a)*2.7,15+Math.sin(a)*2.7,-2],[1.6,1.6,.5],10,'arm_-1');}B('Astrolabe_axis',[-6,15,-2],[.4,5,.8],12,'arm_-1');B('Chart_case',[4,11,2],[3,5,3],8);}
if(index===5){armor();cape(7,16);B('Sword_grip',[-6,12,-1],[1.2,5,1.4],8,'arm_-1');B('Sword_guard',[-6,9.7,-1],[6,.8,2],10,'arm_-1');B('Sword_blade',[-6,5,-1],[2.5,8,.8],12,'arm_-1');B('Sword_point',[-6,.7,-1],[1.2,1.6,.8],12,'arm_-1');B('Scar',[2,headY-.6,-3.75],[.35,2,.15],7,'head');for(let q=0;q<5;q++)B('Hair_crop_'+q,[(q-2)*1.3,headY+4,0],[1.3,1.2+(q%2),6],14,'head');}
if(index===6){cape(5,22);staff(6);book(-6,15,-2);for(let k=0;k<4;k++)B('Wizard_hat_'+k,[k*.6,headY+4+k*1.5,.5],[10-k*2,1.7,8-k*1.5],5,'head');B('Hat_brim',[0,headY+3.8,0],[12,.6,10],5,'head');for(let q=0;q<6;q++)B('Robe_trim_'+q,[(q-2.5)*1.5,8.5,0],[1.6,13,6.3],5);for(let q=0;q<6;q++)B('Rune_bead_'+q,[Math.sin(q)*2,headY+7+q*.8,-1],[.6,.6,.6],15,'head',true);}
if(index===8||index===9){armor();cape(index===8?4:5,20);if(index===8){B('Hammer_shaft',[-6,10,-1],[1.3,14,1.3],8,'arm_-1');B('Hammer_head',[-6,18,-1],[8,5,5],12,'arm_-1');B('Hammer_seal',[-6,18,-3.7],[2,2,.6],10,'arm_-1');B('Shield_plate',[8,17,0],[1.2,13,9],12,'arm_1');B('Shield_cross_v',[8.8,17,0],[.5,9,1.2],10,'arm_1');B('Shield_cross_h',[8.8,18,0],[.5,1.2,6],10,'arm_1');for(let q=0;q<4;q++)B('Beard_lock_'+q,[(q-1.5)*1.4,headY-3.1,-3.8],[1.3,3.4,1],13,'head');}else{staff(6,12);B('Visor',[0,headY+.5,-3.8],[8.4,4,.8],12,'head');B('Visor_slit',[0,headY+.5,-4.3],[5,.5,.2],9,'head');B('Guardian_gem',[0,headY+3.3,-4],[1,1.5,.6],15,'head',true);}}

// Distinct class silhouettes, beyond the civilian guides' clothing.
if(index===5){for(const side of[-1,1]){for(let k=0;k<3;k++)B('Heavy_shoulder_'+side+k,[side*(7+k*.65),24-k*.8,0],[5-k*.5,1.8,6-k*.4],9,'arm_'+side);B('Cuirass_flank_'+side,[side*3.4,19,-3.8],[2.5,7,1.1],9);for(let q=0;q<3;q++)B('Belt_loops_'+side+q,[side*(2+q),12,-3.8],[.5,2,.5],10);}B('Sword_fuller',[-6,5,-1.55],[.5,7,.2],9,'arm_-1');B('Sword_pommel',[-6,15,-1],[2,1.3,2],10,'arm_-1');B('Collar_gorget',[0,24.3,-2.3],[6,1.5,3],12);}
if(index===6){for(let k=0;k<7;k++)B('Tall_wizard_crown_'+k,[k*.3,headY+8+k*1.3,1],[6-k*.7,1.5,5-k*.55],5,'head');for(let q=0;q<5;q++)B('Hat_star_'+q,[(q%2?1:-1)*1.4,headY+9+q,-1.9],[.45,.45,.3],10,'head');B('Robe_shawl',[0,23,2.4],[10,4,3],5);for(const side of[-1,1])B('Stole_'+side,[side*2.8,15,-3.4],[1.4,17,.7],10);}
if(index===7){for(const side of[-1,1]){B('Ranger_hood_side_'+side,[side*4.5,headY+1,1],[1.1,7,7],6,'head');B('Ranger_hood_rim_'+side,[side*4.5,headY+1,-2.6],[1.2,7,.7],8,'head');B('Ranger_mantle_'+side,[side*5.4,23,1],[4.5,3,6],6,'arm_'+side);}B('Ranger_hood_crown',[0,headY+4.4,.9],[10,1.4,8],6,'head');B('Scarf',[0,25,-2.1],[6,2.3,3],4);for(let q=0;q<4;q++)B('Scarf_tail_'+q,[3.5,22-q*2,3.8],[1.6,2.2,.6],4);}
if(index===8){for(const side of[-1,1]){for(let q=0;q<3;q++)B('Shoulder_wing_'+side+q,[side*(7.8+q*.8),24.8+q*.8,.5],[1.2,2.5-q*.3,4],10,'arm_'+side);B('Temple_guard_'+side,[side*4.3,headY-.4,1],[.7,5,5],12,'head');B('Temple_trim_'+side,[side*4.75,headY+.5,0],[.3,4,3],10,'head');}B('Hammer_core',[-6,18,-4.1],[2.5,2.5,.5],15,'arm_-1',true);B('Cuirass_cross_vertical',[0,19,-4.4],[1,6,.5],10);B('Cuirass_cross_horizontal',[0,20,-4.4],[5,1,.5],10);B('Shield_inner',[8.7,17,0],[.3,11,7],5,'arm_1');B('Shield_boss',[9.1,18,0],[.7,2.3,2.3],10,'arm_1');}
if(index===9){B('Helmet_crown',[0,headY+4,0],[9,1.6,8],12,'head');for(const side of[-1,1])B('Helmet_cheek_'+side,[side*4.2,headY-.7,1],[1,6,6],12,'head');for(let q=0;q<5;q++)B('Helmet_crest_'+q,[0,headY+5+q*.4,-1+q],[1,1.8,1.3],5,'head');}
// Layered facial silhouette and costume details for the Aeloria visual refresh.
for(const side of[-1,1]){
 B('Brow_tip_'+side,[side*2.9,headY+1.55,-3.87],[.75,.55,.45],hair,'head');
 B('Eye_glint_'+side,[side*1.85-.16,headY+.62,-3.91],[.23,.25,.12],4,'head');
 B('Hair_swept_'+side,[side*2.6,headY+3.35,-2.5],[2.7,1.3,2.4],hair,'head');
 B('Hair_back_lock_'+side,[side*3.4,headY+.2,3.7],[1.8,5.5,1.3],hair,'head');
 B('Shoulder_piping_'+side,[side*5.5,torsoY+torsoH/2-.7,-2.15],[2.4,.65,.65],metal,'arm_'+side);
 B('Sleeve_fold_'+side,[side*6.1,torsoY+1,-2.15],[3.1,.6,.6],cloth,'arm_'+side);
 B('Satchel_strap_'+side,[side*3.2,torsoY,-2.95],[.7,torsoH-.8,.5],8);
}
B('Waist_pouch',[3.8,torsoY-torsoH/2-.1,-2],[3,3.3,2.4],8);
B('Pouch_clasp',[3.8,torsoY-torsoH/2+.6,-3.3],[.6,.8,.35],10);
if(index===2||index===5||index===8){
 for(let k=0;k<5;k++)B('Sculpted_beard_'+k,[(k-2)*1.2,headY-2.7-Math.abs(k-2)*.15,-3.7],[1.3,3.8-Math.abs(k-2)*.5,1.25],hair,'head');
 for(const side of[-1,1])B('Moustache_'+side,[side*.9,headY-1.65,-4.02],[1.8,.65,.8],hair,'head');
}
r.anim('idle','head','r',[[0,0,-5,0],[1.5,1,4,1],[3,0,-5,0]]);
// Broad heads and shoulders create readable, stylised silhouettes at NPC distance.
for(const mesh of r.groups.get('head').children)if(mesh.vertices)for(const v of Object.values(mesh.vertices)){v[0]*=1.35;v[1]=headY+(v[1]-headY)*1.2;v[2]*=1.25;}
for(const mesh of r.elements)for(const v of Object.values(mesh.vertices)){v[0]*=1.06;v[1]*=.94;}
for(const group of r.groups.values()){group.origin[0]*=1.06;group.origin[1]*=.94;}
r.idle('body',.12);r.anim('idle','arm_-1','r',[[0,-4,0,-3],[1.5,-7,0,-1],[3,-4,0,-3]]);r.anim('idle','arm_1','r',[[0,0,0,2],[1.5,-3,0,4],[3,0,0,2]]);reports.push(r.finish());}
// Les neuf autres personnages sont refaits par tools/generate-quest-npcs.cjs : ne pas les ecraser.
ids.forEach((id,i)=>{if(id==='master_epreuve')make(id,i);});fs.writeFileSync(path.join(art,'quality-report.json'),JSON.stringify(reports,null,2));console.log(reports.map(r=>r.id+': '+r.meshes+' cuboids').join('\n'));
