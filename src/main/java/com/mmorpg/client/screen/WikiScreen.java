package com.mmorpg.client.screen;

import com.mmorpg.client.ui.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.resources.Identifier;
import net.minecraft.util.FormattedCharSequence;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Wiki consultable en jeu : les pages de docs/wiki embarquees dans le mod, rangees par categorie. */
public class WikiScreen extends MenuScreen {
    private record Page(String file, String title) {
    }

    private record Line(char kind, String text) {
    }

    private static final String[] CATEGORIES = {"Débuter", "Activités", "Économie et social", "Collections", "Référence"};
    private static final int[] COLORS = {Ui.GOLD, Ui.BLUE, Ui.GREEN, 0xFFC58AFF, Ui.RED};
    private static final Page[][] PAGES = {
            {new Page("premiers-pas", "Premiers pas"), new Page("forge", "Forge Arcanique"), new Page("classes", "Classes"), new Page("competences", "Compétences"), new Page("combat", "Combat et bouclier"), new Page("inventaire", "Inventaire et sacs")},
            {new Page("quetes-hebdomadaires", "Quêtes hebdo"), new Page("donjons", "Donjons et boss"), new Page("arenes", "Arènes"), new Page("recompenses-pvp", "Équipement PvP"), new Page("metiers", "Métiers"), new Page("peche", "Pêche")},
            {new Page("economie", "Or, HDV, banque"), new Page("echanges", "Échanges"), new Page("guildes-groupes", "Guildes et groupes"), new Page("coffres-boutique", "Coffres et boutique")},
            {new Page("montures-cosmetiques", "Montures et apparences"), new Page("succes-titres", "Succès et titres")},
            {new Page("catalogue-competences", "Catalogue compétences"), new Page("catalogue-armes", "Catalogue armes"), new Page("commandes-aide", "Commandes")}};

    private static Page selected = PAGES[0][0];
    private int listScroll;
    private int textScroll;
    private List<Line> lines = List.of();
    private Page loaded;
    private int wrapWidth = -1;
    private final List<Object[]> wrapped = new ArrayList<>();
    private int totalHeight;
    private boolean animated = true, playing = true;
    private int sceneTick;
    private float zoom = 1;
    private final com.mmorpg.client.wiki.WikiScene scene = new com.mmorpg.client.wiki.WikiScene();
    @Override public void tick() { super.tick(); if(animated && playing) sceneTick = Math.min(359, sceneTick + 1); }


    public WikiScreen() {
        super(Tab.WIKI);
    }

    public WikiScreen(String page) {
        this();
        for (var group : PAGES) for (var candidate : group) if(candidate.file.equals(page)) selected = candidate;
    }

    /** Démonstration figée à un instant donné (captures de contrôle). */
    public WikiScreen(String page, int tick) { this(page); load(selected); sceneTick = tick; playing = false; }

