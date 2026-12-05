package com.mmorpg.client.screen;

import com.mmorpg.client.ArchitectClient;
import com.mmorpg.client.ArchitectClient.Tool;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.server.ArchitectTool;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Menu de l'atelier d'architecte (touche O, baguette en main) : outil, forme, taille, bloc, operations de la selection. */
public final class ArchitectScreen extends MmoScreen {
    private static final int COLS = 12;
    private EditBox search;
    private String lastQuery;
    private final List<Block> results = new ArrayList<>();
    /** Vrai : la recherche choisit le filtre de « Remplacer » au lieu du bloc actif. */
    private boolean pickFilter;

    public ArchitectScreen() {
        super("Atelier d'architecte");
    }

    @Override
    protected boolean compact() {
        return true;
    }

    @Override
    protected int panelWidth() {
        return Math.min(this.width - 12, 440);
    }

    @Override
    protected int panelHeight() {
        return Math.min(this.height - 12, 320);
    }

    @Override
    protected void init() {
        super.init();
        search = new EditBox(this.font, left + 112, top + 118, pw - 124, 16, Component.literal("Recherche"));
        search.setMaxLength(48);
        search.setHint(Component.literal("Chercher un bloc (nom ou identifiant)…"));
        this.addRenderableWidget(search);
        lastQuery = null;
    }

    private void refresh() {
        String q = search.getValue().trim().toLowerCase(Locale.ROOT);
        if (q.equals(lastQuery)) return;
        lastQuery = q;
        results.clear();
        for (Block block : BuiltInRegistries.BLOCK) {
            if (block == Blocks.AIR || block.asItem() == net.minecraft.world.item.Items.AIR) continue;
            String id = BuiltInRegistries.BLOCK.getKey(block).toString();
            if (q.isEmpty() || id.contains(q) || block.getName().getString().toLowerCase(Locale.ROOT).contains(q)) {
                results.add(block);
                if (results.size() >= COLS * 2) break;
            }
        }
    }

