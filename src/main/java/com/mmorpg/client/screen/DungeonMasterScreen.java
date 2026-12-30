package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** Dialogue avec le Maitre des donjons : liste des donjons, trois difficultes, entree dans son propre exemplaire. */
public class DungeonMasterScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected int designHeight() { return 300; }
    @Override protected String backdrop() { return "dungeon_crypt_cover"; }

    private static final String[] NAMES = {"Normal", "Héroïque", "Mythique"};
    private static final int[] ACCENT = {0xFF3A9A4A, 0xFFC08A2A, 0xFFB03A7A};
    private final int npc;
    private final String npcName;
    private final int playerLevel;
    private final List<CompoundTag> dungeons = new ArrayList<>();
    private String selected = "";
    /** Premier donjon visible (molette). */
    private int scroll;
    private int visible = 1;

    public DungeonMasterScreen(CompoundTag data) {
        super("Maître des donjons");
        this.npc = data.getIntOr("npc", -1);
        this.npcName = data.getStringOr("name", "Maître des donjons");
        this.playerLevel = data.getIntOr("playerLevel", 1);
        ListTag list = data.getListOrEmpty("dungeons");
        for (int i = 0; i < list.size(); i++) dungeons.add(list.getCompoundOrEmpty(i));
        // on propose d'abord le donjon le plus haut que le joueur peut tenter
        dungeons.sort(java.util.Comparator.comparingInt(d -> d.getIntOr("level", 1)));
        for (int i = 0; i < dungeons.size(); i++) if (i == 0 || playerLevel >= dungeons.get(i).getIntOr("level", 1)) {
            selected = dungeons.get(i).getStringOr("id", "");
            scroll = Math.max(0, i - 3);
        }
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        scroll = Math.clamp(scroll - (int) Math.signum(sy), 0, Math.max(0, dungeons.size() - visible));
        return true;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 32, npcName.toUpperCase(java.util.Locale.ROOT), "Votre donjon, rien que pour vous et votre groupe");
        String lvl = "Votre niveau : " + playerLevel;
        int lvw = font.width(lvl) + 12;
        Ui.rounded(g, left + pw - 10 - lvw, top + 9, lvw, 14, 5, 0xA0120C1E);
        Ui.roundedOutline(g, left + pw - 10 - lvw, top + 9, lvw, 14, 5, 0x887D659D);
        g.text(font, lvl, left + pw - 4 - lvw, top + 12, Ui.GOLD_LIGHT, false);
        int x0 = left + 8, y0 = top + 40, bottom = top + ph - 8;
        int lw = 170, rowH = 26;
        Ui.inset(g, x0, y0, lw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, "DONJONS  " + dungeons.size());
        int ly = y0 + 18;
        visible = Math.max(1, (bottom - 4 - ly) / rowH);
        scroll = Math.clamp(scroll, 0, Math.max(0, dungeons.size() - visible));
        for (int i = scroll; i < Math.min(dungeons.size(), scroll + visible); i++) {
            CompoundTag d = dungeons.get(i);
            String id = d.getStringOr("id", "");
            int ry = ly + (i - scroll) * rowH;
            int color = 0xFF000000 | d.getIntOr("color", 0xFFC868);
            boolean sel = id.equals(selected), hov = hovered(x0 + 3, ry, lw - 10, rowH - 3);
            boolean ok = playerLevel >= d.getIntOr("level", 1);
            Ui.rounded(g, x0 + 3, ry, lw - 10, rowH - 3, 5, sel ? 0xD0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (sel) Ui.roundedOutline(g, x0 + 3, ry, lw - 10, rowH - 3, 5, Ui.GOLD);
            g.fill(x0 + 4, ry + 4, x0 + 6, ry + rowH - 7, color);
            String lv = "Niv. " + d.getIntOr("level", 1);
            int lvw2 = font.width(lv) + 8;
            g.text(font, Ui.fit(d.getStringOr("label", "?"), lw - 24 - lvw2), x0 + 10, ry + 4, ok ? Ui.TEXT : 0xFFA89EBE, false);
            boolean anyResume = d.getBooleanOr("resume0", false) || d.getBooleanOr("resume1", false) || d.getBooleanOr("resume2", false);
            g.text(font, anyResume ? "Expédition en cours" : ok ? "Accessible" : "Verrouillé", x0 + 10, ry + 13, anyResume ? Ui.GOLD : ok ? 0xFF7CC08A : 0xFFB05050, false);
            Ui.rounded(g, x0 + lw - 12 - lvw2, ry + 6, lvw2, 11, 4, ok ? 0x603A8A4A : 0x60802A2A);
            g.text(font, lv, x0 + lw - 8 - lvw2, ry + 8, ok ? Ui.GREEN : 0xFFE07070, false);
            click(x0 + 3, ry, lw - 10, rowH - 3, () -> selected = id);
        }
        if (dungeons.size() > visible) {
            int track = visible * rowH - 3, bar = Math.max(12, track * visible / dungeons.size());
            int by = ly + (track - bar) * scroll / (dungeons.size() - visible);
            Ui.rounded(g, x0 + lw - 5, ly, 3, track, 1, 0x60100B20);
            Ui.rounded(g, x0 + lw - 5, by, 3, bar, 1, Ui.GOLD);
        }
        int dx = x0 + lw + 6;
        int dw = left + pw - 8 - dx;
        int dh = bottom - y0;
        Ui.inset(g, dx, y0, dw, dh);
        CompoundTag d = dungeons.stream().filter(e -> e.getStringOr("id", "").equals(selected)).findFirst().orElse(null);
        if (d == null) return;
        int color = 0xFF000000 | d.getIntOr("color", 0xFFC868);
        Ui.rounded(g, dx + 3, y0 + 3, dw - 6, 34, 7, Ui.withAlpha(color, 0x22));
        g.fill(dx + 10, y0 + 37, dx + dw - 10, y0 + 38, Ui.withAlpha(color, 0x80));
        Ui.diamond(g, dx + 14, y0 + 15, 4, color);
        Ui.scaledText(g, Ui.fit(d.getStringOr("label", "?"), (int) ((dw - 40) / 1.3f)), dx + 24, y0 + 9, 1.3f, Ui.lighter(color, 0.3f), false);
        g.text(font, "Niveau conseillé " + d.getIntOr("level", 1), dx + 24, y0 + 24, Ui.MUTED, false);
        int ty = y0 + 44;
        int cardH = 38, gap = 4;
        int cardsTop = y0 + dh - 3 * (cardH + gap) - 2;
        ty += Ui.wrap(g, d.getStringOr("lore", ""), dx + 8, ty, dw - 16, 0xFFD8CFE8) + 4;
        if (ty + 24 < cardsTop) Ui.wrap(g, "Survolez une difficulté pour lire son parcours et ses dangers. Une reprise conserve votre expédition.", dx + 8, ty, dw - 16, 0xFF8A7FA0);
        Ui.header(g, dx + 6, cardsTop - 13, dw - 12, "DIFFICULTÉ");
        for (int diff = 0; diff < 3; diff++) {
            int cy = cardsTop + diff * (cardH + gap);
            int acc = ACCENT[diff];
            int need = d.getIntOr("need" + diff, 1);
            boolean ok = playerLevel >= need;
            boolean resume = d.getBooleanOr("resume" + diff, false);
            boolean hov = hovered(dx + 6, cy, dw - 12, cardH);
            Ui.rounded(g, dx + 6, cy, dw - 12, cardH, 6, hov ? Ui.withAlpha(acc, 0x40) : Ui.withAlpha(acc, 0x24));
            Ui.roundedOutline(g, dx + 6, cy, dw - 12, cardH, 6, Ui.withAlpha(Ui.lighter(acc, 0.3f), ok ? 0xD0 : 0x60));
            for (int s = 0; s <= diff; s++) Ui.diamond(g, dx + 16 + s * 9, cy + 9, 3, ok ? Ui.GOLD_LIGHT : 0xFF5A5070);
            g.text(font, NAMES[diff], dx + 20 + 3 * 9, cy + 5, ok ? Ui.lighter(acc, 0.5f) : 0xFF8A7FA0, false);
            String req = "Niv. " + need;
            g.text(font, req, dx + 26 + 3 * 9 + font.width(NAMES[diff]), cy + 5, ok ? Ui.MUTED : 0xFFE07070, false);
            String var = (diff > 0 ? "Groupe conseillé · " : "") + d.getStringOr("variant" + diff, "");
            int bw = Math.min(110, (dw - 24) / 3);
            g.text(font, Ui.fit(var, dw - 30 - bw), dx + 12, cy + 21, 0xFF8A7FA0, false);
            if (hov) g.setComponentTooltipForNextFrame(font, java.util.List.of(Component.literal(d.getStringOr("variant" + diff, "Dangers non disponibles"))), mx, my);
            int d2 = diff;
            String id = selected;
            goldButton(g, dx + dw - 12 - bw, cy + 9, bw, 20, ok ? (resume ? "Reprendre" : "Entrer") : "Niveau " + need, ok, resume ? 0xFF3A8A4A : Ui.GOLD, () -> {
                ClientNet.send(new Payloads.DungeonEnter(npc, id, d2));
                minecraft.gui.setScreen(null);
            });
        }
    }
}
