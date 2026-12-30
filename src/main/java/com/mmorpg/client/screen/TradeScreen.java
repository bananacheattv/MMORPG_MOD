package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.economy.TradeManager;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.RegistryOps;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Echange entre deux joueurs (/trade) : mes offres a gauche, celles du partenaire a droite, mon inventaire dessous ; validation puis confirmation. */
public class TradeScreen extends MmoScreen {
    @Override protected String backdrop() { return "auction_header"; }
    private String partner = "?";
    private String status = "";
    private int stage;
    private long confirmAt;
    private boolean myReady, theirReady, myConfirmed, theirConfirmed;
    private long myGold, theirGold, wallet;
    private final List<ItemStack> mine = new ArrayList<>();
    private final Set<Integer> mineSlots = new HashSet<>();
    private final List<ItemStack> theirs = new ArrayList<>();
    private EditBox gold;
    private boolean closedByServer;

    public TradeScreen(CompoundTag data) {
        super("Échange");
        receive(data);
    }

    private static List<ItemStack> decode(ListTag list, Set<Integer> slots) {
        List<ItemStack> out = new ArrayList<>();
        var level = Minecraft.getInstance().level;
        if (level == null) return out;
        RegistryOps<Tag> ops = RegistryOps.create(NbtOps.INSTANCE, level.registryAccess());
        for (int i = 0; i < list.size(); i++) {
            CompoundTag e = list.getCompoundOrEmpty(i);
            out.add(ItemStack.OPTIONAL_CODEC.parse(ops, e.get("stack")).result().orElse(ItemStack.EMPTY));
            if (slots != null) slots.add(e.getIntOr("slot", -1));
        }
        return out;
    }

    public void receive(CompoundTag data) {
        if (data.getBooleanOr("closed", false)) {
            closedByServer = true;
            onClose();
            return;
        }
        partner = data.getStringOr("partner", "?");
        status = data.getStringOr("status", "");
        stage = data.getIntOr("stage", 0);
        confirmAt = System.currentTimeMillis() + data.getLongOr("left", 0);
        myReady = data.getBooleanOr("myReady", false);
        theirReady = data.getBooleanOr("theirReady", false);
        myConfirmed = data.getBooleanOr("myConfirmed", false);
        theirConfirmed = data.getBooleanOr("theirConfirmed", false);
        myGold = data.getLongOr("myGold", 0);
        theirGold = data.getLongOr("theirGold", 0);
        wallet = data.getLongOr("wallet", 0);
        mine.clear();
        mineSlots.clear();
        mine.addAll(decode(data.getListOrEmpty("mine"), mineSlots));
        theirs.clear();
        theirs.addAll(decode(data.getListOrEmpty("theirs"), null));
    }

    @Override
    protected int designHeight() { return 290; }

    @Override
    protected void init() {
        super.init();
        gold = new EditBox(this.font, left, top, 90, 10, Component.literal("Or"));
        gold.setBordered(false);
        gold.setTextColor(0xFFFFD040);
        gold.setHint(Component.literal("Or à donner").withColor(0xFF8A7FA0));
        gold.setMaxLength(10);
        gold.setValue(myGold > 0 ? Long.toString(myGold) : "");
        gold.setResponder(s -> {
            if (!s.matches("\\d*")) gold.setValue(s.replaceAll("\\D", ""));
        });
        this.addRenderableWidget(gold);
    }

    private void send(String act, int slot, long amount) {
        CompoundTag t = new CompoundTag();
        t.putString("act", act);
        t.putInt("slot", slot);
        t.putLong("amount", amount);
        ClientNet.send(new Payloads.SocialAction("trade", t));
    }

    private void sendGold() {
        long v = 0;
        try {
            v = gold.getValue().isEmpty() ? 0 : Long.parseLong(gold.getValue());
        } catch (NumberFormatException ignored) {
        }
        send("gold", 0, v);
    }

    private void offers(GuiGraphicsExtractor g, int x, int y, List<ItemStack> stacks, int cell) {
        for (int i = 0; i < TradeManager.MAX_OFFERS; i++) {
            int sx = x + (i % 4) * (cell + 4), sy = y + (i / 4) * (cell + 4);
            ItemStack st = i < stacks.size() ? stacks.get(i) : ItemStack.EMPTY;
            if (st.isEmpty()) Ui.emptySlot(g, sx, sy, cell);
            else {
                Ui.rarityBox(g, st, sx, sy, cell);
                if (hovered(sx, sy, cell, cell)) g.setTooltipForNextFrame(font, st, mouseX, mouseY);
            }
        }
    }

