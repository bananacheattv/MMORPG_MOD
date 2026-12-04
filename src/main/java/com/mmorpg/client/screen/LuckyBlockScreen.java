package com.mmorpg.client.screen;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.*;
import com.mmorpg.block.LuckyTier;
import com.mmorpg.crafting.ForgeRecipes;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** Tier-coloured relic chamber, staggered slot reels (the slots scroll, items stay upright) and a pageable, server-authored probability catalogue. */
public class LuckyBlockScreen extends MmoScreen {
 private final BlockPos pos;private final ListTag table;private final LuckyTier tier;private CompoundTag loot;private boolean requested;private int elapsed,page,idle;private String error="";private final ReelBoard board;
 /** Rouleaux : position (en cases) au moment du resultat et case d'arret de chaque colonne. */
 private final float[] from=new float[3];private final int[] target=new int[3];private int reqAt,errAt=-1;private final java.util.List<ItemStack> strip=new java.util.ArrayList<>();
 public LuckyBlockScreen(CompoundTag data){super("Reliquaire de fortune");pos=BlockPos.of(data.getLongOr("pos",0));table=data.getListOrEmpty("table");tier=LuckyTier.of(data.getIntOr("tier",0));board=new ReelBoard(table);for(int i=0;i<table.size();i++)strip.add(icon(table.getCompoundOrEmpty(i).getStringOr("item","mmorpg:piece_or")));if(strip.isEmpty())strip.add(icon("mmorpg:piece_or"));}
 @Override protected int designHeight(){return 400;}
 @Override public void tick(){idle++;if(loot!=null)elapsed++;}
 public void result(CompoundTag data){if(data.getLongOr("pos",Long.MIN_VALUE)!=pos.asLong()||!requested||loot!=null)return;error=data.getStringOr("error","");if(error.isEmpty())land(data.getCompoundOrEmpty("loot"));else errAt=idle;}
 /** Le resultat arrive : chaque rouleau garde sa vitesse puis ralentit jusqu'a la case du lot. */
 private void land(CompoundTag l){for(int c=0;c<3;c++){from[c]=reel(c,0);target[c]=(int)Math.ceil(from[c])+24+c*8;}loot=l;elapsed=0;}
 public void start(){if(requested)return;requested=true;reqAt=idle;ClientNet.send(new Payloads.LuckyRoll(pos));}
 public void previewRequest(){if(System.getProperty("mmorpg.showcase","").isEmpty())throw new IllegalStateException("Private preview");requested=true;reqAt=idle;}
 public void previewResult(){if(System.getProperty("mmorpg.showcase","").isEmpty())throw new IllegalStateException("Private preview");if(!requested){requested=true;reqAt=idle;}var l=new CompoundTag();l.putString("item","mmorpg:potion_soin_majeure");l.putInt("count",5);land(l);}
 private static float duration(int col){return 48f+col*16;}
 /** Position du rouleau {@code col} en cases (la case k est centree quand la position vaut k). */
 private float reel(int col,float partial){
  if(loot==null){if(!requested)return 0;float tt=(errAt>=0?errAt:idle+partial)-reqAt;return col*1.37f+tt*.55f;}
  float p=Math.clamp((elapsed+partial)/duration(col),0,1);float u=p-1,c1=.9f;float e=1+(c1+1)*u*u*u+c1*u*u;
  return from[col]+(target[col]-from[col])*e;}
 private ItemStack slot(int col,int k){if(loot!=null&&k==target[col])return icon(loot.getStringOr("item","mmorpg:piece_or"));return strip.get(Math.floorMod(k*7+col*5+Math.floorMod(k*k,11),strip.size()));}
 private static void bigItem(GuiGraphicsExtractor g,ItemStack s,float cx,float cy,float scale){g.pose().pushMatrix();g.pose().translate(cx-8*scale,cy-8*scale);g.pose().scale(scale,scale);g.item(s,0,0);g.pose().popMatrix();}
 @Override public boolean mouseScrolled(double x,double y,double sx,double sy){board.scroll(-(int)Math.signum(sy));return true;}
 private ItemStack icon(String id){return new ItemStack(ForgeRecipes.resolveItem(id));}
 @Override protected void renderContent(GuiGraphicsExtractor g,int mx,int my,float partial){
  Ui.rounded(g,left,top,pw,ph,9,Ui.withAlpha(Ui.darker(tier.color,.16f),232));
  Ui.border(g,left,top,pw,ph,tier.color);
  int mid=left+pw/2;
  ReelBoard.rings(g,left+14,mid-150,top+17,tier.color);ReelBoard.rings(g,mid+150,left+pw-40,top+17,tier.color);
  ReelBoard.banner(g,font,mid,top+8,270,"LUCKY BLOCK "+tier.label.toUpperCase(java.util.Locale.ROOT),"Les runes d’Aeloria révèlent votre fortune",tier.color);
  int x=left+18,y=top+54,rw=pw-36;
  int rh=Math.max(90,ph-54-86-34);boolean spinning=loot!=null&&elapsed<80,finished=loot!=null&&!spinning;
  boolean showBoard=!requested&&loot==null;
  if(showBoard){
   var hover=board.render(g,font,x,y,rw,rh+34-34+0,mx,my,idle,(r,run)->click(r[0],r[1],r[2],r[3],run));
   String hint=hover!=null?hover.name()+"  "+hover.qty()+"  ·  "+hover.chance():"Survole un lot pour voir sa chance.";
   g.centeredText(font,Component.literal(font.plainSubstrByWidth(hint,rw)),mid,y+rh+4,hover!=null?tier.color:Ui.MUTED);
  }else{
  Ui.inset(g,x,y,rw,rh);
  int cw=(rw-16)/3;
  for(int col=0;col<3;col++){
   int sx=x+6+col*(cw+2),wy=y+7,wh=rh-14;
   Ui.rounded(g,sx,wy,cw,wh,7,Ui.withAlpha(Ui.darker(tier.color,.25f),190));Ui.border(g,sx,wy,cw,wh,Ui.alpha(tier.color,.4f));
   boolean stopped=loot!=null&&elapsed>=duration(col);
   int cs=Math.max(20,Math.min(cw-28,(wh-16)/3-8)),pitch=cs+10;float cyc=wy+wh/2f;
   float s=reel(col,partial),speed=Math.abs(reel(col,partial+.5f)-s)*2;int base=(int)Math.floor(s);
   // les cases defilent de haut en bas ; les objets restent fixes dans leur case
   g.enableScissor(sx+2,wy+2,sx+cw-2,wy+wh-2);
   for(int k=base-3;k<=base+3;k++){
    float yc=cyc+(s-k)*pitch;int ix=sx+(cw-cs)/2,iy=Math.round(yc-cs/2f);
    if(iy>wy+wh||iy+cs<wy)continue;
    boolean win=stopped&&k==target[col];
    Ui.rounded(g,ix,iy,cs,cs,4,win?Ui.darker(tier.color,.45f):0xFF1C162C);
    Ui.border(g,ix,iy,cs,cs,win?Ui.lighter(tier.color,.25f+.2f*(float)Math.sin((idle+partial)*.25f)):Ui.alpha(tier.color,.45f));
    if(speed>.35f){int streak=Math.min(cs/2,Math.round(speed*10));g.fill(ix+3,iy-streak,ix+4,iy,Ui.alpha(tier.color,.35f));g.fill(ix+cs-4,iy-streak,ix+cs-3,iy,Ui.alpha(tier.color,.35f));}
    bigItem(g,slot(col,k),ix+cs/2f,iy+cs/2f,Math.max(1f,(cs-10)/16f));
   }
   g.disableScissor();
   // fondus haut/bas : effet de tambour
   int fade=Math.max(8,wh/4),edge=Ui.withAlpha(Ui.darker(tier.color,.12f),235);
   g.fillGradient(sx+1,wy+1,sx+cw-1,wy+fade,edge,edge&0x00FFFFFF);g.fillGradient(sx+1,wy+wh-fade,sx+cw-1,wy+wh-1,edge&0x00FFFFFF,edge);
   // ligne de gain : reperes fixes au centre de la colonne
   int ly=Math.round(cyc);g.fill(sx+3,ly,sx+(cw-cs)/2-3,ly+1,tier.color);g.fill(sx+(cw+cs)/2+3,ly,sx+cw-3,ly+1,tier.color);
   Ui.diamond(g,sx+4,ly,3,tier.color);Ui.diamond(g,sx+cw-5,ly,3,tier.color);
   Ui.rounded(g,sx+cw/2-9,y+rh-12,18,2,1,tier.color);
  }
  }
  String label=!error.isEmpty()?"Fermer":!requested?"Ouvrir le Lucky Block":spinning?"Révéler maintenant":finished?"Fermer":"Invocation…";
  int bw=!requested&&loot==null?rw-126:rw;
  button(g,x,y+rh+22,bw,24,label,!requested||loot!=null||!error.isEmpty(),tier.color,()->{if(!error.isEmpty())onClose();else if(!requested)start();else if(spinning)elapsed=80;else onClose();});
  if(!requested&&loot==null)button(g,x+rw-118,y+rh+22,118,24,board.showAll()?"COLONNES":"TOUS LES LOTS",true,tier.color,board::toggleAll);
  int resultY=top+ph-54;Ui.inset(g,x,resultY,rw,40);
  String title=!error.isEmpty()?error:finished?"✦ TRÉSOR OBTENU ✦":requested?"Les runes révèlent votre trésor…":"Un reliquaire consommé · Une récompense garantie";
  g.centeredText(font,Component.literal(font.plainSubstrByWidth(title,pw-40)),left+pw/2,resultY+6,error.isEmpty()?tier.color:Ui.RED);
  String detail=finished?(loot.getLongOr("gold",0)>0?loot.getLongOr("gold",0)+" pièces d’or":loot.getIntOr("count",1)+" × "+icon(loot.getStringOr("item","mmorpg:piece_or")).getHoverName().getString()):"Chaque Lucky Block renferme un trésor d’Aeloria.";
  g.centeredText(font,Component.literal(font.plainSubstrByWidth(detail,pw-40)),left+pw/2,resultY+23,finished?Ui.GREEN:Ui.MUTED);
 }
}
