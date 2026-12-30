package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.item.ItemTooltips;
import com.mmorpg.network.Payloads;
import com.mmorpg.pet.PetType;
import com.mmorpg.rpg.PlayerData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** Collection de familiers : invocation, niveau, experience et bonus. */
public class PetsScreen extends MenuScreen {
    @Override protected String backdrop() { return "mounts_pets_header"; }

    private static PetType selected = PetType.FEU_FOLLET;

    private final java.util.Map<PetType, com.mmorpg.entity.PetEntity> previews = new java.util.EnumMap<>(PetType.class);

    private void preview(GuiGraphicsExtractor g, PetType type, int x, int y, int size) { preview(g, type, x, y, size, null); }

    private void preview(GuiGraphicsExtractor g, PetType type, int x, int y, int size, float[] spin) {
        if (minecraft.level == null) return;
        var entity = previews.computeIfAbsent(type, t -> {
            var pet = new com.mmorpg.entity.PetEntity(com.mmorpg.registry.ModEntities.PET.get(), minecraft.level);
            pet.displayOnly(t, 155);
            return pet;
        });
        entity.tickCount = (int) (minecraft.level.getGameTime() % 100000);
        var renderer = minecraft.getEntityRenderDispatcher().getRenderer(entity);
        var state = renderer.createRenderState(entity, 1f);
        state.shadowPieces.clear();
        state.outlineColor = 0;
        float scale = size * (type == PetType.PHENIX ? .55f : type == PetType.DRAGONNET ? .60f : type == PetType.FEE || type == PetType.LOUP_SPECTRAL ? .65f : .85f);
        float center = type == PetType.DRAGONNET ? .65f : .48f;
        com.mmorpg.client.ui.Ui.entity(g, state, scale, new org.joml.Vector3f(0, center, 0),
                new org.joml.Quaternionf().rotateZ((float) Math.PI).rotateX(spin == null ? 0f : spin[1]).rotateY(spin == null ? 0f : spin[0]), null, x, y, x + size, y + size);
    }

