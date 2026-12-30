package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.QolClient;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.server.Qol;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/** Journal de jeu : statistiques detaillees du personnage. */
public class JournalScreen extends MenuScreen {
    public JournalScreen() {
        super(Tab.JOURNAL);
    }

    @Override
    protected void init() {
        super.init();
        QolClient.action("journal");
    }

    private long c(String k) {
        return ClientData.DATA.counters.getOrDefault(k, 0L);
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        var d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop, w = (pw - 24) / 2;
        long minutes = c(Qol.MINUTES);
        String[][] left = {
                {"Temps de jeu", minutes / 60 + " h " + minutes % 60 + " min"},
                {"Niveau", String.valueOf(d.level)},
                {"Monstres tués", String.valueOf(c("kills"))},
                {"Boss vaincus", String.valueOf(c("boss_kills"))},
                {"Donjons terminés", String.valueOf(c("dungeons"))},
                {"Quêtes terminées", String.valueOf(c("quests"))},
                {"Poissons pêchés", String.valueOf(c("fish_caught"))},
        };
        String[][] right = {
                {"Dégâts infligés", Ui.fmt(c(Qol.DEALT))},
                {"Dégâts subis", Ui.fmt(c(Qol.TAKEN))},
                {"Plus gros coup", Ui.fmt(c(Qol.BEST_HIT))},
                {"Morts", String.valueOf(c(Qol.DEATHS))},
                {"Or gagné", Ui.fmt(c("gold_earned"))},
                {"Victoires PvP", String.valueOf(c("pvp_wins"))},
                {"Éliminations PvP", String.valueOf(c("pvp_kills"))},
        };
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        int bottom = top + ph - 8;
        net.minecraft.world.item.Item[] li = {net.minecraft.world.item.Items.CLOCK, net.minecraft.world.item.Items.EXPERIENCE_BOTTLE, net.minecraft.world.item.Items.IRON_SWORD,
                net.minecraft.world.item.Items.WITHER_SKELETON_SKULL, net.minecraft.world.item.Items.IRON_DOOR, net.minecraft.world.item.Items.WRITABLE_BOOK, net.minecraft.world.item.Items.COD};
        net.minecraft.world.item.Item[] ri = {net.minecraft.world.item.Items.DIAMOND_SWORD, net.minecraft.world.item.Items.SHIELD, net.minecraft.world.item.Items.MACE,
                net.minecraft.world.item.Items.SKELETON_SKULL, net.minecraft.world.item.Items.GOLD_INGOT, net.minecraft.world.item.Items.GOLDEN_HELMET, net.minecraft.world.item.Items.CROSSBOW};
        int colW = (pw - 22) / 2;
        int rowH = 21;
        for (int side = 0; side < 2; side++) {
            int cx = x0 + side * (colW + 6);
            String[][] rows = side == 0 ? left : right;
            net.minecraft.world.item.Item[] icons = side == 0 ? li : ri;
            int h = 20 + rows.length * rowH + 4;
            Ui.inset(g, cx, y0, colW, h);
            Ui.header(g, cx + 5, y0 + 6, colW - 10, side == 0 ? "PROGRESSION" : "COMBAT");
            for (int i = 0; i < rows.length; i++) tile(g, cx + 4, y0 + 18 + i * rowH, colW - 8, rows[i], new net.minecraft.world.item.ItemStack(icons[i]));
        }
        int ky = y0 + 20 + left.length * rowH + 4 + 6;
        if (ky + 30 > bottom) return;
        Ui.inset(g, x0, ky, pw - 16, bottom - ky);
        Ui.header(g, x0 + 5, ky + 6, pw - 26, "TABLEAU DE CHASSE");
        int n = 0;
        var top6 = d.kills.entrySet().stream().sorted((p, q) -> q.getValue() - p.getValue()).limit(6).toList();
        if (top6.isEmpty()) g.text(font, "Aucun monstre vaincu pour l'instant.", x0 + 10, ky + 20, Ui.MUTED, false);
        int maxK = top6.isEmpty() ? 1 : Math.max(1, top6.get(0).getValue());
        int cw3 = (pw - 30) / 3;
        for (var e : top6) {
            int tx = x0 + 6 + (n % 3) * (cw3 + 3), ty = ky + 19 + (n / 3) * 20;
            if (ty + 18 > bottom) break;
            Ui.rounded(g, tx, ty, cw3, 18, 5, 0x70201832);
            String name = BestiaryScreen.displayName(e.getKey());
            String v = String.valueOf(e.getValue());
            g.text(font, Ui.fit(name, cw3 - 16 - font.width(v)), tx + 6, ty + 3, Ui.TEXT, false);
            g.text(font, v, tx + cw3 - 6 - font.width(v), ty + 3, Ui.GOLD_LIGHT, false);
            Ui.miniBar(g, tx + 6, ty + 13, cw3 - 12, e.getValue() / (float) maxK, 0xFFE05050);
            n++;
        }
    }

    private void tile(GuiGraphicsExtractor g, int x, int y, int w, String[] r, net.minecraft.world.item.ItemStack icon) {
        boolean hov = hovered(x, y, w, 19);
        Ui.rounded(g, x, y, w, 19, 5, hov ? 0xA02C1F42 : 0x70201832);
        Ui.smallItem(g, icon, x + 5, y + 3, 13);
        g.text(font, r[0], x + 23, y + 6, 0xFFA89EBE, false);
        g.text(font, r[1], x + w - 7 - font.width(r[1]), y + 6, Ui.GOLD_LIGHT, false);
    }
}
