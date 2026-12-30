package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.progress.Progress;
import com.mmorpg.rpg.LevelSystem;
import com.mmorpg.rpg.PlayerData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;

/** Arbre de talents secondaire et prestige. */
public class TalentsScreen extends MenuScreen {
    public TalentsScreen() {
        super(Tab.TALENTS);
    }

    private static void send(String action, String id) {
        CompoundTag t = new CompoundTag();
        t.putString("action", action);
        t.putString("id", id);
        ClientNet.send(new Payloads.SocialAction("progress", t));
    }

    private boolean confirmPrestige;
    private boolean specTab;

    /** Vitrine : ouvre l'onglet Specialite. */
    public static boolean previewSpec;

    private void renderSpec(GuiGraphicsExtractor g, int mx, int my, int x0, int y0, int bottom) {
        PlayerData d = ClientData.DATA;
        int w = pw - 16;
        Ui.inset(g, x0, y0, w, 64);
        Ui.header(g, x0 + 5, y0 + 6, w - 10, "CONVERSION D'EXPÉRIENCE");
        g.text(font, Ui.fit("Part de l'XP gagnée convertie en XP de spécialité (au lieu de l'XP joueur)", w - 20), x0 + 8, y0 + 20, 0xFFA89EBE, false);
        int by = y0 + 33;
        for (int v = 0; v <= 50; v += 10) {
            final int val = v;
            boolean cur = d.specPct / 10 * 10 == v;
            int bx = x0 + 8 + (v / 10) * 50;
            boolean hov = hovered(bx, by, 46, 16);
            Ui.rounded(g, bx, by, 46, 16, 5, cur ? 0xD0382550 : hov ? 0xB0302040 : 0x80201832);
            Ui.roundedOutline(g, bx, by, 46, 16, 5, cur ? Ui.GOLD : 0x887D659D);
            g.centeredText(font, net.minecraft.network.chat.Component.literal(v + " %"), bx + 23, by + 4, cur ? Ui.GOLD_LIGHT : Ui.TEXT);
            if (!cur) click(bx, by, 46, 16, () -> {
                CompoundTag t = new CompoundTag();
                t.putString("action", "specpct");
                t.putInt("value", val);
                ClientNet.send(new Payloads.SocialAction("progress", t));
            });
        }
        g.text(font, Ui.fit("Actuel : " + d.specPct + " %" + (d.level >= LevelSystem.MAX_LEVEL ? " · niveau max : 100 % en spécialité" : ""), w - 320), x0 + 312, by + 4, Ui.GOLD_LIGHT, false);
        int gy = y0 + 70;
        Ui.inset(g, x0, gy, w, bottom - gy);
        Ui.header(g, x0 + 5, gy + 6, w - 10, "SPÉCIALITÉ  ·  " + Ui.gold(d.specXp) + " XP disponibles");
        int colW = (w - 20) / 2, ry0 = gy + 19;
        for (int i = 0; i < Progress.SPEC_STATS.size(); i++) {
            Progress.SpecStat t = Progress.SPEC_STATS.get(i);
            int cx = x0 + 6 + (i % 2) * (colW + 8), ry = ry0 + (i / 2) * 27;
            if (ry + 25 > bottom - 24) break;
            int rank = d.spec.getOrDefault(t.id(), 0);
            boolean can = rank < Progress.MAX_SPEC_RANK && d.specXp >= Progress.specCost(rank);
            boolean hov = hovered(cx, ry, colW, 25);
            Ui.rounded(g, cx, ry, colW, 25, 5, rank > 0 ? 0x60382550 : 0x70201832);
            Ui.roundedOutline(g, cx, ry, colW, 25, 5, hov && can ? Ui.GOLD : rank > 0 ? 0xB0A080D0 : 0x705A5070);
            g.text(font, Ui.fit(t.name(), colW - 80), cx + 6, ry + 3, Ui.TEXT, false);
            for (int p = 0; p < Progress.MAX_SPEC_RANK && p < 10; p++) Ui.diamond(g, cx + 8 + p * 6, ry + 17, 2, p < rank ? Ui.GOLD : 0xFF3A3448);
            g.text(font, Ui.fit(t.desc(), colW - 20 - Math.min(10, Progress.MAX_SPEC_RANK) * 6), cx + 14 + Math.min(10, Progress.MAX_SPEC_RANK) * 6, ry + 14, 0xFF8A7FA0, false);
            String cost = rank < Progress.MAX_SPEC_RANK ? Ui.gold(Progress.specCost(rank)) + " XP" : "Max";
            g.text(font, cost, cx + colW - 6 - font.width(cost), ry + 3, can ? Ui.GREEN : 0xFF8D829E, false);
            final String id = t.id();
            if (can) click(cx, ry, colW, 25, () -> {
                CompoundTag m = new CompoundTag();
                m.putString("action", "spec");
                m.putString("id", id);
                ClientNet.send(new Payloads.SocialAction("progress", m));
            });
        }
        goldButton(g, x0 + 6, bottom - 22, 180, 16, "Réinitialiser (20 % perdus)", !d.spec.isEmpty(), 0xFF6A3040, () -> send("specreset", ""));
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; specTab = previewSpec; }
        PlayerData d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        int free = Progress.talentPointsFree(d);
        // onglets + compteur
        int tx = x0;
        int w1 = Ui.tabPill(g, tx, y0, "Talents", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.NETHER_STAR), !specTab, mouseX, mouseY);
        click(tx, y0, w1, 16, () -> specTab = false);
        tx += w1 + 4;
        int w2 = Ui.tabPill(g, tx, y0, "Spécialité", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.ENCHANTED_BOOK), specTab, mouseX, mouseY);
        final int tx2 = tx;
        click(tx2, y0, w2, 16, () -> specTab = true);
        String pts = specTab ? "XP de spécialité : " + Ui.gold(d.specXp) : "Points libres : " + free + " / " + Progress.talentPointsTotal(d);
        int ptw = font.width(pts) + 14;
        boolean hi = specTab ? d.specXp > 0 : free > 0;
        Ui.rounded(g, x0 + pw - 16 - ptw, y0, ptw, 16, 5, hi ? 0x60402A10 : 0x80201832);
        Ui.roundedOutline(g, x0 + pw - 16 - ptw, y0, ptw, 16, 5, hi ? Ui.GOLD : 0xFF4A4060);
        g.text(font, pts, x0 + pw - 9 - ptw, y0 + 4, hi ? Ui.GOLD_LIGHT : Ui.MUTED, false);
        y0 += 22;
        if (specTab) {
            renderSpec(g, mx, my, x0, y0, bottom);
            return;
        }
        String[] branches = {"Combat", "Survie", "Maîtrise"};
        int[] bcol = {0xFFE0705A, 0xFF6ACB7A, 0xFF7AA8F0};
        net.minecraft.world.item.Item[] bicon = {net.minecraft.world.item.Items.IRON_SWORD, net.minecraft.world.item.Items.GOLDEN_APPLE, net.minecraft.world.item.Items.BLAZE_POWDER};
        String[] titres = {"Combat", "Survie", "Maîtrise"};
        int prestigeH = 52;
        int leftW = Math.min(160, (pw - 16) * 2 / 5), gap = 6, rx = x0 + leftW + gap, rw = pw - 16 - leftW - gap;
        int panelH = bottom - y0 - prestigeH - 6;
        // panneau gauche : synergies
        Ui.inset(g, x0, y0, leftW, panelH);
        Ui.header(g, x0 + 5, y0 + 6, leftW - 10, "SYNERGIES");
        g.text(font, "Rang 3 requis", x0 + 8, y0 + 18, 0xFF8A7FA0, false);
        int cy = y0 + 31;
        net.minecraft.network.chat.Component tip = null;
        for (Progress.Combo c : Progress.COMBOS) {
            if (cy + 12 > y0 + panelH - 24) break;
            boolean on = Progress.comboActive(d, c);
            boolean hov = hovered(x0 + 3, cy - 2, leftW - 6, 12);
            if (on || hov) Ui.rounded(g, x0 + 3, cy - 2, leftW - 6, 12, 4, on ? 0x60402A10 : 0x902C1F42);
            Ui.diamond(g, x0 + 10, cy + 3, 3, on ? Ui.GOLD : 0xFF3A3448);
            g.text(font, Ui.fit(c.name(), leftW - 24), x0 + 18, cy, on ? Ui.GOLD_LIGHT : 0xFFA89EBE, false);
            if (hov) {
                StringBuilder sb = new StringBuilder(c.name() + " — " + c.desc() + "\nRang " + c.minRank() + " requis : ");
                for (int i = 0; i < c.talents().length; i++) sb.append(i > 0 ? " + " : "").append(Progress.talent(c.talents()[i]).name());
                tip = net.minecraft.network.chat.Component.literal(sb.toString());
            }
            cy += 13;
        }
        goldButton(g, x0 + 5, y0 + panelH - 22, leftW - 10, 17, "Réinitialiser · " + Ui.gold(Progress.respecCost(d)) + " or", !d.talents.isEmpty() && d.gold >= Progress.respecCost(d), 0xFF6A3040, () -> send("respec", ""));
        // panneau droit : talents par branche
        Ui.inset(g, rx, y0, rw, panelH);
        int bh = (panelH - 8) / 3;
        for (int b = 0; b < 3; b++) {
            int ry = y0 + 4 + b * bh;
            Ui.rounded(g, rx + 4, ry, rw - 8, bh - 4, 6, Ui.withAlpha(bcol[b], 0x14));
            Ui.smallItem(g, new net.minecraft.world.item.ItemStack(bicon[b]), rx + 9, ry + 4, 11);
            g.text(font, titres[b], rx + 24, ry + 5, bcol[b], false);
            int spent = 0;
            for (Progress.Talent t : Progress.TALENTS) if (t.branch().equals(branches[b])) spent += d.talents.getOrDefault(t.id(), 0);
            String sp = spent + " pts";
            g.text(font, sp, rx + rw - 12 - font.width(sp), ry + 5, Ui.withAlpha(bcol[b], 0xC0), false);
            int col = 0;
            int sz = Math.max(16, Math.min(28, bh - 28));
            for (Progress.Talent t : Progress.TALENTS) {
                if (!t.branch().equals(branches[b])) continue;
                int sx = rx + 10 + col++ * (sz + 14), sy = ry + 17;
                if (sx + sz > rx + rw - 6) break;
                int rank = d.talents.getOrDefault(t.id(), 0);
                boolean can = free > 0 && rank < Progress.MAX_TALENT_RANK;
                boolean hov = hovered(sx, sy, sz, sz);
                Ui.rounded(g, sx, sy, sz, sz, 6, rank > 0 ? Ui.withAlpha(bcol[b], 0x50) : 0xC0120C1E);
                Ui.roundedOutline(g, sx, sy, sz, sz, 6, hov && can ? Ui.GOLD : rank > 0 ? bcol[b] : 0xFF4A4060);
                Ui.scaledText(g, t.name().substring(0, 1), sx + sz / 2f, sy + sz / 2f - 5, 1.3f, rank > 0 ? 0xFFFFFFFF : 0xFF6A6080, true);
                for (int p = 0; p < Progress.MAX_TALENT_RANK; p++)
                    Ui.diamond(g, sx + sz / 2 - (Progress.MAX_TALENT_RANK - 1) * 3 + p * 6, sy + sz + 4, 2, p < rank ? bcol[b] : 0xFF3A3448);
                if (hov) {
                    StringBuilder sb = new StringBuilder(t.name() + " (" + rank + "/" + Progress.MAX_TALENT_RANK + ")\n" + t.desc() + " par rang");
                    for (Progress.Combo c : Progress.COMBOS)
                        if (java.util.Arrays.asList(c.talents()).contains(t.id())) sb.append("\nSynergie : ").append(c.name()).append(" (rang ").append(c.minRank()).append(")");
                    tip = net.minecraft.network.chat.Component.literal(sb.toString());
                }
                final String id = t.id();
                if (can) click(sx, sy, sz, sz, () -> send("talent", id));
            }
        }
        if (tip != null) g.setTooltipForNextFrame(font, tip, mx, my);
        // prestige
        int py = bottom - prestigeH;
        Ui.rounded(g, x0, py, pw - 16, prestigeH, 7, d.prestige > 0 ? 0x60204A2A : 0x60402A10);
        Ui.roundedOutline(g, x0, py, pw - 16, prestigeH, 7, d.prestige > 0 ? Ui.GREEN : Ui.withAlpha(Ui.GOLD, 0xA0));
        Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.DRAGON_EGG), x0 + 8, py + 12, 20);
        g.text(font, "PRESTIGE", x0 + 34, py + 6, Ui.GOLD_LIGHT, false);
        String msg = d.prestige > 0 ? "Prestige accompli : +10 % PV/ATQ/MAG/DEF, +10 à chaque attribut, Drake ascendant obtenu."
                : "Niveau 100, une seule fois : retour niveau 1 (équipement et or gardés) pour +10 % PV/ATQ/MAG/DEF, +10 attributs, 30 points de talent et le Drake ascendant.";
        Ui.wrap(g, msg, x0 + 34, py + 17, pw - 16 - 34 - (d.prestige == 0 ? 156 : 8), d.prestige > 0 ? Ui.GREEN : 0xFFA89EBE);
        if (d.prestige == 0) {
            boolean ok = d.level >= LevelSystem.MAX_LEVEL;
            if (!confirmPrestige) goldButton(g, x0 + pw - 16 - 148, py + 16, 140, 20, ok ? "Prestige" : "Niveau 100 requis", ok, () -> confirmPrestige = true);
            else goldButton(g, x0 + pw - 16 - 148, py + 16, 140, 20, "Confirmer (définitif)", ok, 0xFFA03A3A, () -> {
                confirmPrestige = false;
                send("prestige", "");
            });
        }
    }
}
