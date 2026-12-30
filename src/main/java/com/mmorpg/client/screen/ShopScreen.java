package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.config.ShopConfig;
import com.mmorpg.crafting.ForgeRecipes;
import com.mmorpg.economy.ShopPricing;
import com.mmorpg.item.RpgEquipment;
import com.mmorpg.item.RpgMaterialItem;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.rpg.Rarity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.ArrayList;
import java.util.List;

/** Boutique d'un marchand : achat d'articles et vente du butin contre de l'or. */
public class ShopScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    private final int npc;
    private final String npcName;
    private final ShopConfig shop;
    private boolean sellTab;
    private int scroll;

    public ShopScreen(CompoundTag data) {
        super("Marchand");
        this.npc = data.getIntOr("npc", -1);
        this.npcName = data.getStringOr("name", "Marchand");
        this.shop = ConfigManager.parseShop(data.getStringOr("shop", "{}"));
    }

    /** Ouvre directement l'onglet de vente. */
    public void showSellTab() {
        sellTab = true;
        scroll = 0;
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    private static int rarityColor(Item item) {
        if (item instanceof RpgEquipment eq) return eq.rpgDef().rarity().color;
        if (item instanceof RpgMaterialItem m) return m.rarity().color;
        return Rarity.COMMUN.color;
    }

    private int selected = 0;
    private ItemStack cardStack = ItemStack.EMPTY;
    private com.mmorpg.client.ui.RpgTooltip card;

    @Override
    protected int designHeight() { return 290; }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (com.mmorpg.client.screen.AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.headerBand(g, left, top, pw, 44);
        Ui.title(g, left + pw / 2, top + 7, npcName.toUpperCase(java.util.Locale.ROOT), Ui.GOLD_LIGHT);
        g.centeredText(font, Component.literal("Marchand d'Aeloria"), left + pw / 2, top + 18, Ui.MUTED);
        Ui.walletChip(g, ClientData.DATA.gold, left + pw - 8, top + 6);
        int tx = left + 8;
        tx += Ui.tabPill(g, tx, top + 29, "Acheter", new ItemStack(ModItems.PIECE_OR.get()), !sellTab, mouseX, mouseY) + 4;
        click(left + 8, top + 29, tx - left - 12, 16, () -> { sellTab = false; scroll = 0; });
        int sx = tx;
        tx += Ui.tabPill(g, tx, top + 29, "Vendre", new ItemStack(Items.CHEST), sellTab, mouseX, mouseY);
        click(sx, top + 29, tx - sx, 16, () -> { sellTab = true; scroll = 0; });
        if (sellTab) renderSell(g);
        else renderBuy(g);
    }

    private int drawCard(GuiGraphicsExtractor g, ItemStack stack, int x, int y, int w, int maxH) {
        if (card == null || !ItemStack.isSameItemSameComponents(stack, cardStack)) {
            cardStack = stack.copy();
            card = new com.mmorpg.client.ui.RpgTooltip(new com.mmorpg.client.ui.RpgTooltip.Data(cardStack));
        }
        int cw = card.getWidth(font), ch = card.getHeight(font);
        float k = Math.min(1f, Math.min(w / (float) cw, maxH / (float) ch));
        g.pose().pushMatrix();
        g.pose().translate(x + (w - cw * k) / 2f, y);
        g.pose().scale(k, k);
        card.extractText(g, font, 0, 0);
        g.pose().popMatrix();
        return Math.round(ch * k);
    }

    private void renderBuy(GuiGraphicsExtractor g) {
        int y0 = top + 52, bottom = top + ph - 8;
        int dW = Math.min(170, pw / 3), lx = left + 8, lw = pw - 16 - dW - 6, dx = lx + lw + 6;
        Ui.inset(g, lx, y0, lw, bottom - y0);
        Ui.header(g, lx + 5, y0 + 6, lw - 10, "ARTICLES  " + shop.buy.size());
        int rowH = 26, ly = y0 + 19;
        int visibleRows = Math.max(1, (bottom - 4 - ly) / rowH);
        scroll = Math.min(scroll, Math.max(0, shop.buy.size() - visibleRows));
        long gold = ClientData.DATA.gold;
        int level = ClientData.DATA.level;
        if (selected >= shop.buy.size()) selected = 0;
        for (int n = 0; n < visibleRows && scroll + n < shop.buy.size(); n++) {
            int i = scroll + n;
            ShopConfig.Offer o = shop.buy.get(i);
            Item item = ForgeRecipes.resolveItem(o.item);
            if (item == null || item == Items.AIR) continue;
            ItemStack stack = new ItemStack(item, o.count);
            int color = rarityColor(item), ry = ly + n * rowH, rx = lx + 3, rw = lw - 6 - (shop.buy.size() > visibleRows ? 4 : 0);
            boolean levelOk = level >= o.minLevel, sel = i == selected, hov = hovered(rx, ry, rw, rowH - 2);
            Ui.rounded(g, rx, ry, rw, rowH - 2, 5, sel ? 0xE0382550 : hov ? 0xC02C1F42 : (n % 2 == 0 ? 0x70221738 : 0x50221738));
            if (sel) Ui.roundedOutline(g, rx, ry, rw, rowH - 2, 5, Ui.GOLD);
            g.fill(rx + 1, ry + 4, rx + 3, ry + rowH - 6, color);
            Ui.rarityBox(g, stack, rx + 6, ry + 2, rowH - 6);
            int nx = rx + rowH + 4, pwid = font.width(Ui.gold(o.price)) + 14;
            g.text(font, Ui.fit(stack.getHoverName().getString(), rw - (nx - rx) - pwid - 8), nx, ry + 3, levelOk ? color : Ui.MUTED, false);
            String sub = (o.count > 1 ? "Lot de " + o.count : "À l'unité") + (o.minLevel > 1 ? " · niv. " + o.minLevel : "");
            g.text(font, sub, nx, ry + 14, levelOk ? 0xFF8A7FA0 : 0xFFD06A6A, false);
            Ui.priceTag(g, o.price, rx + rw - 5, ry + 8, gold >= o.price && levelOk ? 0xFFFFD040 : Ui.RED);
            final int index = i;
            click(rx, ry, rw, rowH - 2, () -> selected = index);
        }
        if (shop.buy.size() > visibleRows) {
            int bx = lx + lw - 5, track = bottom - 4 - ly;
            g.fill(bx, ly, bx + 2, ly + track, 0x60100B20);
            int th = Math.max(12, track * visibleRows / shop.buy.size()), ty = ly + (track - th) * scroll / Math.max(1, shop.buy.size() - visibleRows);
            Ui.rounded(g, bx - 1, ty, 4, th, 2, Ui.GOLD);
        }
        // fiche
        Ui.inset(g, dx, y0, dW, bottom - y0);
        if (shop.buy.isEmpty()) {
            g.centeredText(font, Component.literal("Rien à vendre aujourd'hui"), dx + dW / 2, y0 + 40, Ui.MUTED);
            return;
        }
        ShopConfig.Offer o = shop.buy.get(selected);
        Item item = ForgeRecipes.resolveItem(o.item);
        if (item == null || item == Items.AIR) return;
        ItemStack stack = new ItemStack(item, o.count);
        int foot = 64;
        drawCard(g, stack, dx + 4, y0 + 4, dW - 8, bottom - y0 - foot - 8);
        int fy = bottom - foot;
        g.fill(dx + 6, fy - 2, dx + dW - 6, fy - 1, Ui.LINE);
        boolean levelOk = level >= o.minLevel;
        g.text(font, "Prix", dx + 6, fy + 3, Ui.MUTED, false);
        Ui.priceTag(g, o.price, dx + dW - 6, fy + 3, gold >= o.price ? 0xFFFFD040 : Ui.RED);
        String need = !levelOk ? "Niveau " + o.minLevel + " requis" : gold >= o.price ? "Il vous restera " + Ui.gold(gold - o.price) : "Il manque " + Ui.gold(o.price - gold) + " or";
        g.text(font, Ui.fit(need, dW - 12), dx + 6, fy + 15, levelOk && gold >= o.price ? 0xFF8A7FA0 : 0xFFD06A6A, false);
        final int index = selected;
        int bw = (dW - 15) / 2;
        goldButton(g, dx + 6, fy + 30, bw, 18, "Acheter ×1", levelOk && gold >= o.price, () -> ClientNet.send(new Payloads.ShopAction(Payloads.ShopAction.BUY, index, 1, npc)));
        goldButton(g, dx + 9 + bw, fy + 30, bw, 18, "×5 · " + Ui.fmt(o.price * 5L), levelOk && gold >= (long) o.price * 5, 0xFF3AA05A,
                () -> ClientNet.send(new Payloads.ShopAction(Payloads.ShopAction.BUY, index, 5, npc)));
    }

    private void renderSell(GuiGraphicsExtractor g) {
        int x0 = left + 8, y0 = top + 52, bottom = top + ph - 8, w = pw - 16;
        Inventory inv = Minecraft.getInstance().player.getInventory();
        List<Integer> slots = new ArrayList<>();
        long total = 0;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            int pr = ShopPricing.sellPrice(inv.getItem(i), shop);
            if (pr > 0) { slots.add(i); total += (long) pr * inv.getItem(i).getCount(); }
        }
        Ui.inset(g, x0, y0, w, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, w - 150, "VOTRE BUTIN");
        String tl = "Valeur totale : ";
        int tvw = Ui.priceTag(g, total, x0 + w - 8, y0 + 6, 0xFF7CE08A);
        g.text(font, tl, x0 + w - 8 - tvw - font.width(tl), y0 + 6, Ui.MUTED, false);
        int rowH = 26, ly = y0 + 20;
        int visible = Math.max(1, (bottom - 4 - ly) / rowH);
        scroll = Math.min(scroll, Math.max(0, slots.size() - visible));
        if (slots.isEmpty()) {
            Ui.smallItem(g, new ItemStack(Items.BUNDLE), left + pw / 2 - 8, y0 + 40, 16);
            g.centeredText(font, Component.literal("Vous n'avez rien que le marchand souhaite acheter."), left + pw / 2, y0 + 62, Ui.MUTED);
            g.centeredText(font, Component.literal("Il rachète les matériaux, les équipements et certains minerais."), left + pw / 2, y0 + 74, 0xFF6E6486);
        }
        for (int i = 0; i < Math.min(visible, slots.size() - scroll); i++) {
            int slot = slots.get(i + scroll);
            ItemStack s = inv.getItem(slot);
            int price = ShopPricing.sellPrice(s, shop);
            int ry = ly + i * rowH, rx = x0 + 3, rw = w - 6;
            int color = rarityColor(s.getItem());
            boolean hov = hovered(rx, ry, rw, rowH - 2);
            Ui.rounded(g, rx, ry, rw, rowH - 2, 5, hov ? 0xC02C1F42 : (i % 2 == 0 ? 0x70221738 : 0x50221738));
            g.fill(rx + 1, ry + 4, rx + 3, ry + rowH - 6, color);
            Ui.rarityBox(g, s, rx + 6, ry + 2, rowH - 6);
            if (hov && mouseX < rx + rw - 150) g.setTooltipForNextFrame(font, s, mouseX, mouseY);
            int nx = rx + rowH + 4;
            g.text(font, Ui.fit(s.getHoverName().getString(), rw - 330), nx, ry + 3, color, false);
            g.text(font, Ui.gold(price) + " or / unité · ×" + s.getCount(), nx, ry + 14, 0xFF8A7FA0, false);
            Ui.priceTag(g, (long) price * s.getCount(), rx + rw - 150, ry + 8, 0xFFFFD040);
            button(g, rx + rw - 140, ry + 4, 58, 16, "Vendre 1", true, 0xFFE2B85A,
                    () -> ClientNet.send(new Payloads.ShopAction(Payloads.ShopAction.SELL, slot, 1, npc)));
            goldButton(g, rx + rw - 78, ry + 4, 74, 16, "Tout vendre", true,
                    () -> ClientNet.send(new Payloads.ShopAction(Payloads.ShopAction.SELL_ALL, slot, 0, npc)));
        }
    }
}
