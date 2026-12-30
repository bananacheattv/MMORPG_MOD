package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.crafting.ForgeRecipes;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.ArrayList;
import java.util.List;

/** Bestiaire : monstres et boss du monde, leurs niveaux, statistiques, butin et le nombre de victoires. */
public class BestiaryScreen extends MenuScreen {
    @Override protected String backdrop() { return "bestiary_header"; }

    private static String selected;
    private int scroll;
    private int category; // tous, monstres, boss
    private String family = "Toutes";
    private int dropdown;
    private int dropdownScroll;
    private List<String> familyOptions = List.of("Toutes");
    private final java.util.Map<String, net.minecraft.world.entity.LivingEntity> previews = new java.util.HashMap<>();
    private int previewIds;

    public BestiaryScreen() {
        super(Tab.BESTIAIRE);
    }

    public static String displayName(String key) {
        CompoundTag t = ClientData.mobInfo.getCompoundOrEmpty(key);
        String custom = t.getStringOr("name", "");
        return custom.isEmpty() ? Component.translatable("entity.mmorpg." + key).getString() : custom;
    }

    /** Une fiche reste verrouillee tant que le joueur n'a pas vaincu au moins une de ces creatures. */
    public static void select(String key) { selected = key; }

    private static boolean unlocked(String key) {
        return ClientData.DATA.kills.getOrDefault(key, 0) > 0;
    }

    private net.minecraft.world.entity.LivingEntity previewEntity(String key) {
        if (minecraft.level == null) return null;
        return previews.computeIfAbsent(key, k -> {
            var type = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getValue(com.mmorpg.MMORPG.id(k));
            var e = type == null ? null : type.create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            if (e == null) return null;
            e.setId(-400 - previewIds++);
            return e instanceof net.minecraft.world.entity.LivingEntity living ? living : null;
        });
    }

