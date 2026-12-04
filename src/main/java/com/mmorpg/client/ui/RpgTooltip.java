package com.mmorpg.client.ui;

import com.mmorpg.item.ItemTooltips;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.Rarity;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipComponent;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.inventory.tooltip.TooltipComponent;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.client.Minecraft;

import java.util.ArrayList;
import java.util.List;

/**
 * Infobulle d'objet entierement dessinee par le mod (meme direction artistique que les ecrans : panneau violet sombre,
 * filets, pastilles arrondies, cadre a la couleur de la rarete). Remplace toutes les lignes vanilla (attributs,
 * identifiant, nombre de composants).
 */
public final class RpgTooltip implements ClientTooltipComponent {
    /** Donnee portee par l'element de tooltip (enregistre cote client dans TooltipEvents). */
    public record Data(ItemStack stack) implements TooltipComponent {
    }

    private interface Block {
        int height();

        void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w);
    }

    private static final int PAD = 7;
    private static final int MIN_W = 168;
    private static final int MAX_W = 236;
    private static final int GAP = 5;

    private final ItemStack stack;
    private final int rarityRgb;
    private final int contentW;
    private final int totalH;
    private final List<Block> blocks = new ArrayList<>();
    private final Component name;
    private Component subLine;

    public RpgTooltip(Data data) {
        this.stack = data.stack();
        Font f = Ui.font();
        ItemTooltips.Card card = stack.getItem() instanceof ItemTooltips.HasCard hc ? hc.tooltipCard(stack) : null;
        List<Component> raw = new ArrayList<>();
        if (card == null) {
            try {
                stack.getItem().appendHoverText(stack, Item.TooltipContext.of(Minecraft.getInstance().level, Minecraft.getInstance().player),
                        TooltipDisplay.DEFAULT, raw::add, TooltipFlag.NORMAL);
            } catch (RuntimeException ignored) {
                // une infobulle ne doit jamais faire planter l'affichage
            }
        }
        this.name = stack.getHoverName();
        int rgb = 0xB9ABCF;
        if (card != null) {
            rgb = card.rarity.rgb();
            subLine = ItemTooltips.rarityLine(card.rarity, card.kind);
        } else if (!raw.isEmpty() && raw.get(0).getString().startsWith("◆")) {
            subLine = raw.remove(0);
            rgb = firstColor(subLine, rgb);
        }
        this.rarityRgb = rgb;
        int need = f.width(name) + 40;
        if (subLine != null) need = Math.max(need, f.width(subLine) + 40);
        int w = Math.max(MIN_W, Math.min(MAX_W, need));
        if (card != null) {
            for (ItemTooltips.Row r : card.stats) need = Math.max(need, 60 + f.width(r.label()));
            w = Math.max(w, Math.min(MAX_W, need));
        }
        this.contentW = w;

        blocks.add(header(card));
        if (card != null) buildCard(card, f);
        else buildLines(raw, f);
        int h = 0;
        for (Block b : blocks) h += b.height();
        this.totalH = h + PAD * 2;
    }

    private static int firstColor(Component c, int fallback) {
        var color = c.getStyle().getColor();
        if (color != null) return color.getValue();
        for (Component s : c.getSiblings()) {
            var cc = s.getStyle().getColor();
            if (cc != null) return cc.getValue();
        }
        return fallback;
    }

    // ---- blocs ----

    private Block header(ItemTooltips.Card card) {
        final boolean hasSub = subLine != null;
        return new Block() {
            public int height() {
                return 30;
            }

            public void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w) {
                Ui.itemBox(g, f, stack, x, y, 28);
                Ui.border(g, x, y, 28, 28, Ui.withAlpha(rarityRgb, 0xB0));
                int tx = x + 34;
                int ny = hasSub ? y + 3 : y + 10;
                g.text(f, name, tx, ny, 0xFFFFFFFF, true);
                if (hasSub) g.text(f, subLine, tx, y + 16, 0xFFFFFFFF, false);
            }
        };
    }

    private Block gap(int h) {
        return new Block() {
            public int height() {
                return h;
            }

            public void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w) {
            }
        };
    }

    private Block divider() {
        return new Block() {
            public int height() {
                return GAP * 2 + 1;
            }

            public void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w) {
                g.fill(x, y + GAP, x + w, y + GAP + 1, Ui.LINE);
                Ui.diamond(g, x + w / 2, y + GAP, 2, Ui.withAlpha(rarityRgb, 0xC0));
            }
        };
    }

    private Block chips(List<String> texts, List<Integer> colors) {
        return new Block() {
            public int height() {
                return 15;
            }

            public void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w) {
                int cx = x;
                for (int i = 0; i < texts.size(); i++) {
                    int tw = f.width(texts.get(i)) + 10;
                    int col = 0xFF000000 | colors.get(i);
                    Ui.rounded(g, cx, y, tw, 13, 5, Ui.withAlpha(Ui.mix(0xFF140F22, col, 0.18f), 0xE0));
                    Ui.roundedOutline(g, cx, y, tw, 13, 5, Ui.withAlpha(col, 0x70));
                    g.text(f, texts.get(i), cx + 5, y + 3, col, false);
                    cx += tw + 4;
                }
            }
        };
    }

    private Block rows(List<ItemTooltips.Row> rows, boolean affix) {
        return new Block() {
            public int height() {
                return rows.size() * 11;
            }

            public void draw(GuiGraphicsExtractor g, Font f, int x, int y, int w) {
                int col = 0;
                for (ItemTooltips.Row r : rows) col = Math.max(col, f.width(r.value()));
                col += 6;
                int yy = y;
                for (ItemTooltips.Row r : rows) {
                    int c = 0xFF000000 | r.color();
                    Ui.diamond(g, x + 3, yy + 4, affix ? 3 : 2, Ui.withAlpha(c, affix ? 0xFF : 0xA0));
                    g.text(f, r.value(), x + 10, yy, c, false);
                    g.text(f, r.label(), x + 10 + col, yy, affix ? c : 0xFFD8D0E8, false);
                    yy += 11;
                }
            }
        };
    }

    private Block wrapped(Component line, int indent, int accent) {
        Font f = Ui.font();
        List<FormattedCharSequence> parts = f.split(line, contentW - indent);
        return new Block() {
            public int height() {
                return parts.size() * 10;
            }

            public void draw(GuiGraphicsExtractor g, Font f2, int x, int y, int w) {
                if (accent != 0) g.fill(x, y, x + 2, y + parts.size() * 10 - 1, accent);
                int yy = y;
                for (FormattedCharSequence p : parts) {
                    g.text(f2, p, x + indent, yy, 0xFFFFFFFF, false);
                    yy += 10;
                }
            }
        };
    }

    private void buildCard(ItemTooltips.Card c, Font f) {
        blocks.add(gap(GAP));
        List<String> chipText = new ArrayList<>();
        List<Integer> chipColor = new ArrayList<>();
        if (c.playerClass != PlayerClass.NONE) {
            chipText.add(c.playerClass.label);
            chipColor.add(c.classOk ? c.playerClass.color & 0xFFFFFF : 0xFF6B6B);
        } else {
            chipText.add("Toutes classes");
            chipColor.add(0x6AE06A);
        }
        chipText.add("Niv. " + c.level);
        chipColor.add(c.levelOk ? 0x6AE06A : 0xFF6B6B);
        if (c.upgrade > 0) {
            chipText.add("+" + c.upgrade + " · +" + c.upgradePct + " %");
            chipColor.add(0xFFD040);
        }
        blocks.add(chips(chipText, chipColor));
        for (Component p : c.pvp) blocks.add(wrapped(p, 0, 0));
        if (!c.stats.isEmpty() || !c.affixes.isEmpty()) blocks.add(divider());
        if (!c.stats.isEmpty()) blocks.add(rows(c.stats, false));
        if (!c.affixes.isEmpty()) {
            if (!c.stats.isEmpty()) blocks.add(gap(3));
            blocks.add(rows(c.affixes, true));
        }
        if (c.reforge != null) blocks.add(wrapped(Component.literal("⟳ " + c.reforge).withColor(0xC7A6FF), 0, 0));
        if (c.bossLock) blocks.add(wrapped(Component.literal("☠ Lié à un boss · trophée à la Forge").withColor(0xFF9C2A), 0, 0));
        for (Component e : c.extras) blocks.add(wrapped(e, 0, 0));
        if (c.setName != null) {
            blocks.add(divider());
            blocks.add(wrapped(Component.literal("Set « " + c.setName + " » (" + c.setCount + "/4)").withColor(0xE2B85A), 0, 0));
            blocks.add(wrapped(Component.literal("(2) " + c.set2).withColor(c.setCount >= 2 ? 0x6AE06A : 0x9A9488), 0, 0));
            blocks.add(wrapped(Component.literal("(4) " + c.set4).withColor(c.setCount >= 4 ? 0x6AE06A : 0x9A9488), 0, 0));
        }
        if (c.lore != null && !c.lore.isEmpty()) {
            blocks.add(divider());
            blocks.add(wrapped(Component.literal("« " + c.lore + " »").withColor(0xB9ABCF).withStyle(s -> s.withItalic(true)), 6, Ui.withAlpha(rarityRgb, 0xA0)));
        }
        if (c.creator != null) {
            blocks.add(gap(3));
            blocks.add(wrapped(Component.literal("Forgé par " + c.creator).withColor(0x9A9488).withStyle(s -> s.withItalic(true)), 0, 0));
        }
    }

    private void buildLines(List<Component> raw, Font f) {
        if (!raw.isEmpty()) blocks.add(divider());
        for (Component line : raw) {
            if (line.getString().isBlank()) {
                blocks.add(gap(4));
                continue;
            }
            blocks.add(wrapped(line, 0, 0));
        }
    }

    // ---- ClientTooltipComponent ----

    @Override
    public int getWidth(Font font) {
        return contentW + PAD * 2;
    }

    @Override
    public int getHeight(Font font) {
        return totalH + 2;
    }

    @Override
    public void extractText(GuiGraphicsExtractor g, Font font, int x, int y) {
        int w = getWidth(font);
        int h = totalH;
        int rgb = 0xFF000000 | rarityRgb;
        // ombre, fond, bandeau d'en-tete teinte, filet et cadre a la couleur de la rarete
        Ui.rounded(g, x, y + 2, w, h, 8, 0x40050010);
        Ui.rounded(g, x, y, w, h, 8, 0xF2191228);
        Ui.rounded(g, x + 1, y + 1, w - 2, 38, 7, Ui.withAlpha(rgb, 0x22));
        Ui.roundedOutline(g, x, y, w, h, 8, Ui.withAlpha(rgb, 0xD0));
        Ui.roundedOutline(g, x + 1, y + 1, w - 2, h - 2, 7, 0x40000000);
        g.fill(x + 10, y, x + w - 10, y + 2, rgb);
        int yy = y + PAD;
        for (Block b : blocks) {
            b.draw(g, font, x + PAD, yy, contentW);
            yy += b.height();
        }
    }
}
