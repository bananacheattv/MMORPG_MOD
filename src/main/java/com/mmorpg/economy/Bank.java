package com.mmorpg.economy;

import com.mmorpg.network.Net;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.rpg.PlayerData;
import com.mmorpg.server.RpgPlayers;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;

/**
 * Banque d'Aeloria : depot et retrait d'or (solde protege de la mort). Les coffres sont retires (objets gardes dans BankData).
 * Toutes les actions sont verifiees cote serveur et exigent d'etre pres du bloc de la banque.
 */
public final class Bank {
    private Bank() {
    }

    public static final int ACT_DEPOSIT = 0, ACT_WITHDRAW = 1;

    private static boolean near(ServerPlayer p, BlockPos pos) {
        return com.mmorpg.security.Reach.within(p, pos, 100) && p.level().getBlockState(pos).is(com.mmorpg.registry.ModBlocks.BANQUE.get());
    }

    public static void open(ServerPlayer p, BlockPos pos) {
        RpgPlayers.depositCoins(p);
        BankData.Account a = BankData.get(p.level().getServer()).account(p.getUUID());
        CompoundTag t = new CompoundTag();
        t.putLong("pos", pos.asLong());
        t.putLong("bank", a.gold);
        t.putLong("wallet", RpgPlayers.get(p).gold);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.BANK, t));
    }

    /** @param amount montant (or) ; -1 pour tout. */
    public static void action(ServerPlayer p, BlockPos pos, int action, long amount) {if(!com.mmorpg.server.FeatureFlags.allow(p,"banque"))return;
        if (!near(p, pos) || com.mmorpg.hub.ClassTrial.refuseTransfer(p, null)) return;
        PlayerData d = RpgPlayers.get(p);
        BankData data = BankData.get(p.level().getServer());
        BankData.Account a = data.account(p.getUUID());
        ServerLevel level = p.level();
        switch (action) {
            case ACT_DEPOSIT -> {
                RpgPlayers.depositCoins(p);
                long n = amount < 0 ? d.gold : Math.min(amount, d.gold);
                if (n <= 0) {
                    p.sendOverlayMessage(Component.literal("Vous n'avez rien à déposer.").withColor(0xFF7060));
                } else {
                    RpgPlayers.takeGold(p, n);
                    a.gold += n;
                    data.setDirty();
                    com.mmorpg.db.Audit.log(p, com.mmorpg.db.Audit.BANK_DEPOSIT, n, "solde " + a.gold);
                    level.playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.COINS.get(), SoundSource.NEUTRAL, 0.8f, 0.9f);
                    p.sendOverlayMessage(Component.literal("Dépôt de " + n + " or. Solde en banque : " + a.gold).withColor(0xFFD040));
                }
                open(p, pos);
            }
            case ACT_WITHDRAW -> {
                long n = amount < 0 ? a.gold : Math.min(amount, a.gold);
                if (n <= 0) {
                    p.sendOverlayMessage(Component.literal("Votre compte est vide.").withColor(0xFF7060));
                } else {
                    a.gold -= n;
                    data.setDirty();
                    com.mmorpg.db.Audit.log(p, com.mmorpg.db.Audit.BANK_WITHDRAW, n, "solde " + a.gold);
                    RpgPlayers.transferGold(p, n, false);
                    level.playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.COINS.get(), SoundSource.NEUTRAL, 0.8f, 1.1f);
                    p.sendOverlayMessage(Component.literal("Retrait de " + n + " or. Solde en banque : " + a.gold).withColor(0xFFD040));
                }
                open(p, pos);
            }
            default -> {
            }
        }
    }
}