    /** Case 3D : la creature qui tourne doucement si elle est decouverte, sinon une silhouette sombre avec « ? ». */
    private void previewBox(GuiGraphicsExtractor g, int x, int y, int w, int h, String key, boolean open) {
        boolean boss = ClientData.mobInfo.getCompoundOrEmpty(key).getBooleanOr("boss", false);
        int tint = !open ? 0xFF5A5070 : boss ? 0xFFE05050 : 0xFFC0A060;
        Ui.rounded(g, x, y, w, h, 7, Ui.withAlpha(tint, 0x26));
        Ui.roundedOutline(g, x, y, w, h, 7, Ui.withAlpha(tint, 0xB0));
        g.fill(x + 8, y + h - 12, x + w - 8, y + h - 11, Ui.withAlpha(tint, 0x60));
        var entity = open ? previewEntity(key) : null;
        if (entity == null) {
            Ui.rounded(g, x + 3, y + 3, w - 6, h - 6, 6, 0x90080510);
            Ui.scaledText(g, "?", x + w / 2f, y + h / 2f - 14, 4f, 0xFF6E6486, true);
            return;
        }
        entity.tickCount = (int) (minecraft.level.getGameTime() % 100000);
        float height = entity.getBbHeight();
        int size = Math.max(6, Math.min(80, (int) ((h - 14) / Math.max(.5f, height * 1.2f))));
        float[] spin = spinZone("bestiary:" + key, x, y, w, h);
        Ui.entitySpin(g, x + 4, y + 4, x + w - 4, y + h - 4, size, .0625f, spin[0], spin[1], entity);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        if (dropdown != 0) {
            dropdownScroll = Math.max(0, dropdownScroll - (int) Math.signum(sy));
            return true;
        }
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        List<String> all = new ArrayList<>(ClientData.mobInfo.keySet());
        all.sort(java.util.Comparator.<String>comparingInt(k -> ClientData.mobInfo.getCompoundOrEmpty(k).getIntOr("min", 1))
                .thenComparing(k -> k));                               // pas d'ordre alphabetique : il trahirait les noms verrouilles
        List<String> categoryKeys = all.stream().filter(k -> category == 0 ||
                ClientData.mobInfo.getCompoundOrEmpty(k).getBooleanOr("boss", false) == (category == 2)).toList();
        List<String> families = new ArrayList<>(List.of("Toutes"));
        categoryKeys.stream().map(k -> ClientData.mobInfo.getCompoundOrEmpty(k).getStringOr("family", "Autres"))
                .distinct().sorted().forEach(families::add);
        if (!families.contains(family)) family = "Toutes";
        familyOptions = families;
        List<String> keys = categoryKeys.stream().filter(k -> family.equals("Toutes") ||
                family.equals(ClientData.mobInfo.getCompoundOrEmpty(k).getStringOr("family", "Autres"))).toList();
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        int lw = LIST_W;
        Ui.inset(g, x0, y0, lw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, "BESTIAIRE  " + keys.stream().filter(BestiaryScreen::unlocked).count() + " / " + keys.size());
        dropBox(g, x0 + 5, y0 + 18, lw - 10, "Type", new String[]{"Tous", "Monstres", "Boss"}[category], () -> { dropdown = 1; dropdownScroll = 0; });
        dropBox(g, x0 + 5, y0 + 35, lw - 10, "Famille", family, () -> { dropdown = 2; dropdownScroll = 0; });
        int dx = x0 + lw + 6, dw = left + pw - 8 - dx, dh = bottom - y0;
        Ui.inset(g, dx, y0, dw, dh);
        if (keys.isEmpty()) {
            Ui.wrap(g, "Aucune créature connue pour l'instant.", x0 + 8, y0 + 58, lw - 16, Ui.MUTED);
            return;
        }
        if (selected == null || !keys.contains(selected)) selected = keys.get(0);
        int rowH = 18, ly = y0 + 55;
        int visible = Math.max(1, (bottom - 4 - ly) / rowH);
        scroll = Math.min(scroll, Math.max(0, keys.size() - visible));
        for (int i = 0; i < Math.min(visible, keys.size() - scroll); i++) {
            String k = keys.get(i + scroll);
            CompoundTag t = ClientData.mobInfo.getCompoundOrEmpty(k);
            int ry = ly + i * rowH;
            boolean boss = t.getBooleanOr("boss", false), sel = k.equals(selected), open = unlocked(k), hov = hovered(x0 + 3, ry, lw - 10, rowH - 2);
            int min = t.getIntOr("min", 1), max = t.getIntOr("max", 1);
            int lc = !open ? 0xFF5A5070 : boss ? 0xFFE05050 : Ui.levelColor((min + max) / 2, ClientData.DATA.level);
            Ui.rounded(g, x0 + 3, ry, lw - 10, rowH - 2, 5, sel ? 0xD0382550 : hov ? 0xA02C1F42 : 0x60201832);
            if (sel) Ui.roundedOutline(g, x0 + 3, ry, lw - 10, rowH - 2, 5, Ui.GOLD);
            g.fill(x0 + 4, ry + 3, x0 + 6, ry + rowH - 5, lc);
            if (boss && open) Ui.diamond(g, x0 + 12, ry + 7, 3, 0xFFE05050);
            String label = open ? displayName(k) : "???";
            String lv = !open ? "?" : min == max ? String.valueOf(min) : min + "-" + max;
            int lvw = font.width(lv) + 8;
            int nx = x0 + (boss && open ? 19 : 10);
            g.text(font, Ui.fit(label, x0 + lw - 12 - lvw - nx), nx, ry + 4, !open ? 0xFF6E6486 : boss ? 0xFFFF9090 : Ui.TEXT, false);
            Ui.rounded(g, x0 + lw - 9 - lvw, ry + 3, lvw, 10, 4, 0xC0120C1E);
            g.text(font, lv, x0 + lw - 5 - lvw, ry + 4, lc, false);
            final String key = k;
            click(x0 + 3, ry, lw - 10, rowH - 2, () -> selected = key);
        }
        if (keys.size() > visible) {
            int trackH = visible * rowH - 2, maxScroll = keys.size() - visible;
            int th = Math.max(12, trackH * visible / keys.size());
            int tyy = ly + (trackH - th) * scroll / Math.max(1, maxScroll);
            Ui.rounded(g, x0 + lw - 5, ly, 3, trackH, 1, 0x60100B20);
            Ui.rounded(g, x0 + lw - 5, tyy, 3, th, 1, Ui.GOLD);
        }

        // ------------------------------------------------ fiche
        CompoundTag t = ClientData.mobInfo.getCompoundOrEmpty(selected);
        boolean boss = t.getBooleanOr("boss", false);
        int boxW = Math.min(140, dw * 2 / 5), boxH = Math.min(dh - 12, 150);
        previewBox(g, dx + dw - boxW - 6, y0 + 6, boxW, boxH, selected, unlocked(selected));
        int textW = Math.max(40, dw - 18 - boxW - 6);
        int tx = dx + 8;
        if (!unlocked(selected)) {
            Ui.scaledText(g, "???", tx, y0 + 9, 1.5f, 0xFF6E6486, false);
            Ui.wrap(g, "Fiche verrouillée. Vainquez cette créature pour découvrir son nom, ses statistiques et son butin.", tx, y0 + 32, textW, Ui.MUTED);
            return;
        }
        String title = displayName(selected);
        float titleScale = Math.min(1.5f, textW / (float) Math.max(1, font.width(title)));
        if (titleScale < 1f) { titleScale = 1f; title = Ui.fit(title, textW); }
        Ui.scaledText(g, title, tx, y0 + 9, titleScale, boss ? 0xFFFF7070 : Ui.GOLD_LIGHT, false);
        int ty = y0 + 27;
        int min = t.getIntOr("min", 1), max = t.getIntOr("max", 1);
        int cx = tx;
        cx += pill(g, cx, ty, boss ? "Boss" : "Monstre", boss ? 0xFFE05050 : 0xFFC0A060) + 4;
        cx += pill(g, cx, ty, "Niv. " + (min == max ? min : min + "-" + max), Ui.levelColor((min + max) / 2, ClientData.DATA.level)) + 4;
        String fam = t.getStringOr("family", "Autres");
        if (cx + font.width(fam) + 12 < tx + textW) pill(g, cx, ty, fam, 0xFF9A8CC0);
        ty += 18;
        int cw = (textW - 8) / 3;
        statCard(g, tx, ty, cw, "PV", Ui.fmt(t.getFloatOr("hp", 0)) + (min == max ? "" : "+"), 0xFFFF7070);
        statCard(g, tx + cw + 4, ty, cw, "Attaque", Ui.fmt(t.getFloatOr("atk", 0)) + (min == max ? "" : "+"), 0xFFFFA050);
        statCard(g, tx + 2 * (cw + 4), ty, cw, "Vaincus", Integer.toString(ClientData.DATA.kills.getOrDefault(selected, 0)), Ui.GREEN);
        if (min != max && hovered(tx, ty, cw * 2 + 4, 26)) tooltip(g, List.of(
                Component.literal("PV : " + Ui.fmt(t.getFloatOr("hp", 0)) + " → " + Ui.fmt(t.getFloatOr("hpMax", 0))),
                Component.literal("Attaque : " + Ui.fmt(t.getFloatOr("atk", 0)) + " → " + Ui.fmt(t.getFloatOr("atkMax", 0)))));
        ty += 31;
        String origin = boss ? "Apparaît dans l'antre de son donjon" : t.getBooleanOr("spawns", false) ? "Apparaît naturellement dans le monde" : "N'apparaît pas naturellement";
        ty += Ui.wrap(g, origin, tx, ty, textW, 0xFF8A7FA0) + 4;
        Ui.header(g, tx - 2, ty, textW + 2, "PALIERS DE CHASSE");
        ty += 13;
        for (int tr = 0; tr < com.mmorpg.progress.Progress.BESTIARY_TIERS.length; tr++) {
            final int tier = tr;
            final String mob = selected;
            boolean done = ClientData.DATA.bestiaryClaimed.contains(mob + ":" + tr);
            boolean ready = com.mmorpg.progress.Progress.bestiaryReady(ClientData.DATA, mob, tr);
            int bw = Math.max(30, (textW - 8) / 3);
            String lbl = done ? "✓ " + com.mmorpg.progress.Progress.BESTIARY_TIERS[tr] : com.mmorpg.progress.Progress.BESTIARY_TIERS[tr] + " · " + Ui.gold(com.mmorpg.progress.Progress.bestiaryGold(mob, tr));
            goldButton(g, tx + tr * (bw + 4), ty, bw, 16, lbl, ready, done ? 0xFF3A6A44 : Ui.GOLD, () -> {
                CompoundTag t2 = new CompoundTag();
                t2.putString("action", "bestiary");
                t2.putString("mob", mob);
                t2.putInt("tier", tier);
                com.mmorpg.client.ClientNet.send(new com.mmorpg.network.Payloads.SocialAction("progress", t2));
            });
        }
        ty += 22;
        int lootW = ty > y0 + boxH + 8 ? dw - 16 : textW;
        Ui.header(g, tx - 2, ty, lootW + 2, "BUTIN");
        ty += 13;
        ListTag drops = t.getListOrEmpty("drops");
        int col = 0, cols = Math.max(1, lootW / 110), cellW = lootW / cols;
        if (drops.isEmpty()) g.text(font, "Aucun butin particulier.", tx, ty + 2, Ui.MUTED, false);
        for (int i = 0; i < drops.size(); i++) {
            CompoundTag dt = drops.getCompoundOrEmpty(i);
            Item item = ForgeRecipes.resolveItem(dt.getStringOr("item", "minecraft:air"));
            if (item == null || item == Items.AIR) continue;
            if (ty + 20 > y0 + dh - 2) break;
            int ix = tx + col * cellW;
            ItemStack stack = new ItemStack(item);
            Ui.rarityBox(g, stack, ix, ty, 20);
            float chance = dt.getFloatOr("chance", 0) * 100;
            String txt = (chance >= 100 ? "100" : String.format(java.util.Locale.FRANCE, chance < 1 ? "%.1f" : "%.0f", chance)) + " %";
            g.text(font, ellipsis(stack.getHoverName().getString(), Math.max(8, cellW - 28)), ix + 24, ty + 1, Ui.TEXT, false);
            g.text(font, txt, ix + 24, ty + 11, chance >= 50 ? Ui.GREEN : chance >= 10 ? Ui.GOLD : 0xFFC080FF, false);
            if (hovered(ix, ty, 20, 20)) g.setTooltipForNextFrame(font, stack, mx, my);
            if (++col >= cols) { col = 0; ty += 23; }
        }
    }

