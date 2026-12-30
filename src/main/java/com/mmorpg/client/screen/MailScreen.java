package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.economy.Auction;
import com.mmorpg.economy.Mail;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.RegistryOps;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/** Boite aux lettres : relever son courrier (or et objets) et ecrire une lettre a un joueur avec de l'or et jusqu'a quatre objets. */
public class MailScreen extends MmoScreen {
    @Override protected String backdrop() { return "auction_header"; }

    private record Row(long id, String from, boolean system, String message, long gold, long sent, List<ItemStack> items) {
    }

    private static int tab = 0;
    private BlockPos pos;
    private final List<Row> rows = new ArrayList<>();
    private long wallet;
    private int inboxPage;
    private EditBox to, message, gold;
    private final List<Integer> picked = new ArrayList<>();
    private int inventoryPage;

    public MailScreen(CompoundTag data) {
        super("Boîte aux lettres");
        receive(data);
    }

    public void previewTab(int value) {
        tab = Math.clamp(value, 0, 1);
    }

    public void receive(CompoundTag data) {
        this.pos = BlockPos.of(data.getLongOr("pos", 0));
        this.wallet = data.getLongOr("wallet", 0);
        rows.clear();
        var level = Minecraft.getInstance().level;
        if (level == null) return;
        RegistryOps<Tag> ops = RegistryOps.create(NbtOps.INSTANCE, level.registryAccess());
        ListTag list = data.getListOrEmpty("letters");
        for (int i = 0; i < list.size(); i++) {
            CompoundTag e = list.getCompoundOrEmpty(i);
            List<ItemStack> items = new ArrayList<>();
            ListTag its = e.getListOrEmpty("items");
            for (int k = 0; k < its.size(); k++) items.add(ItemStack.OPTIONAL_CODEC.parse(ops, its.get(k)).result().orElse(ItemStack.EMPTY));
            rows.add(new Row(e.getLongOr("id", 0), e.getStringOr("from", "?"), e.getBooleanOr("system", false), e.getStringOr("message", ""),
                    e.getLongOr("gold", 0), e.getLongOr("sent", 0), items));
        }
    }

    @Override
    protected int designHeight() { return 290; }

    private long selectedId = -1;

    @Override
    protected void init() {
        super.init();
        to = field("Pseudo du destinataire", 16);
        gold = field("0", 9);
        gold.setTextColor(0xFFFFD040);
        gold.setResponder(s -> {
            if (!s.matches("\\d*")) gold.setValue(s.replaceAll("\\D", ""));
        });
        message = field("Votre message (140 caractères)", Mail.MESSAGE_MAX);
    }

    private EditBox field(String hint, int max) {
        EditBox e = new EditBox(this.font, left, top, 100, 10, Component.literal(hint));
        e.setBordered(false);
        e.setHint(Component.literal(hint).withColor(0xFF8A7FA0));
        e.setMaxLength(max);
        this.addRenderableWidget(e);
        return e;
    }

    /** Champ de saisie dans un cadre arrondi (le texte vanilla est replace dedans). */
    private void fieldFrame(GuiGraphicsExtractor g, EditBox e, int x, int y, int w, String label) {
        g.text(font, label, x, y, Ui.GOLD, false);
        boolean focus = e.isFocused();
        Ui.rounded(g, x, y + 10, w, 18, 6, 0xC0120C1E);
        Ui.roundedOutline(g, x, y + 10, w, 18, 6, focus ? Ui.GOLD : 0xFF3B3350);
        e.setX(x + 6);
        e.setY(y + 15);
        e.setWidth(w - 12);
        click(x, y + 10, w, 18, () -> setFocused(e));
    }

    private void send(int action, long amount, String text) {
        ClientNet.send(new Payloads.ServiceAction(Payloads.ServiceAction.MAIL, action, amount, text, 0, pos));
    }

