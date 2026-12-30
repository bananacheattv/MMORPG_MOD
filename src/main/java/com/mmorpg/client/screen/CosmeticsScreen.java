package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.network.Payloads;
import com.mmorpg.rpg.PlayerData;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;

import java.util.List;

/** Garde-robe des cosmetiques animes, avec apercu anime. */
public class CosmeticsScreen extends MenuScreen {
    @Override protected String backdrop() { return "cosmetics_stage"; }
    private static Cosmetic.Category category = Cosmetic.Category.COIFFE;
    private static Cosmetic selected;
    private static int listScroll;
    private static final int ROW = 30;

    public CosmeticsScreen() {
        super(Tab.COSMETIQUES);
    }

    public CosmeticsScreen(Cosmetic cosmetic) { this(); category=cosmetic.category;selected=cosmetic; }

    private static final net.minecraft.world.item.Item[] CAT_ICONS = {
            net.minecraft.world.item.Items.GOLDEN_HELMET, net.minecraft.world.item.Items.ELYTRA, net.minecraft.world.item.Items.CARVED_PUMPKIN,
            net.minecraft.world.item.Items.IRON_CHESTPLATE, net.minecraft.world.item.Items.DIAMOND_SWORD, net.minecraft.world.item.Items.NETHERITE_CHESTPLATE};

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        PlayerData d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        // ------------------------------------------------ categories
        int sw = 104;
        Ui.inset(g, x0, y0, sw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, sw - 10, "GARDE-ROBE");
        Cosmetic.Category[] cats = Cosmetic.Category.values();
        int ry = y0 + 18;
        for (int i = 4; i < cats.length; i++) {
            Cosmetic.Category c = cats[i];
            int n = 0, has = 0;
            for (Cosmetic cc : Cosmetic.ofCategory(c)) { n++; if (d.cosmetics.contains(cc.id)) has++; }
            boolean on = c == category, hov = hovered(x0 + 3, ry, sw - 6, 16);
            if (on || hov) Ui.rounded(g, x0 + 3, ry, sw - 6, 16, 5, on ? 0xD0382550 : 0x902C1F42);
            if (on) g.fill(x0 + 3, ry + 3, x0 + 5, ry + 13, Ui.GOLD);
            Ui.smallItem(g, new net.minecraft.world.item.ItemStack(CAT_ICONS[i - 4]), x0 + 8, ry + 2, 12);
            String cnt = has + "/" + n;
            int nw = font.width(cnt) + 6;
            g.text(font, Ui.fit(c.label, sw - 34 - nw), x0 + 24, ry + 4, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            Ui.rounded(g, x0 + sw - 7 - nw, ry + 3, nw, 10, 4, 0xC0120C1E);
            g.text(font, cnt, x0 + sw - 4 - nw, ry + 4, has > 0 ? Ui.GOLD : 0xFF5A5070, false);
            click(x0 + 3, ry, sw - 6, 16, () -> { category = c; selected = null; listScroll = 0; });
            ry += 17;
        }
        int owned = 0, total = 0;
        for (Cosmetic c : Cosmetic.values()) if (c.category.ordinal() >= 4) { total++; if (d.cosmetics.contains(c.id)) owned++; }
        ry += 6;
        Ui.header(g, x0 + 5, ry, sw - 10, "COLLECTION");
        ry += 13;
        g.text(font, owned + " / " + total, x0 + 8, ry, Ui.GOLD_LIGHT, false);
        String pc = Math.round(100f * owned / Math.max(1, total)) + " %";
        g.text(font, pc, x0 + sw - 8 - font.width(pc), ry, Ui.MUTED, false);
        Ui.miniBar(g, x0 + 8, ry + 11, sw - 16, owned / (float) Math.max(1, total), Ui.GOLD);
        boolean showOwn = com.mmorpg.client.ClientConfig.SHOW_OWN_COSMETICS.get();
        int by = bottom - 44;
        goldButton(g, x0 + 5, by, sw - 10, 17, "Vue 1re : " + (showOwn ? "oui" : "non"), true, 0xFF4A3A6A, () -> {
            com.mmorpg.client.ClientConfig.SHOW_OWN_COSMETICS.set(!showOwn);
            com.mmorpg.client.ClientConfig.SHOW_OWN_COSMETICS.save();
        });
        if (hovered(x0 + 5, by, sw - 10, 17)) tooltip(g, List.of(Component.literal("Afficher vos effets en première personne"),
                Component.literal("Utilisez F5 pour voir les ailes et halos de dos.")));
        goldButton(g, x0 + 5, by + 21, sw - 10, 17, "Voir en jeu", true, () -> {
            minecraft.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
            onClose();
        });

        // ------------------------------------------------ liste
        int lx = x0 + sw + 6, lw = 170;
        Ui.inset(g, lx, y0, lw, bottom - y0);
        List<Cosmetic> list = Cosmetic.ofCategory(category);
        if (selected == null || selected.category != category) selected = list.isEmpty() ? null : list.get(0);
        String equipped = d.equippedCosmetics.get(category);
        Ui.header(g, lx + 5, y0 + 6, lw - 10, category.label.toUpperCase(java.util.Locale.ROOT));
        int ly = y0 + 18;
        int visible = Math.max(1, (bottom - 4 - ly) / ROW);
        int maxScroll = Math.max(0, list.size() - visible);
        int sel = list.indexOf(selected);
        if (sel >= 0 && sel < listScroll) listScroll = sel;
        if (sel >= listScroll + visible) listScroll = sel - visible + 1;
        listScroll = Mth.clamp(listScroll, 0, maxScroll);
        for (int i = listScroll; i < Math.min(list.size(), listScroll + visible); i++) {
            Cosmetic c = list.get(i);
            int rry = ly + (i - listScroll) * ROW;
            boolean has = d.cosmetics.contains(c.id), eq = c.id.equals(equipped);
            boolean on = c == selected, hov = hovered(lx + 3, rry, lw - 10, ROW - 3);
            Ui.rounded(g, lx + 3, rry, lw - 10, ROW - 3, 5, on ? 0xD0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (on) Ui.roundedOutline(g, lx + 3, rry, lw - 10, ROW - 3, 5, Ui.GOLD);
            g.fill(lx + 4, rry + 4, lx + 6, rry + ROW - 7, Ui.withAlpha(c.color, has ? 0xFF : 0x70));
            Ui.rounded(g, lx + 9, rry + 4, 19, 19, 5, Ui.withAlpha(c.color, has ? 0xD0 : 0x40));
            Ui.roundedOutline(g, lx + 9, rry + 4, 19, 19, 5, Ui.withAlpha(Ui.lighter(c.color | 0xFF000000, 0.3f), has ? 0xFF : 0x60));
            if (!has) g.centeredText(font, Component.literal("?"), lx + 19, rry + 10, 0xFFB0A6C6);
            g.text(font, Ui.fit(c.label, lw - 48), lx + 33, rry + 4, has ? Ui.TEXT : 0xFFA89EBE, false);
            String status = eq ? "Équipé" : has ? "Débloqué" : (c.unlockLevel > 0 ? "Niveau " + c.unlockLevel : "Caisses · Lucky Block");
            g.text(font, Ui.fit(status, lw - 48), lx + 33, rry + 15, eq ? Ui.GREEN : has ? Ui.GOLD : 0xFF8A7FA0, false);
            if (eq) Ui.diamond(g, lx + lw - 14, rry + ROW / 2 - 1, 3, Ui.GREEN);
            final Cosmetic cc = c;
            click(lx + 3, rry, lw - 10, ROW - 3, () -> selected = cc);
        }
        if (maxScroll > 0) {
            int trackH = visible * ROW - 3;
            int th = Math.max(12, trackH * visible / list.size());
            int tyy = ly + (trackH - th) * listScroll / maxScroll;
            Ui.rounded(g, lx + lw - 5, ly, 3, trackH, 1, 0x60100B20);
            Ui.rounded(g, lx + lw - 5, tyy, 3, th, 1, Ui.GOLD);
        }

        // ------------------------------------------------ apercu
        int px = lx + lw + 6, pwid = left + pw - 8 - px, phei = bottom - y0;
        Ui.inset(g, px, y0, pwid, phei);
        if (selected == null) return;
        Cosmetic c = selected;
        boolean has = d.cosmetics.contains(c.id), eq = c.id.equals(equipped);
        int boxY = y0 + 6, boxH = Math.max(60, Math.min(130, phei - 110));
        Ui.rounded(g, px + 6, boxY, pwid - 12, boxH, 7, Ui.withAlpha(c.color, 0x28));
        Ui.roundedOutline(g, px + 6, boxY, pwid - 12, boxH, 7, Ui.withAlpha(c.color, 0xB0));
        g.fill(px + 14, boxY + boxH - 14, px + pwid - 14, boxY + boxH - 13, Ui.withAlpha(c.color, 0x60));
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null) {
            com.mmorpg.client.model.imported.ImportedCosmetics.preview = c;
            float[] spin = spinZone("cosmetic", px + 8, boxY, pwid - 16, boxH);
            try {
                float base = c.category == Cosmetic.Category.DOS ? (float) Math.PI : 0f;
                com.mmorpg.client.ui.Ui.entitySpin(g, px + 8, boxY + 2, px + pwid - 8, boxY + boxH - 4, Math.min(44, boxH / 3), .0625f, base + spin[0], spin[1], mc.player);
            } finally { com.mmorpg.client.model.imported.ImportedCosmetics.preview = null; }
        }
        if (!c.hasModel()) drawPreview(g, c, px + pwid / 2, boxY + boxH / 2 + 6);
        var skinItem = com.mmorpg.registry.ModItems.WEAPON_SKINS.get(c);
        if (skinItem != null) {                 // apparence d'arme : l'objet en grand a cote du personnage
            float sc = Math.max(2f, Math.min(3.5f, boxH / 26f));
            g.pose().pushMatrix();
            g.pose().translate(px + pwid - 14 - 16 * sc, boxY + (boxH - 16 * sc) / 2);
            g.pose().scale(sc, sc);
            g.item(new net.minecraft.world.item.ItemStack(skinItem.get()), 0, 0);
            g.pose().popMatrix();
        }
        g.text(font, "Glisser pour tourner", px + pwid - 12 - font.width("Glisser pour tourner"), boxY + boxH - 11, 0xFF8A7FA0, false);
        int ty = boxY + boxH + 6;
        Ui.scaledText(g, Ui.fit(c.label, (int) ((pwid - 16) / 1.2f)), px + 8, ty, 1.2f, Ui.lighter(c.color | 0xFF000000, 0.25f), false);
        ty += 15;
        String st = eq ? "Équipé" : has ? "Débloqué" : "Verrouillé";
        int stc = eq ? Ui.GREEN : has ? Ui.GOLD : 0xFFD06A6A;
        int stw = font.width(st) + 12;
        Ui.rounded(g, px + 8, ty, stw, 12, 5, Ui.withAlpha(stc, 0x38));
        Ui.roundedOutline(g, px + 8, ty, stw, 12, 5, stc);
        g.text(font, st, px + 14, ty + 2, stc, false);
        String cl = category.label;
        int clw = font.width(cl) + 12;
        Ui.rounded(g, px + 12 + stw, ty, clw, 12, 5, 0x60201832);
        Ui.roundedOutline(g, px + 12 + stw, ty, clw, 12, 5, 0x887D659D);
        g.text(font, cl, px + 18 + stw, ty + 2, Ui.MUTED, false);
        ty += 17;
        if (skinItem != null) { g.text(font, Ui.fit("S'applique à : " + com.mmorpg.cosmetic.WeaponSkins.label(c), pwid - 16), px + 8, ty, Ui.GOLD, false); ty += 11; }
        if (c.category == Cosmetic.Category.ARMURES) { g.text(font, Ui.fit("Remplace l'apparence de l'armure portée", pwid - 16), px + 8, ty, Ui.GOLD, false); ty += 11; }
        ty += Ui.wrap(g, c.description, px + 8, ty, pwid - 16, 0xFFD8CFE8) + 3;
        Ui.wrap(g, c.unlockText(), px + 8, ty, pwid - 16, 0xFF8A7FA0);
        int bby = bottom - 26;
        if (has) {
            goldButton(g, px + 6, bby, pwid - 12, 20, eq ? "Retirer" : "Équiper", true, eq ? 0xFF9A7A3A : Ui.GOLD,
                    () -> ClientNet.send(new Payloads.CosmeticAction(category.ordinal(), eq ? "" : c.id)));
        } else {
            goldButton(g, px + 6, bby, pwid - 12, 20, c.unlockLevel > 0 ? "Débloqué au niveau " + c.unlockLevel : "Verrouillé", false, () -> {});
        }
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        int lx = left + 8 + 110;
        if (x >= lx && x <= lx + 170 && y >= contentTop) {
            listScroll = Math.max(0, listScroll - (int) Math.signum(sy));
            return true;
        }
        return super.mouseScrolled(x, y, sx, sy);
    }