    public PetsScreen() {
        super(Tab.FAMILIERS);
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        PlayerData d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        int owned = 0;
        for (PetType p : PetType.values()) if (d.petXp.containsKey(p.id)) owned++;
        PetType[] pets = PetType.values();
        int cols = 4, cell = 44, gw = cols * (cell + 4) + 8;
        Ui.inset(g, x0, y0, gw, bottom - y0);
        Ui.header(g, x0 + 6, y0 + 6, gw - 12, "COLLECTION  " + owned + " / " + pets.length);
        PetType hoverLabel = null;
        for (int i = 0; i < pets.length; i++) {
            PetType p = pets[i];
            int cx = x0 + 6 + (i % cols) * (cell + 4), cy = y0 + 20 + (i / cols) * (cell + 16);
            boolean has = d.petXp.containsKey(p.id), active = p.id.equals(d.activePet), on = p == selected, hov = hovered(cx, cy, cell, cell + 12);
            int rc = p.rarity.color;
            Ui.rounded(g, cx, cy, cell, cell + 12, 6, on ? 0xE0382550 : hov ? 0xC02C1F42 : 0xB5221738);
            Ui.rounded(g, cx + 2, cy + 2, cell - 4, cell - 4, 5, Ui.withAlpha(rc, has ? 0x40 : 0x18));
            Ui.roundedOutline(g, cx, cy, cell, cell + 12, 6, on ? Ui.GOLD : active ? 0xFF7CE08A : Ui.withAlpha(rc, has ? 0xC0 : 0x50));
            preview(g, p, cx + 3, cy + 2, cell - 6);
            if (hov) hoverLabel = p;
            if (!has) {
                Ui.rounded(g, cx + 1, cy + 1, cell - 2, cell + 10, 5, 0x80000000);
                g.centeredText(font, Component.literal("?"), cx + cell / 2, cy + cell / 2 - 4, 0xFF8A7FA0);
                g.centeredText(font, Component.literal("Inconnu"), cx + cell / 2, cy + cell + 1, 0xFF6E6486);
            } else g.centeredText(font, Component.literal("Niv. " + d.petLevel(p.id)), cx + cell / 2, cy + cell + 1, active ? 0xFF7CE08A : Ui.TEXT);
            if (active) Ui.diamond(g, cx + cell - 6, cy + 6, 2, 0xFF7CE08A);
            final PetType pt = p;
            click(cx, cy, cell, cell + 12, () -> selected = pt);
        }
        int hy = y0 + 20 + ((pets.length + cols - 1) / cols) * (cell + 16) + 2;
        if (hy + 24 < bottom) Ui.wrap(g, "Obtenez des œufs sur les boss ou fabriquez-les à la Forge.", x0 + 8, hy, gw - 16, 0xFF8A7FA0);

        // ------------------------------------------------ fiche
        int dx = x0 + gw + 6, dw = left + pw - 8 - dx;
        Ui.inset(g, dx, y0, dw, bottom - y0);
        PetType p = selected;
        int rc = p.rarity.color;
        boolean has = d.petXp.containsKey(p.id);
        int pv = 72;
        Ui.rounded(g, dx + 6, y0 + 6, pv, pv, 7, Ui.withAlpha(rc, 0x30));
        Ui.roundedOutline(g, dx + 6, y0 + 6, pv, pv, 7, Ui.withAlpha(rc, 0xA0));
        float[] spin = spinZone("pet:" + p, dx + 6, y0 + 6, pv, pv);
        preview(g, p, dx + 8, y0 + 8, pv - 4, spin);
        int tx = dx + pv + 14;
        Ui.scaledText(g, p.label, tx, y0 + 10, 1.25f, rc, false);
        String rl = p.rarity.label;
        int tw = font.width(rl) + 12;
        Ui.rounded(g, tx, y0 + 25, tw, 12, 5, Ui.withAlpha(rc, 0x40));
        Ui.roundedOutline(g, tx, y0 + 25, tw, 12, 5, rc);
        g.text(font, rl, tx + 6, y0 + 27, rc, false);
        if (!has) g.text(font, "Familier non obtenu", tx, y0 + 43, 0xFFD06A6A, false);
        else if (p.id.equals(d.activePet)) g.text(font, "Familier actif", tx, y0 + 43, 0xFF7CE08A, false);
        g.text(font, "Glisser pour tourner", tx, y0 + 60, 0xFF6E6486, false);
        int ty = y0 + pv + 12;
        ty += Ui.wrap(g, p.description, dx + 8, ty, dw - 16, 0xFFD8CFE8) + 6;
        int level = has ? d.petLevel(p.id) : 1;
        if (has) {
            int xp = d.petXp.getOrDefault(p.id, 0);
            int cur = PetType.xpForLevel(level);
            int next = level >= PetType.MAX_LEVEL ? cur : PetType.xpForLevel(level + 1);
            float frac = level >= PetType.MAX_LEVEL ? 1 : (xp - cur) / (float) Math.max(1, next - cur);
            g.text(font, "Niveau " + level + " / " + PetType.MAX_LEVEL, dx + 8, ty, Ui.GOLD_LIGHT, false);
            Ui.bar(g, dx + 90, ty, dw - 98, 8, frac, 0xFFC080FF, 0xFF603090, level >= PetType.MAX_LEVEL ? "MAX" : (xp - cur) + " / " + (next - cur));
            ty += 14;
        }
        Ui.header(g, dx + 6, ty, dw - 12, "BONUS · " + d.playerClass.label.toUpperCase(java.util.Locale.ROOT));
        ty += 14;
        List<Component> lines = new ArrayList<>();
        ItemTooltips.statLines(p.bonusAt(level, d.playerClass), d.petBonusMultiplier(p.id), lines::add);
        int limit = bottom - (has ? 66 : 30);
        if (hovered(dx + 4, ty - 12, dw - 8, Math.max(12, limit - ty))) tooltip(g, lines);
        for (Component c : lines) {
            if (ty > limit) break;
            g.text(font, c, dx + 10, ty, 0xFFFFFFFF, false);
            ty += 10;
        }
        if (has) {
            Ui.bar(g, dx + 8, bottom - 52, dw - 16, 8, d.happiness(p.id) / 100f, 0xFF70CC60, 0xFF306030, "Bonheur : " + d.happiness(p.id) + " / 100");
            g.text(font, "Nourriture : clic droit en main", dx + 8, bottom - 40, 0xFF6E6486, false);
            boolean active = p.id.equals(d.activePet);
            goldButton(g, dx + 6, bottom - 26, dw - 12, 20, active ? "Renvoyer le familier" : "Invoquer", true, active ? 0xFF9A7A3A : Ui.GOLD,
                    () -> ClientNet.send(new Payloads.PetAction(active ? "" : p.id)));
        }
        if (hoverLabel != null) {
            String t = hoverLabel.label;
            int tw2 = font.width(t) + 10;
            int tx2 = Math.min(mx + 12, width - tw2 - 2);
            int tyy = Math.min(my + 16, height - 16);
            Ui.rounded(g, tx2, tyy, tw2, 14, 5, 0xF2191228);
            Ui.roundedOutline(g, tx2, tyy, tw2, 14, 5, hoverLabel.rarity.color);
            g.text(font, t, tx2 + 5, tyy + 3, hoverLabel.rarity.color, false);
        }
    }

    private static int rarityBg(PetType p) {
        return 0xFF000000 | ((p.rarity.color & 0xFEFEFE) >> 1) & 0xFF7F7F7F;
    }

}
