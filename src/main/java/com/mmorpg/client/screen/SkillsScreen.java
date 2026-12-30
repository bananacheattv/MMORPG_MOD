package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.Keys;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.rpg.PlayerData;
import com.mmorpg.rpg.Stat;
import com.mmorpg.skill.Skill;
import com.mmorpg.skill.Skills;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Arbre de competences : details, amelioration des rangs et assignation a la barre de raccourcis. */
public class SkillsScreen extends MenuScreen {
    @Override protected String backdrop() { return "skills_background"; }

    private static String selected;
    private int scroll;

    @Override public boolean mouseScrolled(double x, double y, double sx, double sy) {
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    public SkillsScreen() {
        super(Tab.COMPETENCES);
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        PlayerData d = ClientData.DATA;
        List<Skill> skills = Skills.forClass(d.playerClass);
        if (selected == null || Skills.get(selected) == null || Skills.get(selected).playerClass != d.playerClass) {
            selected = skills.isEmpty() ? null : skills.get(0).id;
        }
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        int listW = 178;
        int cc = d.playerClass.color | 0xFF000000;
        Ui.inset(g, x0, y0, listW, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, listW - 10, "COMPÉTENCES · " + d.playerClass.label.toUpperCase(java.util.Locale.ROOT));
        int rowH = 26, ly = y0 + 18;
        int visible = Math.max(1, (bottom - 22 - ly) / rowH);
        scroll = Math.min(scroll, Math.max(0, skills.size() - visible));
        if (skills.isEmpty()) Ui.wrap(g, "Choisissez une classe pour débloquer vos compétences.", x0 + 8, ly + 2, listW - 16, Ui.MUTED);
        for (int i = 0; i < Math.min(visible, skills.size() - scroll); i++) {
            Skill s = skills.get(i + scroll);
            int ry = ly + i * rowH;
            boolean unlocked = d.level >= s.unlockLevel;
            int rank = d.skillRank(s.id);
            boolean sel = s.id.equals(selected), hov = hovered(x0 + 3, ry, listW - 6, rowH - 3);
            Ui.rounded(g, x0 + 3, ry, listW - 6, rowH - 3, 5, sel ? 0xD0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (sel) Ui.roundedOutline(g, x0 + 3, ry, listW - 6, rowH - 3, 5, Ui.GOLD);
            int isz = rowH - 7;
            Ui.rounded(g, x0 + 6, ry + 2, isz + 2, isz + 2, 4, 0xC0120C1E);
            Ui.icon(g, Ui.skillIcon(s.id), x0 + 7, ry + 3, isz, 32, unlocked ? 0xFFFFFFFF : 0xFF505050);
            Ui.roundedOutline(g, x0 + 6, ry + 2, isz + 2, isz + 2, 4, s.ultimate ? 0xFFFF8040 : unlocked ? Ui.withAlpha(cc, 0xC0) : 0xFF3A3448);
            int nameX = x0 + isz + 13;
            g.text(font, Ui.fit(s.name, x0 + listW - 8 - nameX), nameX, ry + 3, unlocked ? Ui.TEXT : 0xFF8A7FA0, false);
            if (unlocked) {
                for (int p = 0; p < Skill.MAX_RANK; p++) Ui.diamond(g, nameX + 2 + p * 7, ry + 15, 2, p < rank ? Ui.GOLD : 0xFF3A3448);
                String tl = s.typeLabel();
                g.text(font, tl, x0 + listW - 8 - font.width(tl), ry + 12, s.ultimate ? 0xFFFF8040 : s.passive ? 0xFF80C0FF : 0xFF8A7FA0, false);
            } else g.text(font, "Niveau " + s.unlockLevel, nameX, ry + 12, 0xFFE07070, false);
            final String id = s.id;
            click(x0 + 3, ry, listW - 6, rowH - 3, () -> selected = id);
        }
        if (skills.size() > visible) {
            int py = bottom - 18;
            goldButton(g, x0 + 5, py, 22, 13, "<", scroll > 0, 0xFF4A3A6A, () -> scroll = Math.max(0, scroll - visible));
            g.centeredText(font, Component.literal((scroll + 1) + "-" + Math.min(skills.size(), scroll + visible) + " / " + skills.size()), x0 + listW / 2, py + 3, Ui.MUTED);
            goldButton(g, x0 + listW - 27, py, 22, 13, ">", scroll + visible < skills.size(), 0xFF4A3A6A, () -> scroll += visible);
        }

        // ------------------------------------------------ details
        int dx = x0 + listW + 6;
        int dw = left + pw - 8 - dx;
        int barH = 50;
        int dh = bottom - y0 - barH - 4;
        Ui.inset(g, dx, y0, dw, dh);
        Skill s = Skills.get(selected);
        if (s != null) {
            int rank = Math.max(1, d.skillRank(s.id));
            boolean unlocked = d.isSkillUnlocked(s);
            Ui.rounded(g, dx + 3, y0 + 3, dw - 6, 44, 7, Ui.withAlpha(cc, 0x22));
            Ui.rounded(g, dx + 7, y0 + 7, 36, 36, 6, 0xC0120C1E);
            Ui.icon(g, Ui.skillIcon(s.id), dx + 9, y0 + 9, 32, 32, unlocked ? 0xFFFFFFFF : 0xFF606060);
            Ui.roundedOutline(g, dx + 7, y0 + 7, 36, 36, 6, s.ultimate ? 0xFFFF8040 : cc);
            Ui.scaledText(g, Ui.fit(s.name, (int) ((dw - 60) / 1.25f)), dx + 50, y0 + 8, 1.25f, Ui.lighter(cc, 0.3f), false);
            int chx = dx + 50, chy = y0 + 25;
            chx += chip(g, chx, chy, s.typeLabel(), s.ultimate ? 0xFFFF8040 : s.passive ? 0xFF80C0FF : 0xFFB0A6C6) + 4;
            chx += chip(g, chx, chy, "Niv. " + s.unlockLevel, unlocked ? Ui.GREEN : 0xFFE07070) + 4;
            if (!s.passive) {
                chx += chip(g, chx, chy, "Mana " + s.manaCost, 0xFF6FA8FF) + 4;
                String cd = "Recharge " + Skill.sec(Math.round(s.cooldown * (1 - ClientData.stats.get(Stat.CDR) / 100f)));
                if (chx + font.width(cd) + 12 < dx + dw - 6) chip(g, chx, chy, cd, 0xFF7FD0F0);
            }
            int ty = y0 + 53;
            int by = y0 + dh - 24;
            int curRank = unlocked ? d.skillRank(s.id) : 0;
            g.text(font, "Rang", dx + 8, ty, Ui.MUTED, false);
            for (int p = 0; p < Skill.MAX_RANK; p++) {
                int px = dx + 36 + p * 16;
                Ui.rounded(g, px, ty - 1, 13, 9, 3, p < curRank ? Ui.GOLD : 0x80201832);
                Ui.roundedOutline(g, px, ty - 1, 13, 9, 3, p < curRank ? Ui.GOLD_LIGHT : 0xFF4A4060);
            }
            g.text(font, curRank + " / " + Skill.MAX_RANK, dx + 40 + Skill.MAX_RANK * 16, ty, Ui.GOLD_LIGHT, false);
            ty += 14;
            g.enableScissor(dx + 2, ty, dx + dw - 2, by - 3);
            ty += Ui.wrap(g, s.describe(rank), dx + 8, ty, dw - 16, 0xFFD8CFE8) + 4;
            if (unlocked && d.skillRank(s.id) < Skill.MAX_RANK) {
                String next = s.describe(rank + 1);
                int nh = Ui.wrapHeight(next, dw - 28) + 16;
                if (ty + nh <= by - 3) {
                    Ui.rounded(g, dx + 6, ty, dw - 12, nh, 5, 0x40306A3A);
                    Ui.roundedOutline(g, dx + 6, ty, dw - 12, nh, 5, 0x9060C070);
                    g.text(font, "Rang suivant", dx + 12, ty + 4, 0xFF80E080, false);
                    Ui.wrap(g, next, dx + 12, ty + 14, dw - 28, 0xFFA8D8A8);
                }
            }
            g.disableScissor();
            if (hovered(dx, y0 + 53, dw, by - y0 - 53) && unlocked && d.skillRank(s.id) < Skill.MAX_RANK) {
                tooltip(g, List.of(Component.literal("Rang suivant").withColor(0xFF80E080),
                        Component.literal(s.describe(rank + 1)).withColor(Ui.TEXT)));
            }
            String pts = "Points : " + ClientData.skillPoints;
            int ptw = font.width(pts) + 12;
            boolean has = ClientData.skillPoints > 0;
            Ui.rounded(g, dx + 6, by + 2, ptw, 16, 5, has ? 0x60402A10 : 0x80201832);
            Ui.roundedOutline(g, dx + 6, by + 2, ptw, 16, 5, has ? Ui.GOLD : 0xFF4A4060);
            g.text(font, pts, dx + 12, by + 6, has ? Ui.GOLD_LIGHT : Ui.MUTED, false);
            boolean canUp = unlocked && d.skillRank(s.id) < Skill.MAX_RANK && ClientData.skillPoints > 0;
            goldButton(g, dx + dw - 106, by + 1, 100, 18, unlocked && d.skillRank(s.id) >= Skill.MAX_RANK ? "Rang max" : "Améliorer", canUp, 0xFF3A8A4A,
                    () -> ClientNet.send(new Payloads.SkillAction(Payloads.SkillAction.UPGRADE, 0, s.id)));
        }

        // ------------------------------------------------ barre de competences
        int barY = bottom - barH;
        Ui.inset(g, dx, barY, dw, barH);
        Ui.header(g, dx + 5, barY + 5, dw - 10, "BARRE DE COMPÉTENCES");
        int slotSize = 26;
        int bx = dx + 8;
        for (int i = 0; i < PlayerData.SKILL_SLOTS; i++) {
            int sx = bx + i * (slotSize + 5);
            int sy = barY + 18;
            boolean hover = hovered(sx, sy, slotSize, slotSize);
            String sid = d.skillBar[i];
            boolean filled = !sid.isEmpty() && Skills.get(sid) != null;
            Ui.rounded(g, sx, sy, slotSize, slotSize, 5, 0xC0120C1E);
            if (filled) Ui.icon(g, Ui.skillIcon(sid), sx + 2, sy + 2, slotSize - 4, 32);
            Ui.roundedOutline(g, sx, sy, slotSize, slotSize, 5, hover ? Ui.GOLD : filled ? Ui.withAlpha(cc, 0xC0) : 0xFF4A4060);
            String key = Keys.SKILLS[i].getTranslatedKeyMessage().getString();
            key = key.length() > 3 ? key.substring(0, 3) : key;
            int kw = font.width(key) + 4;
            Ui.rounded(g, sx + slotSize - kw - 1, sy + slotSize - 9, kw, 9, 3, 0xE0120C1E);
            g.text(font, key, sx + slotSize - kw + 1, sy + slotSize - 8, Ui.GOLD_LIGHT, false);
            final int slot = i;
            click(sx, sy, slotSize, slotSize,
                    () -> {
                        Skill sel = Skills.get(selected);
                        if (sel != null && !sel.passive && d.isSkillUnlocked(sel)) {
                            ClientNet.send(new Payloads.SkillAction(Payloads.SkillAction.ASSIGN, slot, sel.id));
                        }
                    },
                    () -> ClientNet.send(new Payloads.SkillAction(Payloads.SkillAction.ASSIGN, slot, "")));
            if (hover && filled) {
                tooltip(g, List.of(Component.literal(Skills.get(sid).name).withColor(Ui.GOLD),
                        Component.literal("Clic droit : retirer").withColor(Ui.MUTED)));
            }
        }
        int hx = bx + PlayerData.SKILL_SLOTS * (slotSize + 5) + 6;
        if (hx + 60 < dx + dw) {
            g.text(font, Ui.fit("Clic : placer la compétence", dx + dw - 8 - hx), hx, barY + 22, 0xFF8A7FA0, false);
            g.text(font, Ui.fit("Clic droit : retirer", dx + dw - 8 - hx), hx, barY + 33, 0xFF8A7FA0, false);
        }
    }

    private int chip(GuiGraphicsExtractor g, int x, int y, String text, int color) {
        int w = font.width(text) + 10;
        Ui.rounded(g, x, y, w, 12, 5, Ui.withAlpha(color, 0x30));
        Ui.roundedOutline(g, x, y, w, 12, 5, Ui.withAlpha(color, 0xC0));
        g.text(font, text, x + 5, y + 2, color, false);
        return w;
    }
}
