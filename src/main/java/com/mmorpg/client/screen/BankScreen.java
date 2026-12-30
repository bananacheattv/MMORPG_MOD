package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.economy.Bank;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;

/** Banque d'Aeloria : solde d'or (depot, retrait). */
public class BankScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected String backdrop() { return "storage_header"; }

    private BlockPos pos;
    private long bank;
    private long wallet;

    public BankScreen(CompoundTag data) {
        super("Banque d'Aeloria");
        receive(data);
    }

    public void receive(CompoundTag data) {
        this.pos = BlockPos.of(data.getLongOr("pos", 0));
        this.bank = data.getLongOr("bank", 0);
        this.wallet = data.getLongOr("wallet", 0);
    }

    private void send(int action, long amount) {
        ClientNet.send(new Payloads.ServiceAction(Payloads.ServiceAction.BANK, action, amount, "", 0, pos));
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 32, "BANQUE D'AELORIA", "Votre or en banque ne se perd jamais, même à la mort");
        // bloc (cartes + boutons) centre dans la hauteur libre
        int x0 = left + 8, y0 = top + 40 + Math.max(0, (ph - 48 - 142) / 2), half = (pw - 22) / 2;
        // porte-monnaie et solde : deux grandes cartes
        balanceCard(g, x0, y0, half, 64, "PORTE-MONNAIE", wallet, 0xFFFFD040, "Perdu en partie à la mort");
        balanceCard(g, x0 + half + 6, y0, half, 64, "SOLDE EN BANQUE", bank, 0xFF7CE08A, "Toujours en sécurité");
        Ui.diamond(g, x0 + half + 3, y0 + 32, 3, Ui.GOLD);
        // depot et retrait
        int by = y0 + 74;
        Ui.inset(g, x0, by, half, 68);
        Ui.inset(g, x0 + half + 6, by, half, 68);
        Ui.header(g, x0 + 6, by + 8, half - 12, "DÉPOSER");
        Ui.header(g, x0 + half + 12, by + 8, half - 12, "RETIRER");
        long[] steps = {100, 1000, 10000, -1};
        String[] names = {"100", "1 000", "10 000", "Tout"};
        int bw = (half - 12 - 9) / 4;
        for (int i = 0; i < 4; i++) {
            final long amount = steps[i];
            int bx = x0 + 6 + i * (bw + 3), wx = x0 + half + 12 + i * (bw + 3);
            if (i == 3) {
                goldButton(g, bx, by + 32, bw, 24, names[i], wallet > 0, 0xFF3AA05A, () -> send(Bank.ACT_DEPOSIT, amount));
                goldButton(g, wx, by + 32, bw, 24, names[i], bank > 0, Ui.GOLD, () -> send(Bank.ACT_WITHDRAW, amount));
            } else {
                button(g, bx, by + 32, bw, 24, "+" + names[i], wallet > 0, 0xFF3AA05A, () -> send(Bank.ACT_DEPOSIT, amount));
                button(g, wx, by + 32, bw, 24, "-" + names[i], bank > 0, 0xFFE2B85A, () -> send(Bank.ACT_WITHDRAW, amount));
            }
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
