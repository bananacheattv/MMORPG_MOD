package com.mmorpg.client.screen;

import com.mmorpg.client.QuestText;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.crafting.ForgeRecipes;
import com.mmorpg.pet.PetType;
import com.mmorpg.quest.QuestKind;
import com.mmorpg.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** Rendu commun du detail d'une quete (description, objectifs, recompenses). */
public final class QuestPanel {
    private QuestPanel() {
    }

    private static int scroll, contentH, viewH;
    private static String scrollId = "";

    /** Fait defiler le detail (molette) ; sans effet si tout tient dans le cadre. */
    public static void scrollBy(int rows) {
        scroll = Math.max(0, Math.min(Math.max(0, contentH - viewH), scroll + rows * 12));
    }

    public static QuestKind kindOf(CompoundTag q) {
        String k = q.getStringOr("qkind", "");
        if (k.isEmpty()) return q.getBooleanOr("daily", false) ? QuestKind.JOURNALIERE : QuestKind.SECONDAIRE;
        return QuestKind.byId(k);
    }

    /** Pastille de categorie (glyphe + libelle) a la couleur de la categorie ; renvoie sa largeur. */
    public static int badge(GuiGraphicsExtractor g, Font font, QuestKind k, int x, int y) {
        String t = k.glyph + " " + k.badge;
        int bw = font.width(t) + 12;
        Ui.rounded(g, x, y - 2, bw, 13, 5, Ui.withAlpha(k.color, 0x34));
        Ui.roundedOutline(g, x, y - 2, bw, 13, 5, k.color);
        g.text(font, t, x + 6, y + 1, k.color, false);
        return bw;
    }