    private static String ago(long sent) {
        long m = Math.max(0, System.currentTimeMillis() - sent) / 60_000L;
        if (m < 60) return "il y a " + Math.max(1, m) + " min";
        if (m < 1440) return "il y a " + m / 60 + " h";
        return "il y a " + m / 1440 + " j";
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.headerBand(g, left, top, pw, 44);
        Ui.title(g, left + pw / 2, top + 7, "BOÎTE AUX LETTRES", Ui.GOLD_LIGHT);
        g.centeredText(font, Component.literal("Courrier des aventuriers d'Aeloria"), left + pw / 2, top + 18, Ui.MUTED);
        Ui.walletChip(g, wallet, left + pw - 8, top + 6);
        String[] names = {"Courrier reçu (" + rows.size() + ")", "Écrire une lettre"};
        ItemStack[] icons = {new ItemStack(net.minecraft.world.item.Items.PAPER), new ItemStack(net.minecraft.world.item.Items.WRITABLE_BOOK)};
        int tx = left + 8;
        for (int i = 0; i < 2; i++) {
            final int t = i;
            int w = Ui.tabPill(g, tx, top + 29, names[i], icons[i], tab == i, mouseX, mouseY);
            click(tx, top + 29, w, 16, () -> tab = t);
            tx += w + 4;
        }
        to.visible = gold.visible = message.visible = tab == 1;
        if (tab == 0) renderInbox(g);
        else renderWrite(g);
    }

    private Row selectedRow() {
        for (Row r : rows) if (r.id == selectedId) return r;
        return rows.isEmpty() ? null : rows.get(0);
    }