    private static final int LIST_W = 168;

    private void dropBox(GuiGraphicsExtractor g, int x, int y, int w, String label, String value, Runnable open) {
        boolean hov = hovered(x, y, w, 15);
        Ui.rounded(g, x, y, w, 15, 5, hov ? 0xC02C1F42 : 0xA0120C1E);
        Ui.roundedOutline(g, x, y, w, 15, 5, hov ? Ui.GOLD : 0x887D659D);
        g.text(font, label, x + 6, y + 4, Ui.MUTED, false);
        int lx = x + 10 + font.width(label);
        g.text(font, Ui.fit(value, w - (lx - x) - 16), lx, y + 4, Ui.GOLD_LIGHT, false);
        g.text(font, "▼", x + w - 11, y + 4, Ui.GOLD, false);
        click(x, y, w, 15, open);
    }

    private int pill(GuiGraphicsExtractor g, int x, int y, String text, int color) {
        int w = font.width(text) + 12;
        Ui.rounded(g, x, y, w, 13, 5, Ui.withAlpha(color, 0x34));
        Ui.roundedOutline(g, x, y, w, 13, 5, color);
        g.text(font, text, x + 6, y + 3, color, false);
        return w;
    }

    private void statCard(GuiGraphicsExtractor g, int x, int y, int w, String label, String value, int color) {
        Ui.rounded(g, x, y, w, 26, 5, 0xA0120C1E);
        Ui.roundedOutline(g, x, y, w, 26, 5, Ui.withAlpha(color, 0x90));
        g.text(font, Ui.fit(label, w - 8), x + 5, y + 3, Ui.MUTED, false);
        g.text(font, Ui.fit(value, w - 8), x + 5, y + 14, color, false);
    }

