package com.mmorpg.client.screen;

import com.mmorpg.client.ui.*;
import com.mmorpg.hub.HubGuides;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/** In-world character conversation, rather than a destination menu or an automatic book of pages. */
public final class HubGuideScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    private final int guide,entity,completed;private final boolean hasClass;private int page;
    private com.mmorpg.entity.hub.HubGuideEntity portrait;
    private static final String[][][] DIALOGUE=com.mmorpg.hub.HubGuideLines.PAGES;
    public HubGuideScreen(CompoundTag data){super("Conversation");guide=Math.clamp(data.getIntOr("guide",0),0,4);entity=data.getIntOr("entity",-1);completed=data.getIntOr("completed",0);hasClass=data.getBooleanOr("hasClass",false);}
    private int spoken=-1;
    @Override public void removed(){com.mmorpg.client.VoiceClient.stop();super.removed();}
    @Override protected void renderContent(GuiGraphicsExtractor g,int mx,int my,float partial){
        if(spoken!=page){spoken=page;com.mmorpg.client.VoiceClient.say(HubGuides.NAMES[guide],com.mmorpg.hub.HubGuideLines.spoken(guide,page));}
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g,left,top,pw,ph);
        Ui.screenHeader(g,left,top,pw,30,HubGuides.NAMES[guide].toUpperCase(java.util.Locale.ROOT),"Conversation");
        int portraitW=Math.min(122,pw/3),x=left+portraitW+30,w=pw-portraitW-42;
        int ph2=ph-80;
        Ui.rounded(g,left+10,top+38,portraitW,ph2,8,0x80120C1E);
        Ui.rounded(g,left+12,top+38+ph2-30,portraitW-4,26,6,0x40D4AF37);
        if(portrait==null&&minecraft.level!=null){portrait=com.mmorpg.registry.ModEntities.HUB_GUIDE.get().create(minecraft.level,net.minecraft.world.entity.EntitySpawnReason.COMMAND);portrait.setId(130000+guide);portrait.guide(guide);portrait.setCustomNameVisible(false);}
        if(portrait!=null)com.mmorpg.client.ui.Ui.entityFollowsMouse(g,left+12,top+41,left+portraitW+8,top+38+ph2-6,Math.max(15,(ph-105)/3),.0625f,mx,my,portrait);
        Ui.roundedOutline(g,left+10,top+38,portraitW,ph2,8,Ui.withAlpha(Ui.GOLD,0x90));
        // bulle de dialogue
        int bx=x-8,bw=w+8;
        Ui.rounded(g,bx,top+38,bw,ph2,8,0xC01C1430);
        Ui.roundedOutline(g,bx,top+38,bw,ph2,8,0x887D659D);
        Ui.diamond(g,bx,top+38+ph2/2,4,Ui.GOLD);
        var text=DIALOGUE[guide][page];
        Ui.diamond(g,x+3,top+51,3,Ui.GOLD);
        Ui.scaledText(g,Ui.fit(text[0],(int)((w-20)/1.2f)),x+12,top+46,1.2f,Ui.GOLD_LIGHT,false);
        g.fill(x,top+60,x+w-12,top+61,Ui.LINE);
        int y=top+68;
        for(int i=1;i<text.length;i++){Ui.wrap(g,text[i],x,y,w-12,0xFFD8CFE8);y+=font.split(net.minecraft.network.chat.Component.literal(text[i]),w-12).size()*10+10;}
        // pages
        for(int i=0;i<DIALOGUE[guide].length;i++)Ui.diamond(g,bx+bw-14-(DIALOGUE[guide].length-1-i)*10,top+46,3,i==page?Ui.GOLD:0xFF4A4060);
        int met=Integer.bitCount(completed&31);
        String footer=met+" / 5 guides rencontrés";
        g.text(font,footer,left+12,top+ph-26,Ui.MUTED,false);
        Ui.miniBar(g,left+12,top+ph-15,portraitW,met/5f,Ui.GOLD);
        int by=top+ph-32;
        if(page>0)goldButton(g,x,by,74,20,"Retour",true,0xFF4A3A6A,()->page--);
        if(guide==3&&page>0){var t=new net.minecraft.nbt.CompoundTag();t.putString("action","open");goldButton(g,x+80,by,110,20,"Ma guilde",true,0xFF4A3A6A,()->com.mmorpg.client.ClientNet.send(new com.mmorpg.network.Payloads.SocialAction("guild",t)));}
        goldButton(g,left+pw-160,by,148,20,page==0?"Continuer":"Merci, j'ai compris",true,page==0?Ui.GOLD:0xFF3A8A4A,()->{if(page==0)page++;else{com.mmorpg.client.ClientNet.send(new com.mmorpg.network.Payloads.HubAction(com.mmorpg.network.Payloads.HubAction.GUIDE_COMPLETE,entity,0));onClose();}});
    }
    @Override public void tick(){if(portrait!=null)portrait.tickCount++;}
}