    private static int section(GuiGraphicsExtractor g, net.minecraft.client.gui.Font f, String title, int x, int y) {
        g.text(f, title, x, y, Ui.GOLD, false);
        return y + 11;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        refresh();
        Ui.frame(g, left, top, pw, ph, Ui.GOLD, false);
        g.centeredText(font, Component.literal("ATELIER D'ARCHITECTE"), left + pw / 2, top + 8, Ui.GOLD);
        int x0 = left + 12, inner = pw - 24, y = top + 24;

        // outils
        y = section(g, font, "Outil", x0, y);
        var tools = Tool.values();
        int tw = (inner - 4 * (tools.length - 1)) / tools.length;
        for (int i = 0; i < tools.length; i++) {
            Tool t = tools[i];
            button(g, x0 + i * (tw + 4), y, tw, 16, t.label, ArchitectClient.tool != t, t.color, () -> ArchitectClient.tool = t);
        }
        y += 22;

        // forme et taille
        y = section(g, font, "Pinceau", x0, y);
        var shapes = ArchitectTool.Shape.values();
        for (int i = 0; i < shapes.length; i++) {
            var s = shapes[i];
            button(g, x0 + i * 68, y, 64, 16, ArchitectClient.SHAPE_LABELS[i], ArchitectClient.shape != s, Ui.GOLD, () -> ArchitectClient.shape = s);
        }
        int sx = x0 + 3 * 68 + 6;
        button(g, sx, y, 16, 16, "-", ArchitectClient.radius > 0, 0xFF6A2A2A, () -> ArchitectClient.radius = Math.max(0, ArchitectClient.radius - (hasShift() ? 5 : 1)));
        g.centeredText(font, Component.literal("Taille " + ArchitectClient.radius), sx + 46, y + 4, Ui.TEXT);
        button(g, sx + 76, y, 16, 16, "+", ArchitectClient.radius < ArchitectTool.MAX_RADIUS, 0xFF2A6A2A, () -> ArchitectClient.radius = Math.min(ArchitectTool.MAX_RADIUS, ArchitectClient.radius + (hasShift() ? 5 : 1)));
        button(g, sx + 98, y, x0 + inner - sx - 98, 16, ArchitectClient.surface ? "Peinture : surface" : "Peinture : volume", true, Ui.GOLD,
                () -> ArchitectClient.surface = !ArchitectClient.surface);
        y += 22;

        // bloc actif et filtre
        y = section(g, font, "Blocs", x0, y);
        Ui.itemBox(g, font, ArchitectClient.icon(ArchitectClient.block), x0, y, 20);
        g.text(font, Ui.fit("Actif : " + ArchitectClient.name(ArchitectClient.block), inner / 2 - 30), x0 + 24, y + 6, pickFilter ? Ui.MUTED : Ui.TEXT, false);
        click(x0, y, inner / 2, 20, () -> pickFilter = false);
        int fx = x0 + inner / 2;
        Ui.itemBox(g, font, ArchitectClient.icon(ArchitectClient.filter), fx, y, 20);
        g.text(font, Ui.fit("À remplacer : " + ArchitectClient.name(ArchitectClient.filter), inner / 2 - 30), fx + 24, y + 6, pickFilter ? Ui.TEXT : Ui.MUTED, false);
        click(fx, y, inner / 2, 20, () -> pickFilter = true);
        Ui.border(g, (pickFilter ? fx : x0) - 2, y - 2, inner / 2, 24, Ui.GOLD);
        y += 26;
        g.text(font, pickFilter ? "Choix : à remplacer" : "Choix : bloc actif", x0, y + 4, Ui.MUTED, false);
        search.setX(x0 + 100);
        search.setY(y);
        search.setWidth(inner - 100);
        y += 20;
        int cell = Math.min(22, (inner - (COLS - 1) * 2) / COLS);
        for (int i = 0; i < results.size(); i++) {
            Block block = results.get(i);
            int cx = x0 + (i % COLS) * (cell + 2), cy = y + (i / COLS) * (cell + 2);
            Ui.itemBox(g, font, new ItemStack(block.asItem()), cx, cy, cell);
            String id = BuiltInRegistries.BLOCK.getKey(block).toString();
            click(cx, cy, cell, cell, () -> {
                if (pickFilter) ArchitectClient.filter = id;
                else ArchitectClient.block = id;
            });
            if (Ui.in(mx, my, cx, cy, cell, cell)) tooltip(g, List.of(block.getName(), Component.literal(id).withColor(Ui.MUTED)));
        }
        y += 2 * (cell + 2) + 6;

        // opérations de la sélection
        String sel = ArchitectClient.a != null && ArchitectClient.b != null
                ? (Math.abs(ArchitectClient.a.getX() - ArchitectClient.b.getX()) + 1) + "×" + (Math.abs(ArchitectClient.a.getY() - ArchitectClient.b.getY()) + 1) + "×" + (Math.abs(ArchitectClient.a.getZ() - ArchitectClient.b.getZ()) + 1)
                : "aucune";
        y = section(g, font, "Sélection (" + sel + ")", x0, y);
        String[][] ops = {{"fill", "Remplir"}, {"clear", "Vider"}, {"walls", "Murs"}, {"shell", "Contour"}, {"replace", "Remplacer"}, {"copy", "Copier"}, {"deselect", "Effacer"}};
        int ow = (inner - 4 * (ops.length - 1)) / ops.length;
        boolean hasSel = ArchitectClient.a != null && ArchitectClient.b != null;
        for (int i = 0; i < ops.length; i++) {
            String id = ops[i][0];
            boolean destructive = id.equals("clear") || id.equals("deselect");
            button(g, x0 + i * (ow + 4), y, ow, 16, ops[i][1], hasSel, destructive ? 0xFF8A3A3A : 0xFF3A8A4A, () -> {
                var d = new net.minecraft.nbt.CompoundTag();
                d.putString("block", ArchitectClient.block);
                d.putString("filter", ArchitectClient.filter);
                ArchitectClient.send(id, d);
            });
        }
        y += 22;

        // collage et historique
        y = section(g, font, "Collage et historique", x0, y);
        int bw = (inner - 12) / 4;
        button(g, x0, y, bw, 16, "Rotation " + ArchitectClient.rotation * 90 + "°", true, 0xFFC08CFF, () -> ArchitectClient.rotation = (ArchitectClient.rotation + 1) & 3);
        button(g, x0 + bw + 4, y, bw, 16, ArchitectClient.skipAir ? "Air ignoré" : "Air collé", true, 0xFFC08CFF, () -> ArchitectClient.skipAir = !ArchitectClient.skipAir);
        button(g, x0 + 2 * (bw + 4), y, bw, 16, "Annuler (" + ArchitectClient.undo + ")", ArchitectClient.undo > 0, Ui.GOLD, () -> ArchitectClient.send("undo", null));
        button(g, x0 + 3 * (bw + 4), y, bw, 16, "Refaire (" + ArchitectClient.redo + ")", ArchitectClient.redo > 0, Ui.GOLD, () -> ArchitectClient.send("redo", null));
        y += 22;

        if (!ArchitectClient.message.isEmpty()) g.text(font, Ui.fit(ArchitectClient.message, inner), x0, Math.min(y, top + ph - 12), Ui.GOLD_LIGHT, false);
    }

    private boolean hasShift() {
        return minecraft != null && minecraft.hasShiftDown();
    }
}
