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

    private void renderSpec(GuiGraphicsExtractor g, int mx, int my, int x0, int y0) {
        PlayerData d = ClientData.DATA;
        Ui.header(g, x0, y0, pw - 16 - 190, "SPÉCIALITÉ — XP de spécialité : " + d.specXp);
        // part de l'XP deviee
        g.text(font, "Part de l'XP gagnée convertie en XP de spécialité (au lieu de l'XP joueur) :", x0 + 2, y0 + 18, Ui.TEXT, false);
        int by = y0 + 30;
        for (int v = 0; v <= 50; v += 10) {
            final int val = v;
            boolean cur = d.specPct / 10 * 10 == v;
            button(g, x0 + (v / 10) * 54, by, 50, 16, v + " %", !cur, 0xFF3A6A8A, () -> {
                CompoundTag t = new CompoundTag();
                t.putString("action", "specpct");
                t.putInt("value", val);
                ClientNet.send(new Payloads.SocialAction("progress", t));
            });
        }
        g.text(font, "Actuel : " + d.specPct + " %" + (d.level >= LevelSystem.MAX_LEVEL ? "  (niveau max : 100 % va en spécialité)" : ""), x0 + 2, by + 22, Ui.GOLD_LIGHT, false);
        int colW = (pw - 16 - 10) / 2, ry0 = by + 36;
        net.minecraft.network.chat.Component tip = null;
        for (int i = 0; i < Progress.SPEC_STATS.size(); i++) {
            Progress.SpecStat t = Progress.SPEC_STATS.get(i);
            int cx = x0 + (i % 2) * (colW + 10), ry = ry0 + (i / 2) * 26;
            int rank = d.spec.getOrDefault(t.id(), 0);
            boolean can = rank < Progress.MAX_SPEC_RANK && d.specXp >= Progress.specCost(rank);
            Ui.frame(g, cx, ry, colW, 24, Ui.GOLD, hovered(cx, ry, colW, 24) && can);
            g.text(font, font.plainSubstrByWidth(t.name() + " " + rank + "/" + Progress.MAX_SPEC_RANK, colW - 60), cx + 4, ry + 3, Ui.TEXT, false);
            g.text(font, font.plainSubstrByWidth(t.desc(), colW - 8), cx + 4, ry + 13, Ui.MUTED, false);
            if (rank < Progress.MAX_SPEC_RANK) {
                String cost = Progress.specCost(rank) + " XP";
                g.text(font, cost, cx + colW - 4 - font.width(cost), ry + 3, can ? Ui.GREEN : 0xFF8D829E, false);
            }
            final String id = t.id();
            if (can) click(cx, ry, colW, 24, () -> {
                CompoundTag m = new CompoundTag();
                m.putString("action", "spec");
                m.putString("id", id);
                ClientNet.send(new Payloads.SocialAction("progress", m));
            });
        }
        int ey = ry0 + ((Progress.SPEC_STATS.size() + 1) / 2) * 26 + 4;
        button(g, x0, ey, 170, 16, "Réinitialiser (20 % perdus)", !d.spec.isEmpty(), 0xFF6A3A2A, () -> send("specreset", ""));
    }


    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        PlayerData d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop;
        int tx = x0 + pw - 16 - 184;
        button(g, tx, y0 - 3, 90, 13, "Talents", specTab, 0xFF7A5A10, () -> specTab = false);
        button(g, tx + 94, y0 - 3, 90, 13, "Spécialité", !specTab, 0xFF7A5A10, () -> specTab = true);
        if (specTab) {
            renderSpec(g, mx, my, x0, y0);
            return;
        }
        int free = Progress.talentPointsFree(d);
        Ui.header(g, x0, y0, pw - 16 - 190, "TALENTS — points libres : " + free + " / " + Progress.talentPointsTotal(d) + "");
        String[] branches = {"Combat", "Survie", "Maîtrise"};
        int[] bcol = {0xFFE0705A, 0xFF6ACB7A, 0xFF7AA8F0};
        String[] titres = {"Talents de Combat", "Talents de Survie", "Talents de Maîtrise"};
        int leftW = Math.min(150, (pw - 16) * 2 / 5), gap = 8, rx = x0 + leftW + gap, rw = pw - 16 - leftW - gap;
        int top = y0 + 18, panelH = 3 * 46 + 4;
        // panneau gauche : synergies
        Ui.frame(g, x0, top, leftW, panelH, Ui.GOLD, false);
        g.text(font, "Synergies (rang 3 requis)", x0 + 6, top + 4, Ui.GOLD_LIGHT, true);
        int cy = top + 16;
        net.minecraft.network.chat.Component tip = null;
        for (Progress.Combo c : Progress.COMBOS) {
            boolean on = Progress.comboActive(d, c);
            Ui.diamond(g, x0 + 9, cy + 5, 3, on ? Ui.GOLD : 0xFF3A3030);
            g.text(font, font.plainSubstrByWidth(c.name(), leftW - 20), x0 + 16, cy, on ? Ui.GOLD_LIGHT : Ui.MUTED, false);
            if (hovered(x0, cy - 1, leftW, 12)) {
                StringBuilder sb = new StringBuilder(c.name() + " — " + c.desc() + "\nRang " + c.minRank() + " requis : ");
                for (int i = 0; i < c.talents().length; i++) sb.append(i > 0 ? " + " : "").append(Progress.talent(c.talents()[i]).name());
                tip = net.minecraft.network.chat.Component.literal(sb.toString());
            }
            cy += 12;
        }
        // panneau droit : talents par branche
        for (int b = 0; b < 3; b++) {
            int ry = top + b * 46;
            g.fill(rx, ry, rx + 2, ry + 9, bcol[b]);
            g.text(font, titres[b], rx + 6, ry, bcol[b], false);
            g.fill(rx, ry + 11, rx + rw, ry + 12, 0xFF2A2438);
            int col = 0;
            for (Progress.Talent t : Progress.TALENTS) {
                if (!t.branch().equals(branches[b])) continue;
                int sz = 24, sx = rx + col++ * (sz + 12), sy = ry + 15;
                int rank = d.talents.getOrDefault(t.id(), 0);
                boolean can = free > 0 && rank < Progress.MAX_TALENT_RANK;
                boolean hov = hovered(sx, sy, sz, sz);
                Ui.frame(g, sx, sy, sz, sz, rank > 0 ? bcol[b] : Ui.GOLD, hov && can);
                g.centeredText(font, net.minecraft.network.chat.Component.literal(t.name().substring(0, 1)), sx + sz / 2, sy + 10, rank > 0 ? bcol[b] : 0xFF5A5068);
                for (int p = 0; p < Progress.MAX_TALENT_RANK; p++)
                    Ui.diamond(g, sx + 3 + p * 5 + 1, sy + sz + 3, 1, p < rank ? bcol[b] : 0xFF3A3030);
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
        int by = top + panelH - 22;
        button(g, x0 + 4, by, leftW - 8, 16, "Réinitialiser (" + Progress.respecCost(d) + " or)", !d.talents.isEmpty() && d.gold >= Progress.respecCost(d), 0xFF6A3A2A, () -> send("respec", ""));
        // prestige
        int py = top + panelH + 6;
        Ui.header(g, x0, py, pw - 16, "PRESTIGE");
        String msg = d.prestige > 0 ? "Prestige accompli : +10 % PV/ATQ/MAG/DEF, +10 à chaque attribut, Drake ascendant obtenu."
                : "Niveau 100, une seule fois : retour niveau 1 (équipement et or gardés) pour +10 % PV/ATQ/MAG/DEF, +10 attributs, 30 points de talent et le Drake ascendant.";
        int h = Ui.wrap(g, msg, x0, py + 16, pw - 16 - 170, d.prestige > 0 ? Ui.GREEN : Ui.TEXT);
        if (d.prestige == 0) {
            boolean ok = d.level >= LevelSystem.MAX_LEVEL;
            if (!confirmPrestige) button(g, x0 + pw - 16 - 160, py + 16, 160, 18, "Prestige", ok, 0xFF7A5A10, () -> confirmPrestige = true);
            else button(g, x0 + pw - 16 - 160, py + 16, 160, 18, "CONFIRMER (définitif)", ok, 0xFF8A2A2A, () -> {
                confirmPrestige = false;
                send("prestige", "");
            });
        }
    }
}
