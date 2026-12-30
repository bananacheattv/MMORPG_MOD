package com.mmorpg.client.screen;

import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Carte du donjon vue du dessus : salles découvertes, épreuves réussies ou non, position du joueur, chrono et morts de l'expédition. */
public final class DungeonMapScreen extends MmoScreen {
    private static final int BOSS = 0xFFB04A3A, TREASURE = 0xFFC9A038, ENTRY = 0xFF3F8A5A, ROOM = 0xFF5C5478, LOWER = 0xFF3A4668, UNKNOWN = 0xFF29243A;
    private final CompoundTag data;
    private final long openedAt = System.currentTimeMillis();

    public DungeonMapScreen(CompoundTag data) {
        super("Carte du donjon");
        this.data = data;
    }

    @Override
    protected int panelWidth() {
        return Math.min(width - 12, 460);
    }

    @Override
    protected int panelHeight() {
        return Math.min(height - 12, 250);
    }

    private static int[] ints(CompoundTag t, String key, int n) {
        int[] a = t.getIntArray(key).orElse(new int[n]);
        return a.length < n ? new int[n] : a;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        Ui.panel(g, left, top, pw, ph);
        Ui.title(g, left + pw / 2, top + 8, data.getStringOr("title", "Donjon").toUpperCase(java.util.Locale.ROOT), Ui.GOLD_LIGHT);
        int secs = data.getIntOr("secs", 0) + (data.getBooleanOr("done", false) ? 0 : (int) ((System.currentTimeMillis() - openedAt) / 1000));
        int deaths = data.getIntOr("deaths", 0);
        var rooms = data.getListOrEmpty("rooms");
        var trials = data.getListOrEmpty("trials");
        int won = 0;
        for (int i = 0; i < trials.size(); i++) if (trials.getCompoundOrEmpty(i).getBooleanOr("done", false)) won++;
        g.text(Ui.font(), "⏱ " + secs / 60 + ":" + (secs % 60 < 10 ? "0" : "") + secs % 60 + "   ☠ " + deaths + (deaths == 0 ? " (coffre bonus possible)" : "") + "   Épreuves " + won + " / " + trials.size(),
                left + 12, top + 24, 0xFF000000 | Ui.MUTED, true);
        int bx = left + 8, by = top + 38, bw = pw - 16, bh = ph - 58;
        Ui.inset(g, bx, by, bw, bh);
        if (rooms.isEmpty()) return;
        // le donjon avance vers +z : on le couche, l'entree a gauche
        int x0 = Integer.MAX_VALUE, z0 = Integer.MAX_VALUE, x1 = Integer.MIN_VALUE, z1 = Integer.MIN_VALUE;
        for (int i = 0; i < rooms.size(); i++) {
            int[] b = ints(rooms.getCompoundOrEmpty(i), "b", 6);
            x0 = Math.min(x0, b[0]); x1 = Math.max(x1, b[3]); z0 = Math.min(z0, b[2]); z1 = Math.max(z1, b[5]);
        }
        double k = Math.min((bw - 12) / (double) (z1 - z0 + 1), (bh - 12) / (double) (x1 - x0 + 1));
        double ox = bx + (bw - (z1 - z0 + 1) * k) / 2, oy = by + (bh - (x1 - x0 + 1) * k) / 2;
        int seen = data.getIntOr("seen", 0), at = data.getIntOr("at", -1);
        int[] me = ints(data, "pos", 4);
        String hover = null;
        for (int pass = 0; pass < 2; pass++) for (int i = 0; i < rooms.size(); i++) {
            CompoundTag r = rooms.getCompoundOrEmpty(i);
            int[] b = ints(r, "b", 6);
            boolean low = b[1] < -4;
            if (low != (pass == 0)) continue;                                              // les salles basses d'abord, dessous
            boolean known = (seen >> i & 1) == 1 || i == at;
            int px = (int) (ox + (b[2] - z0) * k), py = (int) (oy + (b[0] - x0) * k), w = Math.max(4, (int) ((b[5] - b[2] + 1) * k)), h = Math.max(4, (int) ((b[3] - b[0] + 1) * k));
            int color = !known ? UNKNOWN : switch (r.getStringOr("k", "")) {
                case "boss" -> BOSS;
                case "tresor" -> TREASURE;
                case "entree" -> ENTRY;
                default -> low ? LOWER : ROOM;
            };
            Ui.rounded(g, px, py, w, h, 3, color);
            Ui.border(g, px, py, w, h, i == at ? 0xFF000000 | Ui.GOLD_LIGHT : 0xFF15101F);
            if (mx >= px && mx < px + w && my >= py && my < py + h) hover = known ? r.getStringOr("n", "") + (low ? " (en dessous)" : b[1] > 5 ? " (à l'étage)" : "") : "Salle inconnue";
        }
        for (int i = 0; i < trials.size(); i++) {
            CompoundTag t = trials.getCompoundOrEmpty(i);
            int[] p = ints(t, "p", 3);
            boolean done = t.getBooleanOr("done", false);
            int px = (int) (ox + (p[2] - z0) * k), py = (int) (oy + (p[0] - x0) * k);
            g.fill(px - 3, py - 3, px + 4, py + 4, 0xFF15101F);
            g.fill(px - 2, py - 2, px + 3, py + 3, 0xFF000000 | (done ? Ui.GREEN : 0xE0A040));
            if (Math.abs(mx - px) <= 4 && Math.abs(my - py) <= 4) hover = t.getStringOr("t", "Épreuve") + (done ? " : réussie" : " : à réussir");
        }
        int px = (int) (ox + (me[2] - z0) * k), py = (int) (oy + (me[0] - x0) * k);
        if (System.currentTimeMillis() / 300 % 2 == 0) Ui.border(g, px - 4, py - 4, 9, 9, 0xFFFFFFFF);
        g.fill(px - 2, py - 2, px + 3, py + 3, 0xFFFFFFFF);
        int ly = top + ph - 15, lx = left + 12;
        for (Object[] l : new Object[][]{{0xFFFFFFFF, "Vous"}, {0xFFE0A040, "Épreuve"}, {0xFF000000 | Ui.GREEN, "Réussie"}, {BOSS, "Boss"}, {TREASURE, "Trésor"}, {LOWER, "Sous-sol"}}) {
            g.fill(lx, ly + 1, lx + 6, ly + 7, (int) l[0]);
            g.text(Ui.font(), (String) l[1], lx + 9, ly, 0xFF000000 | Ui.MUTED, true);
            lx += 18 + Ui.font().width((String) l[1]);
        }
        if (hover != null) g.setComponentTooltipForNextFrame(Ui.font(), List.of(Component.literal(hover)), mx, my);
    }
}