    /** Dessine le detail ; renvoie l'ordonnee de fin du contenu. */
    public static int render(GuiGraphicsExtractor g, CompoundTag q, int x, int y, int w, int maxY, int mx, int my) {
        Font font = Minecraft.getInstance().font;
        QuestKind kind = kindOf(q);
        String qid = q.getStringOr("id", "");
        if (!qid.equals(scrollId)) {
            scrollId = qid;
            scroll = 0;
        }
        Ui.rounded(g, x + 2, y + 2, w - 4, 40, 7, Ui.withAlpha(kind.color, 0x1C));
        g.fill(x + 10, y + 42, x + w - 10, y + 43, Ui.withAlpha(kind.color, 0x70));
        int ty = y + 8;
        int bw = badge(g, font, kind, x + 8, ty);
        String lv = "Niv. " + q.getIntOr("minLevel", 1);
        String sub = q.getBooleanOr("weekly", false) ? "Hebdomadaire" : q.getBooleanOr("daily", false) && kind != QuestKind.JOURNALIERE ? "Journalière" : "";
        if (!sub.isEmpty()) lv = sub + " • " + lv;
        int room = w - 16 - bw - 8;
        g.text(font, font.plainSubstrByWidth(lv, Math.max(20, room)), x + 8 + bw + 6, ty + 1, Ui.MUTED, false);
        ty += 15;
        String qname = q.getStringOr("name", "?");
        float ns = font.width(qname) * 1.2f <= w - 18 ? 1.2f : 1f;
        Ui.scaledText(g, Ui.fit(qname, (int) ((w - 18) / ns)), x + 8, ty, ns, Ui.GOLD_LIGHT, false);
        ty += 12 + 10;
        int bodyTop = ty;
        viewH = Math.max(1, maxY - bodyTop);
        contentH = Math.max(0, contentH);
        scroll = Math.max(0, Math.min(scroll, Math.max(0, contentH - viewH)));
        g.enableScissor(x + 3, bodyTop, x + w - 1, maxY);
        ty -= scroll;
        String loc = q.getStringOr("loreRegion", "");
        String giver = q.getStringOr("giver", "");
        if (!loc.isEmpty()) ty += Ui.wrap(g, "Région : " + loc, x + 8, ty, w - 20, 0xFF8A7FA0);
        if (!giver.isEmpty() && !q.getBooleanOr("active", false)) ty += Ui.wrap(g, "Donneur : " + giver, x + 8, ty, w - 20, 0xFF8A7FA0);
        if (!loc.isEmpty() || !giver.isEmpty()) ty += 3;
        ty += Ui.wrap(g, q.getStringOr("desc", ""), x + 8, ty, w - 20, 0xFFD8CFE8) + 6;
        Ui.header(g, x + 8, ty, w - 16, "OBJECTIFS");
        ty += 13;
        ListTag objs = q.getListOrEmpty("objectives");
        boolean active = q.getBooleanOr("active", false);
        for (int i = 0; i < objs.size(); i++) {
            CompoundTag o = objs.getCompoundOrEmpty(i);
            boolean done = active && QuestText.done(o);
            Ui.rounded(g, x + 8, ty - 1, 9, 9, 3, done ? 0xC03A8A4A : 0xA0120C1E);
            Ui.roundedOutline(g, x + 8, ty - 1, 9, 9, 3, done ? Ui.GREEN : Ui.withAlpha(kind.color, 0xB0));
            if (done) Ui.diamond(g, x + 12, ty + 3, 2, 0xFFE8FFE8);
            String prog = active ? QuestText.progress(o) : "";
            int pw2 = prog.isEmpty() ? 0 : font.width(prog) + 6;
            var lines = font.split(net.minecraft.network.chat.FormattedText.of(QuestText.objective(o)), w - 34 - pw2);
            for (int l = 0; l < lines.size(); l++) {
                g.text(font, lines.get(l), x + 21, ty + l * 10, done ? Ui.GREEN : Ui.TEXT, false);
            }
            if (active) g.text(font, prog, x + w - 8 - font.width(prog), ty, done ? Ui.GREEN : Ui.MUTED, false);
            ty += Math.max(1, lines.size()) * 10 + 1;
            if (active && !done && o.getIntOr("count", 1) > 1) {
                Ui.miniBar(g, x + 21, ty - 1, w - 34, o.getIntOr("progress", 0) / (float) o.getIntOr("count", 1), kind.color);
                ty += 4;
            }
            ty += 2;
        }
        ty += 3;
        Ui.header(g, x + 8, ty, w - 16, "RÉCOMPENSES");
        ty += 13;
        CompoundTag rw = q.getCompoundOrEmpty("rewards");
        int rx = x + 8;
        long xp = rw.getLongOr("xp", 0);
        long gold = rw.getLongOr("gold", 0);
        if (xp > 0) {
            String t = Ui.gold(xp) + " XP";
            int cw = font.width(t) + 12;
            Ui.rounded(g, rx, ty + 1, cw, 16, 5, 0x60402060);
            Ui.roundedOutline(g, rx, ty + 1, cw, 16, 5, 0xFFC080FF);
            g.text(font, t, rx + 6, ty + 5, 0xFFD8A8FF, false);
            rx += cw + 5;
        }
        if (gold > 0) {
            String t = Ui.gold(gold);
            int cw = font.width(t) + 24;
            Ui.rounded(g, rx, ty + 1, cw, 16, 5, 0x60402A10);
            Ui.roundedOutline(g, rx, ty + 1, cw, 16, 5, Ui.GOLD);
            Ui.coin(g, rx + 4, ty + 4, 10);
            g.text(font, t, rx + 18, ty + 5, Ui.GOLD_LIGHT, false);
            rx += cw + 5;
        }
        ListTag items = rw.getListOrEmpty("items");
        for (int i = 0; i < items.size(); i++) {
            CompoundTag it = items.getCompoundOrEmpty(i);
            Item item = ForgeRecipes.resolveItem(it.getStringOr("item", "minecraft:air"));
            if (item == null || item == Items.AIR) continue;
            if (rx + 20 > x + w - 6) {
                rx = x + 8;
                ty += 22;
            }
            ItemStack stack = new ItemStack(item, it.getIntOr("count", 1));
            Ui.rarityBox(g, stack, rx, ty - 1, 20);
            g.itemDecorations(font, stack, rx + 2, ty + 1);
            if (Ui.in(mx, my, rx, ty - 1, 20, 20)) g.setTooltipForNextFrame(font, stack, mx, my);
            rx += 23;
        }
        int evo = rw.getIntOr("evolution", 0);
        if (evo > 0) {
            var cls = com.mmorpg.client.ClientData.DATA.playerClass;
            String label = "✦ Évolution : " + (cls.isPlayable() ? cls.evolutions[Math.min(4, evo)] : "palier " + evo);
            if (rx > x + 8) {
                rx = x + 8;
                ty += 18;
            }
            ty += Ui.wrap(g, label, rx, ty + 4, w - 20, Ui.GOLD) - 6;
        }
        int end = ty + 18 + scroll;
        g.disableScissor();
        contentH = end - bodyTop;
        if (contentH > viewH) {
            int trackH = maxY - bodyTop - 2;
            int barH = Math.max(10, trackH * viewH / contentH);
            int barY = bodyTop + 1 + (trackH - barH) * scroll / Math.max(1, contentH - viewH);
            Ui.rounded(g, x + w - 6, bodyTop + 1, 3, trackH, 1, 0x60100B20);
            Ui.rounded(g, x + w - 6, barY, 3, barH, 1, kind.color);
        }
        return end;
    }
}