    private void renderInbox(GuiGraphicsExtractor g) {
        boolean any = !rows.isEmpty();
        long allGold = 0;
        int allItems = 0;
        for (Row r : rows) { allGold += r.gold; for (ItemStack s : r.items) if (!s.isEmpty()) allItems++; }
        String claimAll = any ? "Tout récupérer" : "Rien à récupérer";
        int cw = font.width(claimAll) + 20;
        goldButton(g, left + pw - 8 - cw, top + 28, cw, 17, claimAll, any, () -> send(Mail.ACT_CLAIM_ALL, 0, ""));
        int y0 = top + 52, bottom = top + ph - 8;
        int dW = Math.min(190, pw * 2 / 5), lx = left + 8, lw = pw - 16 - dW - 6, dx = lx + lw + 6;
        Ui.inset(g, lx, y0, lw, bottom - y0);
        String sum = any ? Ui.gold(allGold) + " or · " + allItems + " obj." : "";
        Ui.header(g, lx + 5, y0 + 6, lw - 18 - font.width(sum), "LETTRES");
        if (any) g.text(font, sum, lx + lw - 6 - font.width(sum), y0 + 6, 0xFF8A7FA0, false);
        int ch = 30, ly = y0 + 19, fit = Math.max(1, (bottom - 22 - ly) / ch);
        int pages = Math.max(1, (rows.size() + fit - 1) / fit);
        inboxPage = Math.clamp(inboxPage, 0, pages - 1);
        Row sel = selectedRow();
        if (rows.isEmpty()) {
            Ui.smallItem(g, new ItemStack(net.minecraft.world.item.Items.PAPER), lx + lw / 2 - 8, y0 + 50, 16);
            g.centeredText(font, Component.literal("Votre boîte aux lettres est vide."), lx + lw / 2, y0 + 72, Ui.MUTED);
        }
        for (int i = inboxPage * fit; i < Math.min(rows.size(), (inboxPage + 1) * fit); i++) {
            Row r = rows.get(i);
            int x = lx + 3, y = ly + (i - inboxPage * fit) * ch, w = lw - 6, h = ch - 3;
            boolean on = sel != null && r.id == sel.id, hov = hovered(x, y, w, h);
            int accent = r.system ? Ui.GOLD : 0xFF62A8FF;
            Ui.rounded(g, x, y, w, h, 5, on ? 0xE0382550 : hov ? 0xC02C1F42 : 0x70221738);
            if (on) Ui.roundedOutline(g, x, y, w, h, 5, Ui.GOLD);
            g.fill(x + 1, y + 4, x + 3, y + h - 4, accent);
            Ui.itemBox(g, font, new ItemStack(r.system ? net.minecraft.world.item.Items.NETHER_STAR : net.minecraft.world.item.Items.PAPER), x + 6, y + 2, h - 4);
            int nx = x + h + 6;
            String ag = ago(r.sent);
            g.text(font, Ui.fit(r.from, w - (nx - x) - font.width(ag) - 10), nx, y + 3, r.system ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            g.text(font, ag, x + w - 5 - font.width(ag), y + 3, 0xFF6E6486, false);
            StringBuilder att = new StringBuilder();
            if (r.gold > 0) att.append(Ui.gold(r.gold)).append(" or");
            int n = 0;
            for (ItemStack s : r.items) if (!s.isEmpty()) n++;
            if (n > 0) att.append(att.length() > 0 ? " · " : "").append(n).append(" objet").append(n > 1 ? "s" : "");
            String line = att.length() > 0 ? att.toString() : r.message;
            g.text(font, Ui.fit(line, w - (nx - x) - 6), nx, y + 14, att.length() > 0 ? 0xFFFFD040 : 0xFF8A7FA0, false);
            final long id = r.id;
            click(x, y, w, h, () -> selectedId = id);
        }
        int py = bottom - 17;
        button(g, lx + 4, py, 22, 14, "‹", inboxPage > 0, 0xFF6A5A9A, () -> inboxPage--);
        g.centeredText(font, Component.literal("Page " + (inboxPage + 1) + " / " + pages), lx + lw / 2, py + 3, Ui.MUTED);
        button(g, lx + lw - 26, py, 22, 14, "›", inboxPage + 1 < pages, 0xFF6A5A9A, () -> inboxPage++);
        // lettre ouverte
        Ui.inset(g, dx, y0, dW, bottom - y0);
        if (sel == null) {
            g.centeredText(font, Component.literal("Aucune lettre"), dx + dW / 2, y0 + 60, Ui.MUTED);
            return;
        }
        Ui.rounded(g, dx + 5, y0 + 5, dW - 10, 34, 6, 0x70382550);
        Ui.itemBox(g, font, new ItemStack(sel.system ? net.minecraft.world.item.Items.NETHER_STAR : net.minecraft.world.item.Items.PAPER), dx + 9, y0 + 9, 26);
        g.text(font, Ui.fit("De : " + sel.from, dW - 50), dx + 41, y0 + 12, sel.system ? Ui.GOLD_LIGHT : Ui.TEXT, false);
        g.text(font, ago(sel.sent), dx + 41, y0 + 24, 0xFF6E6486, false);
        int my = y0 + 46;
        if (!sel.message.isEmpty()) my += Ui.wrap(g, "« " + sel.message + " »", dx + 8, my, dW - 16, 0xFFD8CFE8) + 6;
        g.fill(dx + 8, my, dx + dW - 8, my + 1, Ui.LINE);
        my += 6;
        Ui.header(g, dx + 6, my, dW - 12, "PIÈCES JOINTES");
        my += 14;
        if (sel.gold > 0) {
            Ui.coin(g, dx + 8, my, 14);
            g.text(font, Ui.gold(sel.gold) + " or", dx + 26, my + 3, 0xFFFFD040, true);
            my += 18;
        }
        int ix = dx + 8;
        for (ItemStack s : sel.items) {
            if (s.isEmpty()) continue;
            Ui.rarityBox(g, s, ix, my, 22);
            if (hovered(ix, my, 22, 22)) g.setTooltipForNextFrame(font, s, mouseX, mouseY);
            ix += 26;
        }
        if (sel.gold <= 0 && sel.items.stream().allMatch(ItemStack::isEmpty)) g.text(font, "Aucune", dx + 8, my, 0xFF6E6486, false);
        final long id = sel.id;
        goldButton(g, dx + 6, bottom - 26, dW - 12, 20, "Récupérer", true, () -> send(Mail.ACT_CLAIM, id, ""));
    }

    private void renderWrite(GuiGraphicsExtractor g) {
        var player = Minecraft.getInstance().player;
        var bags = com.mmorpg.server.Backpacks.decode(com.mmorpg.client.ClientData.DATA.backpacks, player.level().registryAccess());
        int size = 36 + com.mmorpg.server.Backpacks.capacity(bags), invPages = (size + 35) / 36;
        inventoryPage = Math.clamp(inventoryPage, 0, invPages - 1);
        java.util.function.IntFunction<ItemStack> stackAt = slot -> slot < 36 ? player.getInventory().getItem(slot) : bags.getItem(slot - 34);
        int y0 = top + 52, bottom = top + ph - 8;
        int x0 = left + 8, cell = Math.min(24, (pw / 2 - 26) / 9), gw = 9 * cell + 12;
        // inventaire
        Ui.inset(g, x0, y0, gw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, gw - 10, "JOINDRE DES OBJETS  " + picked.size() + "/" + Mail.MAX_ITEMS);
        if (invPages > 1) {
            button(g, x0 + gw - 38, y0 + 3, 15, 13, "‹", inventoryPage > 0, Ui.GOLD, () -> inventoryPage--);
            button(g, x0 + gw - 21, y0 + 3, 15, 13, "›", inventoryPage + 1 < invPages, Ui.GOLD, () -> inventoryPage++);
        }
        int gy = y0 + 20;
        for (int i = 0; i < 36 && inventoryPage * 36 + i < size; i++) {
            int slot = inventoryPage == 0 ? (i < 27 ? i + 9 : i - 27) : inventoryPage * 36 + i;
            int sx = x0 + 6 + (i % 9) * cell, sy = gy + (i / 9) * cell + (i >= 27 && inventoryPage == 0 ? 4 : 0);
            ItemStack stack = stackAt.apply(slot);
            if (stack.isEmpty()) Ui.emptySlot(g, sx, sy, cell - 2);
            else Ui.rarityBox(g, stack, sx, sy, cell - 2);
            if (picked.contains(slot)) {
                Ui.roundedOutline(g, sx - 1, sy - 1, cell, cell, 5, Ui.GOLD_LIGHT);
                Ui.diamond(g, sx + cell - 5, sy + 3, 2, Ui.GOLD);
            }
            if (!stack.isEmpty()) {
                click(sx, sy, cell - 2, cell - 2, () -> {
                    if (picked.contains(slot)) picked.remove((Integer) slot);
                    else if (picked.size() < Mail.MAX_ITEMS) picked.add(slot);
                });
                if (hovered(sx, sy, cell - 2, cell - 2)) g.setTooltipForNextFrame(font, stack, mouseX, mouseY);
            }
        }
        int hy = gy + 4 * cell + 10;
        if (hy + 20 < bottom) Ui.wrap(g, "Cliquez sur un objet pour le joindre, recliquez pour le retirer.", x0 + 7, hy, gw - 14, 0xFF6E6486);
        // lettre
        int dx = x0 + gw + 6, dw = left + pw - 8 - dx;
        Ui.inset(g, dx, y0, dw, bottom - y0);
        Ui.header(g, dx + 5, y0 + 6, dw - 10, "VOTRE LETTRE");
        int fx = dx + 7, fw = dw - 14, half = (fw - 6) / 2;
        fieldFrame(g, to, fx, y0 + 20, half, "DESTINATAIRE");
        fieldFrame(g, gold, fx + half + 6, y0 + 20, fw - half - 6, "OR JOINT");
        fieldFrame(g, message, fx, y0 + 52, fw, "MESSAGE");
        int py = y0 + 86;
        Ui.header(g, fx - 2, py, fw + 2, "PIÈCES JOINTES");
        py += 14;
        int ix = fx;
        for (int i = 0; i < Mail.MAX_ITEMS; i++) {
            if (i < picked.size()) {
                ItemStack s = stackAt.apply(picked.get(i));
                Ui.rarityBox(g, s, ix, py, 24);
                final int slot = picked.get(i);
                click(ix, py, 24, 24, () -> picked.remove((Integer) slot));
                if (hovered(ix, py, 24, 24)) g.setTooltipForNextFrame(font, s, mouseX, mouseY);
            } else Ui.emptySlot(g, ix, py, 24);
            ix += 28;
        }
        long value = 0;
        try {
            value = gold.getValue().isEmpty() ? 0 : Long.parseLong(gold.getValue());
        } catch (NumberFormatException ignored) {
        }
        final long amount = value;
        int ry = py + 32;
        Ui.rounded(g, fx, ry, fw, 30, 6, 0x90221738);
        Ui.roundedOutline(g, fx, ry, fw, 30, 6, 0x887D659D);
        Ui.recapLine(g, fx + 5, ry + 5, fw - 10, "Or envoyé", Ui.gold(amount), amount > wallet ? Ui.RED : 0xFFFFD040);
        Ui.recapLine(g, fx + 5, ry + 17, fw - 10, "Il vous restera", Ui.gold(Math.max(0, wallet - amount)), 0xFF8A7FA0);
        String who = to.getValue().strip();
        boolean can = !who.isEmpty() && amount <= Mail.MAX_GOLD && amount <= wallet && (amount > 0 || !picked.isEmpty() || !message.getValue().isBlank());
        String label = can ? "Envoyer la lettre" : amount > wallet ? "Or insuffisant" : who.isEmpty() ? "Indiquez un destinataire" : "Ajoutez un contenu";
        goldButton(g, dx + 6, bottom - 26, dw - 12, 20, label, can, () -> {
            StringBuilder sel = new StringBuilder();
            for (int slot : picked) {
                if (sel.length() > 0) sel.append(',');
                sel.append(slot).append(':').append(Auction.saleFingerprint(stackAt.apply(slot), player.level().registryAccess()));
            }
            send(Mail.ACT_SEND, amount, who + Mail.SEP + message.getValue() + Mail.SEP + sel);
            picked.clear();
            gold.setValue("");
            message.setValue("");
        });
    }
}