    /** Coupe le texte avec « … » pour qu'il tienne dans la largeur donnee. */
    private String ellipsis(String text, int width) {
        if (font.width(text) <= width) return text;
        return font.plainSubstrByWidth(text, Math.max(0, width - font.width("…"))) + "…";
    }

    @Override protected void renderOverlay(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (dropdown == 0) return;
        List<String> options = dropdown == 1 ? List.of("Tous", "Monstres", "Boss") : familyOptions;
        int x = left + 13, y = contentTop + (dropdown == 1 ? 34 : 51), w = LIST_W - 10;
        int rows = Math.min(options.size(), Math.max(1, (top + ph - y - 12) / 18));
        dropdownScroll = Math.min(dropdownScroll, Math.max(0, options.size() - rows));
        hits.clear();
        click(0, 0, width, height, () -> dropdown = 0);
        Ui.rounded(g, x - 2, y - 2, w + 4, rows * 18 + 4, 6, 0xF5150F22);
        Ui.roundedOutline(g, x - 2, y - 2, w + 4, rows * 18 + 4, 6, Ui.GOLD);
        for (int i = 0; i < rows; i++) {
            final int index = dropdownScroll + i;
            String option = options.get(index);
            boolean chosen = dropdown == 1 ? category == index : family.equals(option);
            int oy = y + i * 18;
            if (chosen || hovered(x, oy, w, 18)) Ui.rounded(g, x, oy, w, 18, 5, chosen ? 0xD0382550 : 0x902C1F42);
            if (chosen) Ui.diamond(g, x + 8, oy + 9, 3, Ui.GOLD);
            g.text(font, Ui.fit(option, w - 24), x + 16, oy + 5, chosen ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(x, oy, w, 18, () -> {
                        if (dropdown == 1) { category = index; family = "Toutes"; }
                        else family = option;
                        dropdown = 0; scroll = 0;
                    });
        }
    }
}
