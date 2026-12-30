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
    private static final String[][][] DIALOGUE={
        {{"Une nouvelle histoire","Bienvenue à la Citadelle ! Je suis Sélène, l’archiviste. Ici commence ta route vers le niveau 100.","Tu progresseras avec les quêtes, les boss, la forge et tes compagnons."},{"Trouve ta voie","Les quatre Maîtres de classe t’attendent dans leurs pavillons : Guerrier, Mage, Archer et Paladin.","Essaie leurs compétences avant de confirmer ton choix. Tu recevras un équipement de niveau 1."}},
        {{"L’aventure se prépare","Je suis Kaël. Une classe choisie, traverse le portail du spawn pour rejoindre les ateliers et les marchands.","Dans les mines, cherche les minerais. Dans les plaines, chasse et récolte. Les donjons abritent les boss."},{"Pars avec ton groupe","Les portails physiques donnent accès aux mines, plaines et donjons.","En groupe, seul le meneur lance le départ. Les membres prêts le suivent ; à la sortie, consulte ton résumé de gains."}},
        {{"Une arme se mérite","Borin, maître artisan. Les boss et les quêtes donnent les parchemins des équipements que tu veux fabriquer.","Apprends le parchemin correspondant, réunis les matériaux, puis utilise la forge arcanique."},{"Entretiens tes outils","Dans Amélioration, applique les runes d’Abondance, Prospection, Célérité et Ténacité.","Chaque rune possède cinq rangs. Les prix et les effets sont visibles avant de dépenser ton or."}},
        {{"Des racines communes","Je suis Élyra. Une guilde réunit des membres, une banque d’or et une progression commune jusqu’au niveau 10.","Chaque passage demande de l’XP, un gardien d’Yggdrasil vaincu et 10 000 or de guilde."},{"Unis face aux gardiens","Les buffs profitent à tous les membres : 1 000 or par buff pendant une heure.","Un gardien vaincu peut être rejoué après six heures. Les groupes servent aux expéditions. Je gère la fondation des guildes et les invitations ; tout le reste se fait dans le hall de ta guilde."}},
        {{"L’épreuve des équipes","Capitaine Néria. L’arène de feu accueille deux équipes de cinq ; les dunes, deux équipes de trois.","Tu affrontes des héros de ta tranche de vingt niveaux. L’inscription te laisse sur place jusqu’au groupe complet."},{"Contrôle le cristal","Une fois le groupe complet, confirme l’invitation. Frappe le cristal mobile pour le prendre aux couleurs de ton équipe.","Le cristal rapporte un point toutes les deux secondes, une élimination dix. La première équipe à 500 points gagne."}}
    };
    public HubGuideScreen(CompoundTag data){super("Conversation");guide=Math.clamp(data.getIntOr("guide",0),0,4);entity=data.getIntOr("entity",-1);completed=data.getIntOr("completed",0);hasClass=data.getBooleanOr("hasClass",false);}
    @Override protected void renderContent(GuiGraphicsExtractor g,int mx,int my,float partial){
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
