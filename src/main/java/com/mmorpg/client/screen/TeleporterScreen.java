package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.world.WaypointData;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Reseau de teleportation : liste des villes, donjons et points de passage decouverts. */
public class TeleporterScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    private final List<CompoundTag> entries = new ArrayList<>();
    private final String current;
    private final boolean scroll;
    private final int total;
    private int filter = -1;
    private int offset;

    public TeleporterScreen(CompoundTag data) {
        super("Téléporteur");
        ListTag list = data.getListOrEmpty("list");
        for (int i = 0; i < list.size(); i++) entries.add(list.getCompoundOrEmpty(i));
        entries.sort(Comparator.comparingInt((CompoundTag t) -> t.getIntOr("category", 2)).thenComparing(t -> t.getStringOr("name", "")));
        this.current = data.getStringOr("current", "");
        this.scroll = data.getBooleanOr("scroll", false);
        this.total = data.getIntOr("total", entries.size());
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        offset = Math.max(0, offset - (int) Math.signum(sy));
        return true;
    }

    private static ItemStack iconFor(int category) {
        return switch (category) {
            case WaypointData.CITY -> new ItemStack(ModItems.TELEPORTEUR.get());
            case WaypointData.DUNGEON -> new ItemStack(ModItems.AUTEL_INVOCATION.get());
            default -> new ItemStack(Items.ENDER_PEARL);
        };
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.headerBand(g, left, top, pw, 34);
        Ui.title(g, left + pw / 2, top + 7, "RÉSEAU DE TÉLÉPORTATION", Ui.GOLD_LIGHT);
        String sub = scroll ? "Parchemin de Téléportation (consommé au départ)" : "Vous êtes à : " + current;
        g.centeredText(font, Component.literal(Ui.fit(sub, pw - 40)), left + pw / 2, top + 20, scroll ? 0xFF80C0FF : Ui.MUTED);

        String[] filters = {"Tout", "Villes", "Donjons", "Passages"};
        ItemStack[] icons = {new ItemStack(Items.COMPASS), iconFor(WaypointData.CITY), iconFor(WaypointData.DUNGEON), iconFor(2)};
        int tx = left + 10;
        for (int i = 0; i < 4; i++) {
            final int f = i - 1;
            int w = Ui.tabPill(g, tx, top + 42, filters[i], icons[i], filter == f, mouseX, mouseY);
            final int tx0 = tx;
            click(tx0, top + 42, w, 16, () -> { filter = f; offset = 0; });
            tx += w + 4;
        }
        String disc = entries.size() + " / " + total + " découverts";
        g.text(font, disc, left + pw - 12 - font.width(disc), top + 46, Ui.GOLD_LIGHT, false);
        List<CompoundTag> shown = new ArrayList<>();
        for (CompoundTag t : entries) {
            if (filter < 0 || t.getIntOr("category", 2) == filter) shown.add(t);
        }
        int rowH = 28;
        int listTop = top + 64, bottom = top + ph - 24;
        Ui.inset(g, left + 8, listTop, pw - 16, bottom - listTop);
        int visible = Math.max(1, (bottom - listTop - 8) / rowH);
        offset = Math.min(offset, Math.max(0, shown.size() - visible));
        Minecraft mc = Minecraft.getInstance();
        int level = ClientData.DATA.level;
        if (shown.isEmpty()) {
            g.centeredText(font, Component.literal("Aucune destination découverte dans cette catégorie."), left + pw / 2, listTop + 20, Ui.MUTED);
        }
        int lx = left + 12, lw = pw - 24 - (shown.size() > visible ? 6 : 0);
        for (int i = 0; i < Math.min(visible, shown.size() - offset); i++) {
            CompoundTag t = shown.get(i + offset);
            int ry = listTop + 5 + i * rowH;
            int cat = t.getIntOr("category", 2);
            int color = cat == WaypointData.CITY ? 0xFF60C0FF : cat == WaypointData.DUNGEON ? 0xFFFF6060 : 0xFF80E080;
            boolean isCurrent = t.getBooleanOr("current", false), hov = hovered(lx, ry, lw, rowH - 3);
            Ui.rounded(g, lx, ry, lw, rowH - 3, 5, isCurrent ? 0xC0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (isCurrent) Ui.roundedOutline(g, lx, ry, lw, rowH - 3, 5, Ui.GOLD);
            g.fill(lx + 1, ry + 4, lx + 3, ry + rowH - 7, color);
            Ui.rounded(g, lx + 6, ry + 3, 19, 19, 5, Ui.withAlpha(color, 0x30));
            Ui.roundedOutline(g, lx + 6, ry + 3, 19, 19, 5, Ui.withAlpha(color, 0xB0));
            g.item(iconFor(cat), lx + 8, ry + 5);
            g.text(font, Ui.fit(t.getStringOr("name", "?"), lw - 200), lx + 31, ry + 4, isCurrent ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            String catName = WaypointData.CATEGORY_NAMES[Math.max(0, Math.min(2, cat))];
            String info = catName + "  ·  " + t.getStringOr("dim", "");
            if (t.getBooleanOr("sameDim", false) && mc.player != null) {
                double dist = Math.sqrt(mc.player.distanceToSqr(t.getIntOr("x", 0), t.getIntOr("y", 0), t.getIntOr("z", 0)));
                info += "  ·  " + Math.round(dist) + " blocs";
            }
            g.text(font, Ui.fit(info, lw - 200), lx + 31, ry + 14, 0xFF8A7FA0, false);
            int minLevel = t.getIntOr("minLevel", 1);
            String lv = "Niv. " + minLevel;
            int lvw = font.width(lv) + 10;
            boolean ok = level >= minLevel;
            Ui.rounded(g, lx + lw - 96 - lvw, ry + 6, lvw, 12, 4, ok ? 0x603A8A4A : 0x60802A2A);
            g.text(font, lv, lx + lw - 91 - lvw, ry + 8, ok ? Ui.GREEN : 0xFFE07070, false);
            boolean can = !isCurrent && ok;
            String id = t.getStringOr("id", "");
            goldButton(g, lx + lw - 86, ry + 3, 80, 19, isCurrent ? "Vous êtes ici" : "Voyager", can, () -> {
                ClientNet.send(new Payloads.Teleport(id));
                onClose();
            });
        }
        if (shown.size() > visible) {
            int trackH = visible * rowH - 3, th = Math.max(12, trackH * visible / shown.size());
            int tyy = listTop + 5 + (trackH - th) * offset / Math.max(1, shown.size() - visible);
            Ui.rounded(g, left + pw - 15, listTop + 5, 3, trackH, 1, 0x60100B20);
            Ui.rounded(g, left + pw - 15, tyy, 3, th, 1, Ui.GOLD);
        }
        g.centeredText(font, Component.literal("Explorez le monde pour activer de nouveaux points de passage."), left + pw / 2, top + ph - 16, Ui.MUTED);
    }
}
