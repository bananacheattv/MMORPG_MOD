package com.mmorpg.client.screen;
import com.mmorpg.client.*;
import com.mmorpg.client.ui.*;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.*;
import net.minecraft.world.item.ItemStack;
public final class PvpStoreScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
 private final CompoundTag data;private final java.util.List<CompoundTag> products=new java.util.ArrayList<>();private int category,scroll,selected;private final ItemPreview3D preview=new ItemPreview3D();
 public PvpStoreScreen(CompoundTag t){super("Intendant des arènes");data=t;var list=t.getListOrEmpty("products");for(int i=0;i<list.size();i++)products.add(list.getCompoundOrEmpty(i));}
 public void selectCategory(int value){category=Math.clamp(value,0,2);selected=scroll=0;}
@Override protected int designHeight(){return 300;}
 private java.util.List<CompoundTag> visible(){return products.stream().filter(p->category==0?p.getStringOr("unlock","").isEmpty()&&!p.getStringOr("id","").startsWith("pvp_"):category==1?p.getStringOr("id","").startsWith("pvp_"):!p.getStringOr("unlock","").isEmpty()).toList();}
 @Override public boolean mouseScrolled(double x,double y,double dx,double dy){scroll=Math.max(0,scroll-(int)Math.signum(dy));return true;}
 private void action(String action,CompoundTag product){var t=new CompoundTag();t.putString("action",action);t.putString("product",product.getStringOr("id",""));t.putLong("price",product.getLongOr("price",0));t.putString("request",java.util.UUID.randomUUID().toString());if(action.equals("title"))t.putString("title",product.getStringOr("unlock","").substring(6));ClientNet.send(new Payloads.SocialAction("pvp",t));}
 @Override protected void renderContent(GuiGraphicsExtractor g,int mx,int my,float a){
  if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
  Ui.panel(g,left,top,pw,ph);
  Ui.headerBand(g,left,top,pw,34);
  Ui.title(g,left+pw/2,top+7,"INTENDANT DES ARÈNES",Ui.GOLD_LIGHT);
  g.centeredText(font,net.minecraft.network.chat.Component.literal("Équipement, potions et titres d'arène"),left+pw/2,top+20,Ui.MUTED);
  long points=data.getLongOr("points",0);
  String pt=Ui.gold(points)+" points d'arène";int ptw=font.width(pt)+28;
  Ui.rounded(g,left+pw-10-ptw,top+9,ptw,16,6,0xC0402010);Ui.roundedOutline(g,left+pw-10-ptw,top+9,ptw,16,6,0xFFE87936);
  Ui.smallItem(g,new ItemStack(net.minecraft.world.item.Items.IRON_SWORD),left+pw-6-ptw,top+11,11);
  g.text(font,pt,left+pw-10-ptw+20,top+13,0xFFFFC090,false);
  String[] cats={"Potions","Équipement PvP","Titres et monture"};
  net.minecraft.world.item.Item[] icons={net.minecraft.world.item.Items.POTION,net.minecraft.world.item.Items.NETHERITE_CHESTPLATE,net.minecraft.world.item.Items.NAME_TAG};
  int tx=left+10;
  for(int i=0;i<3;i++){int cat=i;int w=Ui.tabPill(g,tx,top+42,cats[i],new ItemStack(icons[i]),category==i,mouseX,mouseY);final int tx0=tx;click(tx0,top+42,w,16,()->{category=cat;scroll=selected=0;});tx+=w+4;}
  var shown=visible();int x=left+8,y=top+64,bottom=top+ph-30;
  int lw=(pw-22)*3/5,rowH=34,rows=Math.max(1,(bottom-y-22)/rowH);
  scroll=Math.clamp(scroll,0,Math.max(0,shown.size()-rows));selected=Math.clamp(selected,0,Math.max(0,shown.size()-1));
  Ui.inset(g,x,y,lw,bottom-y);
  Ui.header(g,x+5,y+6,lw-10,cats[category].toUpperCase(java.util.Locale.ROOT)+"  "+shown.size());
  for(int i=0;i<rows&&scroll+i<shown.size();i++){int index=scroll+i;var p=shown.get(index);int ry=y+18+i*rowH;
   boolean sel=index==selected,hov=hovered(x+3,ry,lw-6,rowH-3),owned=p.getBooleanOr("owned",false);
   Ui.rounded(g,x+3,ry,lw-6,rowH-3,5,sel?0xD0382550:hov?0xA02C1F42:0x70201832);if(sel)Ui.roundedOutline(g,x+3,ry,lw-6,rowH-3,5,Ui.GOLD);
   String item=p.getStringOr("item","");
   if(!item.isEmpty()){var st=new ItemStack(com.mmorpg.crafting.ForgeRecipes.resolveItem("mmorpg:"+item));Ui.rarityBox(g,st,x+7,ry+4,23);}else Ui.emptySlot(g,x+7,ry+4,23);
   g.text(font,Ui.fit(p.getStringOr("label",""),lw-120),x+36,ry+5,owned?Ui.GREEN:Ui.TEXT,false);
   g.text(font,"Niv. "+p.getIntOr("level",1)+(owned?"  ·  Débloqué":""),x+36,ry+17,owned?Ui.GREEN:0xFF8A7FA0,false);
   String pr=Ui.gold(p.getLongOr("price",0))+" pts";int prw=font.width(pr)+12;
   Ui.rounded(g,x+lw-12-prw,ry+8,prw,14,5,0x60402010);Ui.roundedOutline(g,x+lw-12-prw,ry+8,prw,14,5,points>=p.getLongOr("price",0)?0xFFE87936:0xFF6A4A3A);
   g.text(font,pr,x+lw-6-prw,ry+11,points>=p.getLongOr("price",0)?0xFFFFC090:0xFF9A7A6A,false);
   click(x+3,ry,lw-6,rowH-3,()->selected=index);}
  if(shown.size()>rows){int trackH=rows*rowH-3,th=Math.max(12,trackH*rows/shown.size()),tyy=y+18+(trackH-th)*scroll/Math.max(1,shown.size()-rows);Ui.rounded(g,x+lw-5,y+18,3,trackH,1,0x60100B20);Ui.rounded(g,x+lw-5,tyy,3,th,1,Ui.GOLD);}
  int rx=x+lw+6,rw=left+pw-8-rx;Ui.inset(g,rx,y,rw,bottom-y);
  if(!shown.isEmpty()){var p=shown.get(selected);String item=p.getStringOr("item","");int pvH=Math.max(40,(bottom-y)/2-10);
   Ui.rounded(g,rx+5,y+5,rw-10,pvH,7,0x80201832);Ui.roundedOutline(g,rx+5,y+5,rw-10,pvH,7,Ui.withAlpha(Ui.GOLD,0x80));
   if(!item.isEmpty())preview.draw(g,new ItemStack(com.mmorpg.crafting.ForgeRecipes.resolveItem("mmorpg:"+item)),rx+7,y+7,rw-14,pvH-4,-.15f,.5f);
   int textY=y+pvH+12;
   g.text(font,Ui.fit(p.getStringOr("label",""),rw-16),rx+8,textY,Ui.GOLD_LIGHT,false);textY+=13;
   Ui.wrap(g,category==1?"Spécialisation PvP : dégâts et résistance contre les joueurs. Moins efficace contre les monstres. Quatre pièces renforcent la résilience.":p.getStringOr("unlock","").startsWith("mount:")?"Monture 3D exclusive obtenue uniquement avec les points gagnés en arène.":"Récompense d'arène.",rx+8,textY,rw-16,0xFFD8CFE8);
   boolean owned=p.getBooleanOr("owned",false);boolean title=p.getStringOr("unlock","").startsWith("title:");
   goldButton(g,rx+6,bottom-26,rw-12,20,owned&&title?"Équiper le titre":owned?"Déjà débloqué":"Acheter · "+Ui.gold(p.getLongOr("price",0))+" pts",owned?title:points>=p.getLongOr("price",0)&&ClientData.DATA.level>=p.getIntOr("level",1),()->action(owned&&title?"title":"buy",p));}
  String status=data.getStringOr("status","");
  if(!status.isEmpty())g.centeredText(font,net.minecraft.network.chat.Component.literal(Ui.fit(status,pw-24)),left+pw/2,top+ph-20,Ui.GOLD);
 }
}
