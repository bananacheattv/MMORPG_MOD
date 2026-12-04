package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.input.KeyEvent;

/** Menu principal a onglets du mod. */
public abstract class MenuScreen extends MmoScreen {
    public enum Tab {
        PERSONNAGE("Personnage"), COMPETENCES("Compétences"), QUETES("Quêtes"), GROUPE("Groupe"), GUILDE("Guilde"), ARENE("Arène"), FAMILIERS("Familiers"), MONTURES("Montures"), COSMETIQUES("Cosmétiques"), BESTIAIRE("Bestiaire"), TALENTS("Talents"), METIERS("Métiers"), SUCCES("Succès"), JOURNAL("Journal"), BOUTIQUE("Boutique"), WIKI("Wiki"), AMIS("Amis"), CREATIF("Créatif");

        public final String label;

        Tab(String label) {
            this.label = label;
        }
    }

    public static Tab lastTab = Tab.PERSONNAGE;
    protected final Tab tab;
    protected int contentTop;

    protected MenuScreen(Tab tab) {
        super(tab.label);
        this.tab = tab;
    }

    public static void open(Tab tab) {
        if(tab==Tab.CREATIF){var mc=Minecraft.getInstance();if(mc.player!=null&&ClientData.creativeAllowed&&mc.player.hasInfiniteMaterials())mc.gui.setScreen(new AeloriaCreativeScreen());return;}
        if(tab==Tab.AMIS){var t=new net.minecraft.nbt.CompoundTag();t.putString("action","open");com.mmorpg.client.ClientNet.send(new com.mmorpg.network.Payloads.SocialAction("friends",t));return;}
        if(tab==Tab.GUILDE||tab==Tab.ARENE||tab==Tab.BOUTIQUE){var t=new net.minecraft.nbt.CompoundTag();t.putString("action","open");com.mmorpg.client.ClientNet.send(new com.mmorpg.network.Payloads.SocialAction(tab==Tab.GUILDE?"guild":tab==Tab.BOUTIQUE?"store":"arena",t));return;}
        if (tab == Tab.PERSONNAGE) {             // personnage + inventaire + equipement (aussi sans classe)
            lastTab = tab;
            Minecraft.getInstance().gui.setScreen(new CharacterScreen(Minecraft.getInstance().player));
            return;
        }
        if (tab == Tab.WIKI) {
            lastTab = tab;
            Minecraft.getInstance().gui.setScreen(new WikiScreen());
            return;
        }
        if (!ClientData.DATA.playerClass.isPlayable()) {
            Minecraft.getInstance().gui.setScreen(new ClassSelectScreen());
            return;
        }
        lastTab = tab;
        Minecraft.getInstance().gui.setScreen(switch (tab) {
            case PERSONNAGE -> new CharacterScreen(Minecraft.getInstance().player);
            case COMPETENCES -> new SkillsScreen();
            case QUETES -> new QuestLogScreen();
            case GROUPE -> new PartyScreen();
            case FAMILIERS -> new PetsScreen();
            case MONTURES -> new MountsScreen();
            case COSMETIQUES -> new CosmeticsScreen();
            case BESTIAIRE -> new BestiaryScreen();
            case TALENTS -> new TalentsScreen();
            case METIERS -> new JobsScreen();
            case SUCCES -> new AchievementsScreen();
            case WIKI -> new WikiScreen();
            case JOURNAL -> new JournalScreen();
            case GUILDE,ARENE,BOUTIQUE,AMIS,CREATIF -> throw new IllegalStateException("Server-backed screen");
        });
    }

    @Override
    protected void init() {
        super.init();
        this.contentTop = top + 54;
    }

    @Override
    protected int bandHeight() {
        return 54;
    }

    @Override
    protected Tab navActive() {
        return tab;
    }

