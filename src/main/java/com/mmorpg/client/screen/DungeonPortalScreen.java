package com.mmorpg.client.screen;

import com.mmorpg.MMORPG;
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

/**
 * Fiche d'entree d'un donjon, ouverte en traversant son arche (style HDV) : illustration, gardien en 3D, creatures, butin,
 * groupe et trois difficultes. Le serveur reverifie tout a l'entree (DungeonMaster.enter).
 */
public class DungeonPortalScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected int designHeight() { return 300; }

    private static final String[] NAMES = {"Normal", "Héroïque", "Mythique"};
    private static final String[] HINTS = {"Seul ou en groupe", "Groupe conseillé", "Groupe soudé, aucune erreur"};
    private static final int[] ACCENT = {0xFF3A9A4A, 0xFFC08A2A, 0xFFB03A7A};
    private final CompoundTag d;
    private final int color, playerLevel;
    private final List<CompoundTag> mobs = new ArrayList<>(), group = new ArrayList<>();
    private final List<String> loot = new ArrayList<>();
    private net.minecraft.world.entity.LivingEntity boss;
    private boolean bossTried;
    private String cover;

    public DungeonPortalScreen(CompoundTag data) {
        super(data.getStringOr("label", "Donjon"));
        this.d = data;
        this.color = 0xFF000000 | data.getIntOr("color", 0xFFC868);
        this.playerLevel = data.getIntOr("playerLevel", 1);
        ListTag m = data.getListOrEmpty("mobs");
        for (int i = 0; i < m.size(); i++) mobs.add(m.getCompoundOrEmpty(i));
        ListTag gr = data.getListOrEmpty("group");
        for (int i = 0; i < gr.size(); i++) group.add(gr.getCompoundOrEmpty(i));
        ListTag l = data.getListOrEmpty("loot");
        for (int i = 0; i < l.size(); i++) loot.add(l.getStringOr(i, ""));
    }

    /** Illustration propre au donjon (textures/gui/illustrations/donjon_<id>.png), sinon celle de la crypte. */
    private String cover() {
        if (cover == null) {
            String own = "donjon_" + d.getStringOr("id", "");
            cover = minecraft.getResourceManager().getResource(MMORPG.id("textures/gui/illustrations/" + own + ".png")).isPresent() ? own : "dungeon_crypt_cover";
        }
        return cover;
    }

    private net.minecraft.world.entity.LivingEntity boss() {
        if (!bossTried && minecraft.level != null) {
            bossTried = true;
            try {
                var type = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getOptional(MMORPG.id(d.getStringOr("boss", ""))).orElse(null);
                var e = type == null ? null : type.create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
                if (e instanceof net.minecraft.world.entity.LivingEntity living) { e.setId(-1900); boss = living; }
            } catch (Exception ignored) {
                boss = null;
            }
        }
        return boss;
    }

    private static String mobName(CompoundTag m) {
        String n = m.getStringOr("name", "");
        String key = m.getStringOr("key", "");
        if (n.isEmpty() || n.equals(key)) {
            String t = Component.translatable("entity.mmorpg." + key).getString();
            n = t.startsWith("entity.") ? key.substring(0, 1).toUpperCase(java.util.Locale.ROOT) + key.substring(1).replace('_', ' ') : t;
        }
        return n;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g, left, top, pw, ph);
        // ------------------------------------------------------------ bandeau : illustration, nom, histoire
        int bx = left + 6, by = top + 6, bw = pw - 12, bh = 96;
        Ui.cover(g, cover(), bx, by, bw, bh);
        g.fill(bx, by, bx + bw, by + bh, Ui.withAlpha(color, 0x1C));
        g.fillGradient(bx, by + 20, bx + bw, by + bh, 0x10100A1C, 0xF0100A1C);
        g.fill(bx, by, bx + 3, by + bh, color);
        Ui.roundedOutline(g, bx, by, bw, bh, 6, Ui.withAlpha(Ui.lighter(color, .3f), 0xC0));
        Ui.diamond(g, bx + 14, by + 12, 3, Ui.GOLD);
        g.text(font, "PORTAIL DE DONJON", bx + 22, by + 8, Ui.GOLD_LIGHT, false);
        String label = d.getStringOr("label", "?");
        Ui.scaledText(g, Ui.fit(label, (int) ((bw - 30) / 2f)), bx + 12, by + 44, 2f, Ui.lighter(color, .45f), false);
        Ui.wrap(g, "« " + d.getStringOr("lore", "") + " »", bx + 12, by + 66, Math.min(bw - 24, 360), 0xFFD8CFE8);
        // puces a droite : niveau conseille, votre niveau
        int level = d.getIntOr("level", 1);
        int right = bx + bw - 8;
        right = chip(g, "Votre niveau " + playerLevel, right, by + 7, playerLevel >= level ? Ui.GREEN : 0xFFE07070) - 4;
        chip(g, "Conseillé niv. " + level + "+", right, by + 7, Ui.GOLD_LIGHT);
        // ------------------------------------------------------------ colonnes
        int y0 = by + bh + 6, bottom = top + ph - 8, h = bottom - y0;
        int w1 = Math.max(130, (pw - 24) * 28 / 100), w2 = Math.max(120, (pw - 24) * 26 / 100);
        int x1 = left + 6, x2 = x1 + w1 + 6, x3 = x2 + w2 + 6, w3 = left + pw - 6 - x3;
        // gardien et creatures
        Ui.inset(g, x1, y0, w1, h);
        Ui.header(g, x1 + 5, y0 + 6, w1 - 10, "GARDIEN");
        int pv = Math.min(86, h / 2);
        Ui.rounded(g, x1 + 5, y0 + 17, w1 - 10, pv, 6, Ui.withAlpha(color, 0x22));
        Ui.roundedOutline(g, x1 + 5, y0 + 17, w1 - 10, pv, 6, Ui.withAlpha(color, 0x90));
        var e = boss();
        if (e != null) {
            e.tickCount = (int) (minecraft.level.getGameTime() % 100000);
            int size = Math.max(6, Math.min(60, (int) ((pv - 10) / Math.max(.5f, e.getBbHeight() * 1.15f))));
            float t = (System.currentTimeMillis() % 12000L) / 12000f * (float) Math.PI * 2;
            Ui.entitySpin(g, x1 + 8, y0 + 19, x1 + w1 - 8, y0 + 15 + pv, size, .0625f, t, 0.12f, e);
        } else Ui.squareArt(g, "medal_boss", 256, x1 + w1 / 2 - pv / 3, y0 + 17 + pv / 6, pv * 2 / 3);
        String bossName = d.getStringOr("bossName", "");
        String[] bn = bossName.split(", ", 2);
        g.centeredText(font, Component.literal(Ui.fit(bn[0], w1 - 12)), x1 + w1 / 2, y0 + 21 + pv, Ui.lighter(color, .5f));
        if (bn.length > 1) g.centeredText(font, Component.literal(Ui.fit(bn[1], w1 - 12)), x1 + w1 / 2, y0 + 31 + pv, Ui.MUTED);
        int my2 = y0 + 44 + pv;
        Ui.header(g, x1 + 5, my2, w1 - 10, "CRÉATURES");
        for (int i = 0; i < mobs.size() && my2 + 14 + i * 11 < bottom - 4; i++) {
            Ui.diamond(g, x1 + 11, my2 + 17 + i * 11, 2, Ui.withAlpha(color, 0xE0));
            g.text(font, Ui.fit(mobName(mobs.get(i)), w1 - 22), x1 + 17, my2 + 13 + i * 11, Ui.TEXT, false);
        }
        // butin et groupe
        Ui.inset(g, x2, y0, w2, h);
        Ui.header(g, x2 + 5, y0 + 6, w2 - 10, "BUTIN");
        int ly = y0 + 18;
        for (String id : loot) {
            var item = net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(MMORPG.id(id)).orElse(null);
            Ui.rounded(g, x2 + 5, ly, w2 - 10, 20, 5, 0x70201832);
            if (item != null) Ui.smallItem(g, new net.minecraft.world.item.ItemStack(item), x2 + 8, ly + 2, 16f);
            String name = item != null ? new net.minecraft.world.item.ItemStack(item).getHoverName().getString() : id;
            g.text(font, Ui.fit(name, w2 - 36), x2 + 28, ly + 6, Ui.TEXT, false);
            ly += 23;
        }
        g.text(font, Ui.fit("+ coffres des salles et trésor", w2 - 12), x2 + 7, ly + 1, 0xFF8A7FA0, false);
        int gy = ly + 16;
        Ui.header(g, x2 + 5, gy, w2 - 10, group.size() > 1 ? "GROUPE  " + group.size() : "GROUPE");
        for (int i = 0; i < group.size() && gy + 14 + i * 16 < bottom - 6; i++) {
            CompoundTag m = group.get(i);
            int ry = gy + 12 + i * 16;
            boolean on = m.getBooleanOr("online", false);
            Ui.rounded(g, x2 + 5, ry, w2 - 10, 14, 4, on ? 0x70201832 : 0x40100B20);
            int cc = classColor(m.getStringOr("cls", ""));
            g.fill(x2 + 7, ry + 3, x2 + 9, ry + 11, cc);
            String nm = (m.getBooleanOr("leader", false) ? "♛ " : "") + m.getStringOr("name", "?");
            g.text(font, Ui.fit(nm, w2 - 50), x2 + 12, ry + 3, on ? Ui.TEXT : 0xFF8A7FA0, false);
            if (on) {
                String lv = "niv. " + m.getIntOr("level", 1);
                g.text(font, lv, x2 + w2 - 8 - font.width(lv), ry + 3, m.getIntOr("level", 1) >= level ? Ui.GREEN : 0xFFE07070, false);
            }
        }
        if (group.size() <= 1 && gy + 28 < bottom) Ui.wrap(g, "Seul : invitez des amis (/groupe) pour les difficultés supérieures.", x2 + 7, gy + 30, w2 - 14, 0xFF8A7FA0);
        // difficultes
        Ui.inset(g, x3, y0, w3, h);
        Ui.header(g, x3 + 5, y0 + 6, w3 - 10, "CHOISIR LA DIFFICULTÉ");
        int cardH = Math.min(52, (h - 46) / 3), gap = 4;
        for (int diff = 0; diff < 3; diff++) {
            int cy = y0 + 18 + diff * (cardH + gap);
            int acc = ACCENT[diff];
            int need = d.getIntOr("need" + diff, 1);
            boolean ok = playerLevel >= need, resume = d.getBooleanOr("resume" + diff, false);
            boolean hov = hovered(x3 + 5, cy, w3 - 10, cardH);
            Ui.rounded(g, x3 + 5, cy, w3 - 10, cardH, 6, hov ? Ui.withAlpha(acc, 0x44) : Ui.withAlpha(acc, 0x26));
            Ui.roundedOutline(g, x3 + 5, cy, w3 - 10, cardH, 6, Ui.withAlpha(Ui.lighter(acc, .3f), ok ? 0xD0 : 0x60));
            for (int s = 0; s <= diff; s++) Ui.diamond(g, x3 + 14 + s * 9, cy + 10, 3, ok ? Ui.GOLD_LIGHT : 0xFF5A5070);
            int tx = x3 + 18 + 3 * 9;
            g.text(font, NAMES[diff], tx, cy + 6, ok ? Ui.lighter(acc, .5f) : 0xFF8A7FA0, false);
            g.text(font, "Niv. " + need, tx + font.width(NAMES[diff]) + 6, cy + 6, ok ? Ui.MUTED : 0xFFE07070, false);
            int bw2 = Math.min(96, (w3 - 20) / 3);
            g.text(font, Ui.fit(HINTS[diff], w3 - 30 - bw2), x3 + 12, cy + 19, 0xFFB9ABCF, false);
            if (cardH >= 40) g.text(font, Ui.fit(d.getStringOr("variant" + diff, ""), w3 - 30 - bw2), x3 + 12, cy + 30, 0xFF8A7FA0, false);
            if (hov) g.setComponentTooltipForNextFrame(font, List.of(Component.literal(d.getStringOr("variant" + diff, "Dangers non disponibles"))), mx, my);
            final int dd = diff;
            final String id = d.getStringOr("id", "");
            goldButton(g, x3 + w3 - 10 - bw2, cy + (cardH - 20) / 2, bw2, 20, ok ? (resume ? "Reprendre" : "Entrer") : "Niveau " + need, ok, resume ? 0xFF3A8A4A : Ui.GOLD, () -> {
                ClientNet.send(new Payloads.DungeonEnter(-1, id, dd));
                minecraft.gui.setScreen(null);
            });
        }
        String foot = "Échap : rester devant le portail";
        g.text(font, foot, x3 + w3 - 6 - font.width(foot), bottom - 12, 0xFF6E6486, false);
    }

    private int chip(GuiGraphicsExtractor g, String text, int right, int y, int c) {
        int tw = font.width(text) + 12, x = right - tw;
        Ui.rounded(g, x, y, tw, 15, 5, 0xC0120C1E);
        Ui.roundedOutline(g, x, y, tw, 15, 5, Ui.withAlpha(c, 0x80));
        g.text(font, text, x + 6, y + 4, c, false);
        return x;
    }

    private static int classColor(String cls) {
        try {
            return com.mmorpg.rpg.PlayerClass.valueOf(cls).color;
        } catch (Exception e) {
            return 0xFF8A7FA0;
        }
    }
}
