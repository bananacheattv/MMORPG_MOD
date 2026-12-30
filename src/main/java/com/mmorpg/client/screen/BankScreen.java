package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.economy.Bank;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** Banque d'Aeloria : solde d'or (depot, retrait) et trois pages de coffre. */
public class BankScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected String backdrop() { return "storage_header"; }

    private BlockPos pos;
    private long bank;
    private long wallet;
    private int level;

    public BankScreen(CompoundTag data) {
        super("Banque d'Aeloria");
        receive(data);
    }

    public void receive(CompoundTag data) {
        this.pos = BlockPos.of(data.getLongOr("pos", 0));
        this.bank = data.getLongOr("bank", 0);
        this.wallet = data.getLongOr("wallet", 0);
        this.level = data.getIntOr("level", 1);
    }

    private void send(int action, long amount, int page) {
        ClientNet.send(new Payloads.ServiceAction(Payloads.ServiceAction.BANK, action, amount, "", page, pos));
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 32, "BANQUE D'AELORIA", "Votre or en banque ne se perd jamais, même à la mort");
        int x0 = left + 8, y0 = top + 40, half = (pw - 22) / 2;
        // porte-monnaie et solde : deux grandes cartes
        balanceCard(g, x0, y0, half, 50, "PORTE-MONNAIE", wallet, 0xFFFFD040, "Perdu en partie à la mort");
        balanceCard(g, x0 + half + 6, y0, half, 50, "SOLDE EN BANQUE", bank, 0xFF7CE08A, "Toujours en sécurité");
        Ui.diamond(g, x0 + half + 3, y0 + 25, 3, Ui.GOLD);
        // depot et retrait
        int by = y0 + 58;
        Ui.inset(g, x0, by, half, 44);
        Ui.inset(g, x0 + half + 6, by, half, 44);
        Ui.header(g, x0 + 6, by + 6, half - 12, "DÉPOSER");
        Ui.header(g, x0 + half + 12, by + 6, half - 12, "RETIRER");
        long[] steps = {100, 1000, 10000, -1};
        String[] names = {"100", "1 000", "10 000", "Tout"};
        int bw = (half - 12 - 9) / 4;
        for (int i = 0; i < 4; i++) {
            final long amount = steps[i];
            int bx = x0 + 6 + i * (bw + 3), wx = x0 + half + 12 + i * (bw + 3);
            if (i == 3) {
                goldButton(g, bx, by + 20, bw, 17, names[i], wallet > 0, 0xFF3AA05A, () -> send(Bank.ACT_DEPOSIT, amount, 0));
                goldButton(g, wx, by + 20, bw, 17, names[i], bank > 0, Ui.GOLD, () -> send(Bank.ACT_WITHDRAW, amount, 0));
            } else {
                button(g, bx, by + 20, bw, 17, "+" + names[i], wallet > 0, 0xFF3AA05A, () -> send(Bank.ACT_DEPOSIT, amount, 0));
                button(g, wx, by + 20, bw, 17, "-" + names[i], bank > 0, 0xFFE2B85A, () -> send(Bank.ACT_WITHDRAW, amount, 0));
            }
        }
        // coffres
        int cy = by + 52;
        Ui.header(g, x0, cy, pw - 16, "COFFRES DE BANQUE");
        int cw = (pw - 16 - 12) / 3, ch = top + ph - 8 - (cy + 14);
        ch = Math.min(ch, 84);
        ItemStack[] icons = {new ItemStack(net.minecraft.world.item.Items.CHEST), new ItemStack(net.minecraft.world.item.Items.BARREL), new ItemStack(net.minecraft.world.item.Items.ENDER_CHEST)};
        for (int i = 0; i < 3; i++) {
            final int page = i;
            boolean open = level >= Bank.PAGE_LEVEL[i];
            int cx = x0 + i * (cw + 6), yy = cy + 14;
            boolean hov = open && hovered(cx, yy, cw, ch);
            Ui.rounded(g, cx, yy, cw, ch, 7, hov ? Ui.CARD_HOVER : open ? 0xB5221738 : 0x90150F22);
            Ui.roundedOutline(g, cx, yy, cw, ch, 7, hov ? Ui.GOLD : open ? 0xFF7D659D : 0xFF2A2438);
            Ui.itemBox(g, font, icons[i], cx + 7, yy + 7, 26);
            if (!open) Ui.rounded(g, cx + 7, yy + 7, 26, 26, 5, 0xA0100B18);
            g.text(font, "Coffre " + (i + 1), cx + 39, yy + 9, open ? Ui.GOLD_LIGHT : Ui.MUTED, true);
            g.text(font, open ? "54 emplacements" : "Niveau " + Bank.PAGE_LEVEL[i], cx + 39, yy + 21, open ? Ui.MUTED : Ui.RED, false);
            if (ch >= 56) {
                if (open) goldButton(g, cx + 7, yy + ch - 21, cw - 14, 15, "Ouvrir", true, () -> send(Bank.ACT_OPEN_PAGE, 0, page));
                else g.centeredText(font, Component.literal("Verrouillé"), cx + cw / 2, yy + ch - 17, 0xFF6E6486);
            } else if (open) click(cx, yy, cw, ch, () -> send(Bank.ACT_OPEN_PAGE, 0, page));
        }
    }

    private void balanceCard(GuiGraphicsExtractor g, int x, int y, int w, int h, String label, long value, int color, String hint) {
        Ui.rounded(g, x, y, w, h, 8, 0xB5221738);
        Ui.roundedOutline(g, x, y, w, h, 8, Ui.withAlpha(color, 0x90));
        g.fill(x + 10, y, x + w - 10, y + 2, color);
        Ui.coin(g, x + 8, y + 12, 26);
        g.text(font, label, x + 42, y + 8, Ui.MUTED, false);
        Ui.scaledText(g, Ui.gold(value) + " or", x + 42, y + 20, 1.35f, color, false);
        g.text(font, Ui.fit(hint, w - 50), x + 42, y + h - 11, 0xFF6E6486, false);
    }
}