    @Override
    protected final void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        renderTab(g, mx, my, a);
    }

    protected abstract void renderTab(GuiGraphicsExtractor g, int mx, int my, float a);

    /** Onglet visible : sa fonctionnalite n'est pas coupee par les operateurs (/fonctionnalites). */
    public static boolean enabled(Tab t){String key=switch(t){case COMPETENCES->"competences";case QUETES->"quetes";case GUILDE->"guildes";case ARENE->"arenes";case FAMILIERS->"familiers";case MONTURES->"montures";case BOUTIQUE->"boutique";case COSMETIQUES->"cosmetiques";case GROUPE->"groupes";case BESTIAIRE->"bestiaire";case METIERS->"metiers";case SUCCES->"succes";case WIKI->"wiki";default->"";};return key.isEmpty()||ClientData.features.getBooleanOr(key,true);}

    /** Barre d'onglets du menu (partagee avec l'ecran Personnage, qui est un ecran d'inventaire). */
    private static int navPage;private static Tab navActive;
    public static void drawTabs(GuiGraphicsExtractor g, net.minecraft.client.gui.Font font, int left, int top, int pw, Tab active, int mx, int my,
                                java.util.function.BiConsumer<int[], Runnable> click) {
        var available=new java.util.ArrayList<Tab>(java.util.Arrays.asList(Tab.values()));available.remove(Tab.CREATIF);
        if(Minecraft.getInstance().player!=null&&ClientData.creativeAllowed&&Minecraft.getInstance().player.hasInfiniteMaterials())available.add(1,Tab.CREATIF);
        available.removeIf(t->!enabled(t));
        Tab[] tabs=available.toArray(Tab[]::new);
        // bouton d'edition de l'interface (HUD) au bout de la barre d'onglets
        int ex = left + pw - 8 - 18;
        boolean eh = Ui.in(mx, my, ex, top + 6, 18, 18);
        g.fill(ex, top + 6, ex + 18, top + 24, eh ? Ui.CARD_HOVER : Ui.CARD);
        Ui.border(g, ex, top + 6, 18, 18, eh ? Ui.GOLD : Ui.LINE);
        g.fill(ex + 4, top + 10, ex + 14, top + 11, eh ? Ui.GOLD_LIGHT : Ui.MUTED);         // pictogramme : cadres d'interface
        g.fill(ex + 4, top + 10, ex + 5, top + 20, eh ? Ui.GOLD_LIGHT : Ui.MUTED);
        g.fill(ex + 4, top + 19, ex + 14, top + 20, eh ? Ui.GOLD_LIGHT : Ui.MUTED);
        g.fill(ex + 13, top + 10, ex + 14, top + 20, eh ? Ui.GOLD_LIGHT : Ui.MUTED);
        g.fill(ex + 6, top + 12, ex + 10, top + 14, eh ? Ui.GOLD : Ui.GOLD_DARK);
        g.fill(ex + 8, top + 16, ex + 12, top + 18, eh ? Ui.GOLD : Ui.GOLD_DARK);
        if (eh) g.setComponentTooltipForNextFrame(font, java.util.List.of(net.minecraft.network.chat.Component.literal("Modifier l'interface (HUD)"),
                net.minecraft.network.chat.Component.literal("Déplacer, redimensionner ou masquer les éléments affichés").withColor(0x9C9282)), mx, my);
        click.accept(new int[]{ex, top + 6, 18, 18}, () -> Minecraft.getInstance().gui.setScreen(new HudEditorScreen(Minecraft.getInstance().gui.screen())));
        drawMusicButton(g, font, ex - 20, top + 6, mx, my, click);
        drawArrowButton(g, font, ex - 40, top + 6, mx, my, click);
        // une seule ligne d'icones avec leur nom en petit dessous ; infobulle au survol
        int availW=ex-40-4-(left+8);int cell=Math.max(16,Math.min(56,availW/tabs.length));int sz=Math.min(24,cell-8);
        int x0=left+8,iy=top+4;float sc=1f;for(Tab q:tabs)sc=Math.min(sc,(cell-4f)/Math.max(1,font.width(q.label)));
        for(int i=0;i<tabs.length;i++){
            Tab t=tabs[i];int tx=x0+i*cell;int cw=cell-2;
            boolean on=t==active,hover=Ui.in(mx,my,tx,iy,cw,36);
            g.fill(tx,iy,tx+cw,iy+36,on||hover?Ui.CARD_HOVER:Ui.CARD);
            Ui.border(g,tx,iy,cw,36,on?Ui.GOLD:hover?Ui.GOLD_DARK:Ui.LINE);
            g.blit(net.minecraft.client.renderer.RenderPipelines.GUI_TEXTURED,com.mmorpg.MMORPG.id("textures/gui/tabs/"+t.name().toLowerCase(java.util.Locale.ROOT)+".png"),tx+(cw-sz)/2,iy+3,0,0,sz,sz,16,16,16,16,on||hover?0xFFFFFFFF:0xCCFFFFFF);
            g.pose().pushMatrix();g.pose().translate(tx+cw/2f-font.width(t.label)*sc/2f,iy+3+sz+3);g.pose().scale(sc,sc);
            g.text(font,t.label,0,0,on?Ui.GOLD:Ui.MUTED,false);g.pose().popMatrix();
            if(hover)g.setComponentTooltipForNextFrame(font,java.util.List.of(net.minecraft.network.chat.Component.literal(t.label)),mx,my);
            if(!on)click.accept(new int[]{tx,iy,cw,36},()->open(t));
        }
    }

    /** Bouton flèche : active ou désactive la flèche de quête. */
    private static void drawArrowButton(GuiGraphicsExtractor g, net.minecraft.client.gui.Font font, int x, int y, int mx, int my,
                                        java.util.function.BiConsumer<int[], Runnable> click) {
        boolean on = com.mmorpg.client.ClientConfig.SHOW_QUEST_ARROW.get();
        boolean hover = Ui.in(mx, my, x, y, 18, 18);
        int col = hover ? Ui.GOLD_LIGHT : Ui.MUTED;
        g.fill(x, y, x + 18, y + 18, hover ? Ui.CARD_HOVER : Ui.CARD);
        Ui.border(g, x, y, 18, 18, hover ? Ui.GOLD : Ui.LINE);
        g.fill(x + 8, y + 9, x + 10, y + 15, col);                                       // pictogramme : flèche vers le haut
        for (int i = 0; i < 4; i++) g.fill(x + 8 - i, y + 9 - i, x + 10 + i, y + 10 - i, col);
        if (!on) for (int i = 0; i < 14; i++) g.fill(x + 2 + i, y + 15 - i, x + 4 + i, y + 16 - i, Ui.RED);
        if (hover) g.setComponentTooltipForNextFrame(font, java.util.List.of(
                net.minecraft.network.chat.Component.literal("Flèche de quête : " + (on ? "activée" : "désactivée")),
                net.minecraft.network.chat.Component.literal("Cliquer pour " + (on ? "la masquer" : "l'afficher")).withColor(0x9C9282)), mx, my);
        click.accept(new int[]{x, y, 18, 18}, () -> {
            com.mmorpg.client.ClientConfig.SHOW_QUEST_ARROW.set(!on);
            com.mmorpg.client.ClientConfig.SHOW_QUEST_ARROW.save();
        });
    }

    private static final int[] MUSIC_STEPS = {100, 70, 40, 15, 0};

    /** Bouton haut-parleur : change le volume de la musique d'ambiance (100, 70, 40, 15 %, coupee). */
    private static void drawMusicButton(GuiGraphicsExtractor g, net.minecraft.client.gui.Font font, int x, int y, int mx, int my,
                                        java.util.function.BiConsumer<int[], Runnable> click) {
        int vol = com.mmorpg.client.ClientConfig.AMBIENT_MUSIC_VOLUME.get();
        boolean hover = Ui.in(mx, my, x, y, 18, 18);
        int col = hover ? Ui.GOLD_LIGHT : Ui.MUTED;
        g.fill(x, y, x + 18, y + 18, hover ? Ui.CARD_HOVER : Ui.CARD);
        Ui.border(g, x, y, 18, 18, hover ? Ui.GOLD : Ui.LINE);
        g.fill(x + 3, y + 7, x + 6, y + 11, col);                                       // haut-parleur
        for (int i = 0; i < 4; i++) g.fill(x + 6 + i, y + 7 - i, x + 7 + i, y + 11 + i, col);
        if (vol <= 0) {                                                                // coupe : croix
            for (int i = 0; i < 5; i++) {
                g.fill(x + 11 + i, y + 6 + i, x + 12 + i, y + 7 + i, Ui.RED);
                g.fill(x + 11 + i, y + 10 - i, x + 12 + i, y + 11 - i, Ui.RED);
            }
        } else {
            g.fill(x + 12, y + 7, x + 13, y + 11, col);
            if (vol >= 50) g.fill(x + 14, y + 5, x + 15, y + 13, col);
            if (vol >= 90) g.fill(x + 16, y + 3, x + 17, y + 15, col);
        }
        if (hover) g.setComponentTooltipForNextFrame(font, java.util.List.of(
                net.minecraft.network.chat.Component.literal("Musique d'ambiance : " + (vol <= 0 ? "coupée" : vol + " %")),
                net.minecraft.network.chat.Component.literal("Cliquer pour baisser (hub et donjons)").withColor(0x9C9282)), mx, my);
        click.accept(new int[]{x, y, 18, 18}, () -> {
            int next = MUSIC_STEPS[0];
            for (int s : MUSIC_STEPS) {
                if (s < vol) {
                    next = s;
                    break;
                }
            }
            com.mmorpg.client.ClientConfig.AMBIENT_MUSIC_VOLUME.set(next);
            com.mmorpg.client.ClientConfig.AMBIENT_MUSIC_VOLUME.save();
        });
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (com.mmorpg.client.Keys.MENU.matches(event) && !(getFocused() instanceof net.minecraft.client.gui.components.EditBox)) {
            onClose();
            return true;
        }
        return super.keyPressed(event);
    }
}