    /** Identifiants de toutes les pages, dans l'ordre de la liste. */
    public static java.util.List<String> pageIds() { var out = new ArrayList<String>(); for (var group : PAGES) for (var p : group) out.add(p.file); return out; }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        int lx = left + 8;
        if (x < lx + 130) listScroll = Math.max(0, Math.min(maxListScroll(), listScroll - (int) Math.signum(sy) * 2));
        else if (animated) zoom = Math.clamp(zoom + (float)sy * .1f, .65f, 1.5f);
        else textScroll = Math.max(0, textScroll - (int) Math.signum(sy) * 24);
        return true;
    }

    /** Hauteur de la liste moins la place visible, en crans de 8 px : la molette s'arrete sur la derniere page. */
    private int maxListScroll() {
        int listH = 0;
        for (Page[] pages : PAGES) listH += 13 + pages.length * 18 + 4;
        return Math.max(0, (listH - (ph - 54 - 10 - 18) + 7) / 8);
    }

    private static String inline(String s) {
        return s.replaceAll("\\[([^\\]]*)\\]\\([^)]*\\)", "$1").replace("`", "").replace("**", "").trim();
    }

    @Override public void removed() { scene.release(); super.removed(); }

    private void load(Page p) {
        loaded = p;
        textScroll = 0; sceneTick = 0; playing = true;
        wrapWidth = -1;
        List<Line> out = new ArrayList<>();
        try {
            var res = Minecraft.getInstance().getResourceManager().getResource(Identifier.parse("mmorpg:wiki/" + p.file + ".md"));
            if (res.isEmpty()) {
                out.add(new Line('t', "Page introuvable."));
            } else {
                String text;
                try (var in = res.get().open()) {                       // flux ferme a chaque page
                    text = new String(in.readAllBytes(), StandardCharsets.UTF_8);
                }
                boolean header = true;
                for (String raw : text.split("\\R")) {
                    String l = raw.strip();
                    if (l.isEmpty() || l.startsWith("[Accueil")) {
                        header = true;
                        continue;
                    }
                    if (l.startsWith("# ")) out.add(new Line('1', inline(l.substring(2))));
                    else if (l.startsWith("## ")) out.add(new Line('2', inline(l.substring(3))));
                    else if (l.startsWith("### ")) out.add(new Line('2', inline(l.substring(4))));
                    else if (l.startsWith("- ") || l.startsWith("* ")) out.add(new Line('b', "• " + inline(l.substring(2))));
                    else if (l.startsWith("|")) {
                        if (l.replace("|", "").replace("-", "").replace(":", "").isBlank()) continue;
                        String[] cells = l.substring(1).split("\\|");
                        StringBuilder sb = new StringBuilder();
                        for (String c : cells) sb.append(sb.isEmpty() ? "" : "  ·  ").append(inline(c));
                        out.add(new Line(header ? 'h' : 'r', sb.toString()));
                        header = false;
                        continue;
                    } else out.add(new Line('t', inline(l)));
                    header = true;
                }
            }
        } catch (Exception e) {
            out.add(new Line('t', "Lecture impossible : " + e.getMessage()));
        }
        lines = out;
    }

    private void layout(int width) {
        wrapWidth = width;
        wrapped.clear();
        int y = 0;
        for (Line l : lines) {
            int color = switch (l.kind) {
                case '1' -> Ui.GOLD_LIGHT;
                case '2' -> Ui.GOLD;
                case 'h' -> Ui.BLUE;
                case 'b', 'r' -> Ui.TEXT;
                default -> Ui.MUTED;
            };
            if (l.kind == '2' || l.kind == '1') y += 4;
            for (FormattedCharSequence s : font.split(FormattedText.of(l.text), width - (l.kind == 'b' ? 8 : 0))) {
                wrapped.add(new Object[]{s, y, color, l.kind == 'b' ? 8 : 0});
                y += 10;
            }
            y += l.kind == '1' || l.kind == '2' ? 4 : 2;
        }
        totalHeight = y;
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        int x0 = left + 8, y0 = contentTop, lw = 150, dh = top + ph - 8 - y0;
        Ui.inset(g, x0, y0, lw, dh);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, "WIKI D'AELORIA");
        listScroll = Math.min(listScroll, maxListScroll());              // fenetre agrandie : la liste ne reste pas decalee
        int ly = y0 + 20 - listScroll * 8;
        g.enableScissor(x0 + 1, y0 + 17, x0 + lw - 1, y0 + dh - 2);
        for (int c = 0; c < CATEGORIES.length; c++) {
            Ui.diamond(g, x0 + 9, ly + 5, 2, COLORS[c]);
            g.text(font, CATEGORIES[c].toUpperCase(java.util.Locale.ROOT), x0 + 15, ly + 1, COLORS[c], false);
            ly += 13;
            for (Page p : PAGES[c]) {
                boolean sel = p == selected, hov = hovered(x0 + 3, ly, lw - 6, 16);
                if (sel || hov) Ui.rounded(g, x0 + 3, ly, lw - 6, 16, 5, sel ? 0xD0382550 : 0x902C1F42);
                if (sel) g.fill(x0 + 3, ly + 3, x0 + 5, ly + 13, COLORS[c]);
                g.text(font, Ui.fit(p.title, lw - 22), x0 + 12, ly + 4, sel ? Ui.GOLD_LIGHT : 0xFFD8CFE8, false);
                if (ly >= y0 + 16 && ly + 16 <= y0 + dh) click(x0 + 3, ly, lw - 6, 16, () -> selected = p);
                ly += 17;
            }
            ly += 5;
        }
        g.disableScissor();

        int dx = x0 + lw + 6, dw = left + pw - 8 - dx;
        Ui.inset(g, dx, y0, dw, dh);
        if (loaded != selected) load(selected);
        var story = com.mmorpg.client.wiki.WikiStories.ALL.get(selected.file);
        {
            int tx = dx + 6;
            if (story != null) {
                int w1 = Ui.tabPill(g, tx, y0 + 6, "Démonstration 3D", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.ENDER_EYE), animated, mouseX, mouseY);
                click(tx, y0 + 6, w1, 16, () -> animated = true);
                tx += w1 + 4;
            } else animated = false;
            final int tx2 = tx;
            int w2 = Ui.tabPill(g, tx, y0 + 6, "Fiche détaillée", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BOOK), !animated, mouseX, mouseY);
            click(tx2, y0 + 6, w2, 16, () -> animated = false);
            tx += w2 + 8;
            String t = selected.title;
            if (dx + dw - 10 - font.width(t) > tx) g.text(font, t, dx + dw - 10 - font.width(t), y0 + 10, Ui.GOLD_LIGHT, false);
        }
        if (animated && story != null) { renderScene(g, story, dx, y0 + 29, dw, dh - 29); return; }
        y0 += 29; dh -= 29;
        int tw = dw - 24;
        if (wrapWidth != tw) layout(tw);
        int view = dh - 12;
        textScroll = Math.max(0, Math.min(textScroll, Math.max(0, totalHeight - view)));
        g.enableScissor(dx + 1, y0 + 1, dx + dw - 1, y0 + dh - 1);
        for (Object[] w : wrapped) {
            int y = y0 + 6 + (int) w[1] - textScroll;
            if (y < y0 - 10 || y > y0 + dh) continue;
            if ((int) w[2] == Ui.GOLD_LIGHT) Ui.diamond(g, dx + 10, y + 4, 2, Ui.GOLD);
            if ((int) w[2] == Ui.GOLD_LIGHT || (int) w[2] == Ui.GOLD) g.fill(dx + 8, y + 10, dx + dw - 14, y + 11, 0x40D4AF37);
            g.text(font, (FormattedCharSequence) w[0], dx + 8 + (int) w[3], y, (int) w[2], false);
        }
        g.disableScissor();
        if (totalHeight > view) {
            int barH = Math.max(14, dh * view / totalHeight);
            int by = y0 + (dh - barH) * textScroll / Math.max(1, totalHeight - view);
            Ui.rounded(g, dx + dw - 6, y0 + 2, 3, dh - 4, 1, 0x60100B20);
            Ui.rounded(g, dx + dw - 6, by + 2, 3, barH - 4, 1, Ui.GOLD);
        }
    }
    private void renderScene(GuiGraphicsExtractor g, com.mmorpg.client.wiki.WikiStories.Story story, int x, int y, int w, int h) {
        int step = Math.min(2, sceneTick / 120);
        var titles = com.mmorpg.client.wiki.WikiStories.TITLES.get(selected.file);
        // Suivi des 3 étapes (cliquable) : icône de l'objet, numéro et titre ; l'étape en cours est en or.
        int cw = (w - 24) / 3;
        for (int i = 0; i < 3; i++) {
            int cx = x + 6 + i * (cw + 6), cy = y + 2, target = i;
            Ui.rounded(g, cx, cy, cw, 22, 6, i == step ? 0xD0382550 : hovered(cx, cy, cw, 22) ? 0xA02C1F42 : 0x70201832);
            Ui.roundedOutline(g, cx, cy, cw, 22, 6, i == step ? Ui.GOLD : i < step ? Ui.GREEN : 0x705A5070);
            var it = com.mmorpg.crafting.ForgeRecipes.resolveItem(story.items()[i]);
            if (it != net.minecraft.world.item.Items.AIR) g.item(new net.minecraft.world.item.ItemStack(it), cx + 3, cy + 3);
            String ttl = (i < step ? "✔ " : (i + 1) + ". ") + (titles != null ? titles[i] : "");
            if (font.width(ttl) > cw - 24) ttl = font.plainSubstrByWidth(ttl, cw - 24 - font.width("…")) + "…";
            g.text(font, ttl, cx + 22, cy + 7, i == step ? Ui.GOLD_LIGHT : i < step ? Ui.GREEN : Ui.MUTED, false);
            click(cx, cy, cw, 22, () -> { sceneTick = target * 120; playing = false; });
        }
        // Explication de l'étape sous la scène, hauteur ajustée au texte.
        var text = font.split(net.minecraft.network.chat.Component.literal(story.steps()[step]), w-30);
        int lines = Math.min(4, text.size()), capH = 22 + lines * 10;
        int sy = y + 28, sceneH = Math.max(55, h - 28 - capH - 4 - 26);
        float[] spin = spinZone("wiki", x + 4, sy, w - 8, sceneH);
        scene.draw(g, selected.file, story, step, (sceneTick % 120) / 120f, (float)Math.toDegrees(spin[0]), (float)Math.toDegrees(spin[1]), zoom, x + 4, sy, w - 8, sceneH);

        int captionY = sy + sceneH + 2;
        Ui.rounded(g, x + 6, captionY, w - 12, capH, 6, 0xA0120C1E);
        Ui.roundedOutline(g, x + 6, captionY, w - 12, capH, 6, 0x887D659D);
        g.text(font,"ÉTAPE " + (step + 1) + " / 3" + (titles != null ? " · " + titles[step] : ""),x+14,captionY+6,Ui.GOLD_LIGHT,false);
        String hint = "Glisser : tourner · Molette : zoom"; if (font.width(hint) < w - 30 - font.width("ÉTAPE 3 / 3 · " + (titles != null ? titles[step] : "")) - 10) g.text(font, hint, x + w - 14 - font.width(hint), captionY + 6, Ui.MUTED, false);
        for(int i=0;i<lines;i++) g.text(font,text.get(i),x+14,captionY+19+i*10,Ui.TEXT,false);
        int by=y+h-24, bw=(w-30)/4;
        goldButton(g,x+6,by,bw,19,"◀ Étape",step>0,0xFF4A3A6A,()->{sceneTick=(step-1)*120;playing=false;});
        goldButton(g,x+12+bw,by,bw,19,playing?"Pause":"Lecture",true,()->{if(sceneTick>=359)sceneTick=0;playing=!playing;});
        goldButton(g,x+18+bw*2,by,bw,19,"Rejouer",true,0xFF4A3A6A,()->{sceneTick=0;playing=true;});
        goldButton(g,x+24+bw*3,by,bw,19,"Étape ▶",step<2,0xFF4A3A6A,()->{sceneTick=(step+1)*120;playing=false;});
    }

}