    /** Petite animation 2D illustrant le cosmetique autour du modele. */
    private void drawPreview(GuiGraphicsExtractor g, Cosmetic c, int cx, int cy) {
        float t = (System.currentTimeMillis() % 100000L) / 50f;
        int col = c.color | 0xFF000000;
        switch (c.category) {
            case AURA -> {
                for (int i = 0; i < 14; i++) {
                    float ang = t * 0.12f + i * (Mth.TWO_PI / 14);
                    float yOff = (float) Math.sin(t * 0.08f + i) * 30;
                    int x = (int) (cx + Math.cos(ang) * 26);
                    int y = (int) (cy + yOff);
                    int s = Math.sin(ang) > 0 ? 3 : 2;
                    g.fill(x - s / 2, y - s / 2, x + s / 2 + 1, y + s / 2 + 1, Math.sin(ang) > 0 ? col : Ui.darker(col, 0.6f));
                }
            }
            case AILES -> {
                float flap = (float) Math.sin(t * 0.15f) * 0.35f + 0.6f;
                for (int side = -1; side <= 1; side += 2) {
                    for (int i = 0; i < 6; i++) {
                        for (int j = 0; j <= i; j++) {
                            float u = 6 + i * 4.5f;
                            float v = -20 + j * 5 - i * 1.5f;
                            int x = (int) (cx + side * u * flap);
                            int y = (int) (cy - 10 + v);
                            g.fill(x - 1, y - 1, x + 2, y + 2, Ui.alpha(col, 0.85f));
                        }
                    }
                }
            }
            case HALO -> {
                for (int i = 0; i < 16; i++) {
                    float ang = t * 0.1f + i * (Mth.TWO_PI / 16);
                    int x = (int) (cx + Math.cos(ang) * 12);
                    int y = (int) (cy - 46 + Math.sin(ang) * 3);
                    g.fill(x - 1, y - 1, x + 1, y + 1, col);
                }
            }
            case TRAINEE -> {
                for (int i = 0; i < 10; i++) {
                    float life = ((t * 0.5f + i * 7) % 60) / 60f;
                    int x = (int) (cx - 20 + i * 4 + Math.sin(t * 0.1f + i) * 3);
                    int y = (int) (cy + 44 - life * 20);
                    g.fill(x, y, x + 2, y + 2, Ui.alpha(col, 1 - life));
                }
            }
        }
    }
}