    /** Carte d'offre d'un joueur : nom, etat, objets, or. Renvoie l'ordonnee de la ligne d'or. */
    private int offerCard(GuiGraphicsExtractor g, int x, int y, int w, int h, String name, boolean ready, boolean confirmed, List<ItemStack> stacks) {
        int accent = confirmed ? 0xFF7CE08A : ready ? Ui.GOLD : 0xFF7D659D;
        Ui.rounded(g, x, y, w, h, 8, 0xB5221738);
        Ui.roundedOutline(g, x, y, w, h, 8, Ui.withAlpha(accent, 0xC0));
        g.fill(x + 10, y, x + w - 10, y + 2, accent);
        Ui.header(g, x + 7, y + 7, w - 80, Ui.fit(name.toUpperCase(java.util.Locale.ROOT), w - 90));
        String t = confirmed ? "CONFIRMÉ" : ready ? "VALIDÉ" : "EN COURS";
        int tw = font.width(t) + 12;
        Ui.rounded(g, x + w - 7 - tw, y + 5, tw, 12, 5, Ui.withAlpha(accent, 0x40));
        Ui.roundedOutline(g, x + w - 7 - tw, y + 5, tw, 12, 5, accent);
        g.text(font, t, x + w - 1 - tw, y + 7, accent, false);
        int cell = 22;
        offers(g, x + 8, y + 21, stacks, cell);
        return y + 21 + 2 * (cell + 4) + 2;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 30, "ÉCHANGE", "avec " + partner);
        Ui.walletChip(g, wallet, left + pw - 8, top + 6);
        int half = (pw - 34) / 2;
        int lx = left + 8, rx = left + pw - 8 - half, cy = top + 38, chH = 90;
        // --- mes offres
        int gy = offerCard(g, lx, cy, half, chH, "Vous", myReady, myConfirmed, mine);
        boolean focus = gold.isFocused();
        int fw = Math.min(120, half - 60);
        Ui.rounded(g, lx + 8, gy, fw, 16, 5, 0xC0120C1E);
        Ui.roundedOutline(g, lx + 8, gy, fw, 16, 5, focus ? Ui.GOLD : 0xFF3B3350);
        Ui.coin(g, lx + 11, gy + 2, 12);
        gold.setX(lx + 27);
        gold.setY(gy + 4);
        gold.setWidth(fw - 24);
        gold.visible = true;
        gold.setEditable(stage == 0);
        if (stage == 0) click(lx + 8, gy, fw, 16, () -> setFocused(gold));
        button(g, lx + 12 + fw, gy, 30, 16, "OK", stage == 0, 0xFF3AA05A, this::sendGold);
        String wl = "sur " + Ui.gold(wallet);
        if (lx + 48 + fw + font.width(wl) < lx + half) g.text(font, wl, lx + 48 + fw, gy + 4, 0xFF6E6486, false);
        // --- echange
        int mxc = left + pw / 2;
        Ui.diamond(g, mxc, cy + chH / 2 - 6, 4, Ui.GOLD);
        Ui.diamond(g, mxc, cy + chH / 2 + 6, 4, 0xFF7CE08A);
        // --- offres du partenaire
        int gy2 = offerCard(g, rx, cy, half, chH, partner, theirReady, theirConfirmed, theirs);
        Ui.coin(g, rx + 9, gy2 + 2, 12);
        g.text(font, Ui.gold(theirGold) + " or", rx + 26, gy2 + 4, theirGold > 0 ? 0xFFFFD040 : Ui.MUTED, true);
        // --- inventaire / recapitulatif
        int iy = cy + chH + 6, ih = top + ph - 52 - iy;
        Ui.inset(g, left + 8, iy, pw - 16, ih);
        Ui.header(g, left + 14, iy + 6, pw - 28, stage == 0 ? "MON INVENTAIRE · cliquer pour proposer ou retirer" : "RÉCAPITULATIF");
        if (stage == 0) inventory(g, iy + 19, ih - 22);
        else summary(g, iy + 20);
        // --- boutons et etat
        int by = top + ph - 44;
        int bw = Math.min(160, (pw - 40) / 3);
        if (stage == 0) {
            goldButton(g, left + 8, by, bw, 20, myReady ? "Annuler la validation" : "Valider mon offre", true, myReady ? 0xFF9A7A3A : Ui.GOLD, () -> send("ready", 0, 0));
        } else {
            long wait = Math.max(0, confirmAt - System.currentTimeMillis());
            String label = myConfirmed ? "En attente de " + partner : wait > 0 ? "Confirmer (" + ((wait + 999) / 1000) + ")" : "Confirmer l'échange";
            goldButton(g, left + 8, by, bw + 20, 20, label, !myConfirmed && wait == 0, 0xFF3AA05A, () -> send("confirm", 0, 0));
            button(g, left + 12 + bw + 20, by, bw - 30, 20, "Modifier", true, 0xFFE2B85A, () -> send("back", 0, 0));
        }
        button(g, left + pw - 8 - bw, by, bw, 20, "Annuler l'échange", true, 0xFF9A4A3A, () -> send("cancel", 0, 0));
        String line = !status.isEmpty() ? status
                : stage == 1 ? "Vérifiez bien : les deux joueurs doivent confirmer."
                : myReady && !theirReady ? "En attente de la validation de " + partner + "."
                : "Rien ne change de main avant la confirmation des deux joueurs.";
        g.centeredText(font, Component.literal(font.plainSubstrByWidth(line, pw - 24)), left + pw / 2, top + ph - 17, status.isEmpty() ? 0xFF8A7FA0 : 0xFFFFB070);
    }

    private void inventory(GuiGraphicsExtractor g, int y, int h) {
        var player = Minecraft.getInstance().player;
        if (player == null) return;
        int cell = Math.max(14, Math.min(22, (h - 4) / 4));
        int gx = left + (pw - 9 * cell) / 2;
        for (int i = 0; i < 36; i++) {
            int row = i / 9, col = i % 9;
            int slot = row < 3 ? 9 + i : i - 27;                                        // sac en haut, barre d'action en bas
            int sx = gx + col * cell, sy = y + row * cell + (row == 3 ? 3 : 0);
            ItemStack st = player.getInventory().getItem(slot);
            boolean offered = mineSlots.contains(slot);
            if (st.isEmpty()) Ui.emptySlot(g, sx, sy, cell - 2);
            else Ui.rarityBox(g, st, sx, sy, cell - 2);
            if (offered) {
                Ui.rounded(g, sx, sy, cell - 2, cell - 2, 4, 0x60000000);
                Ui.roundedOutline(g, sx - 1, sy - 1, cell, cell, 5, Ui.GOLD_LIGHT);
                Ui.diamond(g, sx + cell - 6, sy + 3, 2, Ui.GOLD);
            }
            if (!st.isEmpty()) {
                click(sx, sy, cell - 2, cell - 2, () -> send("offer", slot, 0));
                if (hovered(sx, sy, cell - 2, cell - 2)) g.setTooltipForNextFrame(font, st, mouseX, mouseY);
            }
        }
    }

    private void summary(GuiGraphicsExtractor g, int y) {
        int half = (pw - 30) / 2;
        summaryColumn(g, left + 16, y, half - 12, "Vous donnez", mine, myGold);
        summaryColumn(g, left + 26 + half, y, half - 12, "Vous recevez", theirs, theirGold);
    }

    private void summaryColumn(GuiGraphicsExtractor g, int x, int y, int w, String title, List<ItemStack> stacks, long goldAmount) {
        g.text(font, title, x, y, Ui.GOLD, false);
        int ly = y + 11;
        for (int i = 0; i < stacks.size(); i++) {
            ItemStack st = stacks.get(i);
            if (i == 5) {
                g.text(font, "+ " + (stacks.size() - 5) + " autre(s)", x, ly, Ui.MUTED, false);
                break;
            }
            g.text(font, font.plainSubstrByWidth(st.getHoverName().getString() + " x" + st.getCount(), w), x, ly, Ui.TEXT, false);
            ly += 9;
        }
        if (stacks.isEmpty()) g.text(font, "Aucun objet", x, ly, Ui.MUTED, false);
        Ui.coin(g, x, y + 55, 12);
        g.text(font, Ui.gold(goldAmount) + " or", x + 15, y + 57, goldAmount > 0 ? 0xFFFFD040 : Ui.MUTED, true);
    }

    @Override
    public boolean keyPressed(net.minecraft.client.input.KeyEvent event) {
        if (gold.isFocused() && event.isConfirmation()) {                                     // Entree : fixer l'or
            sendGold();
            return true;
        }
        return super.keyPressed(event);
    }

    /** Fermer l'ecran (Echap) annule l'echange ; rien n'a bouge tant que les deux n'ont pas confirme. */
    @Override
    public void removed() {
        super.removed();
        if (!closedByServer) send("cancel", 0, 0);
    }
}
