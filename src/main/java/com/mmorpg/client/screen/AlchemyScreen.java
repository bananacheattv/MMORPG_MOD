package com.mmorpg.client.screen;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.*;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** Grille d'alchimie : cinq essais de huit cases ; une argile = une tentative, on monte le plus loin possible. */
public final class AlchemyScreen extends MmoScreen {
    private CompoundTag data;private boolean busy;
    public AlchemyScreen(CompoundTag data){super("Alchimie");this.data=data;}
    public void update(CompoundTag d){data=d;busy=false;}
    @Override protected int designHeight(){return 330;}
    private void send(String action){var t=new CompoundTag();t.putString("action",action);ClientNet.send(new Payloads.SocialAction("alchemy",t));busy=true;}
    @Override protected void renderContent(GuiGraphicsExtractor g,int mx,int my,float a){
        Ui.frame(g,left,top,pw,ph,Ui.GOLD,false);Ui.title(g,left+pw/2,top+9,"✦ GRILLE D’ALCHIMIE ✦",Ui.GOLD_LIGHT);
        int clay=data.getIntOr("clay",0),row=data.getIntOr("row",0);boolean active=data.getBooleanOr("active",false),over=data.getBooleanOr("over",false);
        int[] picks=data.getIntArray("picks").orElse(new int[5]),chance=data.getIntArray("chance").orElse(new int[]{100,80,65,50,35});
        int rewardRow=data.getIntOr("rewardRow",-1),rewardCol=data.getIntOr("rewardCol",-1);var grid=data.getListOrEmpty("grid");
        g.centeredText(font,Component.literal(clay+" argile(s) · une argile = un essai · montez le plus loin possible"),left+pw/2,top+25,0xFFC8A2FF);
        int lab=62,gx=left+14+lab,cw=(pw-28-lab)/8,ch=Math.min(46,(ph-120)/5),gy=top+42;
        for(int r=0;r<5;r++){int y=gy+r*(ch+3);boolean reached=active&&r<row||over&&r<row;boolean next=active&&r==row;
            Ui.inset(g,left+14,y,pw-28,ch);
            g.text(font,Component.literal("Essai "+(r+1)),left+20,y+ch/2-9,next?Ui.GOLD_LIGHT:Ui.TEXT,false);
            g.text(font,Component.literal(chance[r]+" %"),left+20,y+ch/2+2,next?Ui.GOLD:Ui.MUTED,false);
            var cells=grid.getListOrEmpty(r);
            for(int c=0;c<8&&c<cells.size();c++){var cell=cells.getCompoundOrEmpty(c);int x=gx+c*cw;
                boolean pick=(active||over)&&r<row&&picks[r]==c;boolean won=over&&r==rewardRow&&c==rewardCol;
                int col=won?0xFF7FE08A:pick?Ui.GOLD:next?0xFF5A4A78:0xFF2A2438;
                Ui.frame(g,x+1,y+2,cw-2,ch-4,col&0xFFFFFF,pick||won);
                if(pick||won){int bc=won?0xFF7FE08A:0xFFFFC44D;int x0=x+1,y0=y+2,x1=x+cw-1,y1=y+ch-2;g.fill(x0,y0,x1,y0+2,bc);g.fill(x0,y1-2,x1,y1,bc);g.fill(x0,y0,x0+2,y1,bc);g.fill(x1-2,y0,x1,y1,bc);}
                var item=com.mmorpg.crafting.ForgeRecipes.resolveItem(cell.getStringOr("item",""));
                g.item(new ItemStack(item),x+(cw-16)/2,y+(ch-16)/2);int n=cell.getIntOr("count",1);
                if(n>1)g.text(font,Component.literal(String.valueOf(n)),x+cw-font.width(String.valueOf(n))-4,y+ch-12,0xFFFFFFFF,true);
                if(over&&r!=rewardRow)g.fill(x+1,y+2,x+cw-1,y+ch-2,0x66000000);
            }
        }
        int by=gy+5*(ch+3)+6;
        String msg=data.getStringOr("status","");
        if(msg.isBlank())msg=over?"Tentative terminée. Utilise une nouvelle argile pour rejouer.":active?(row==0?"Lance le premier essai.":"Encaisse ta récompense ou tente l'essai suivant (risque de retomber d'une ligne)."):"Utilise une argile pour commencer. Les argiles s’achètent en boutique.";
        g.centeredText(font,Component.literal(font.plainSubstrByWidth(msg,pw-24)),left+pw/2,by,Ui.GOLD);
        int y=top+ph-30,bw=(pw-24-12)/4;
        button(g,left+12,y,bw,20,"Utiliser une argile",!busy&&!active&&clay>0,Ui.GREEN,()->send("start"));
        button(g,left+12+bw+4,y,bw,20,active&&row<5?"Essai "+(row+1)+" ("+chance[row]+" %)":"Tenter l’essai",!busy&&active&&row<5,Ui.GOLD,()->send("step"));
        button(g,left+12+2*(bw+4),y,bw,20,"Encaisser",!busy&&active&&row>=1,Ui.GREEN,()->send("cash"));
        button(g,left+12+3*(bw+4),y,bw,20,"Fermer",true,Ui.MUTED,this::onClose);
    }
}
