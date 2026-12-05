package com.mmorpg.item;

import com.mmorpg.rpg.Buff;
import com.mmorpg.rpg.BuffType;
import com.mmorpg.rpg.Rarity;
import com.mmorpg.server.RpgPlayers;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/** Nucléus : objet permanent (non consommé) qui donne un bonus de pourcentage à un attribut et une aura. Un seul nucléus par attribut à la fois. */
public class NucleusItem extends RpgMaterialItem {
    private final BuffType type;
    private final double pct;
    private final double speedPct;
    private final int minutes;

    public NucleusItem(Properties p, Rarity rarity, BuffType type, double pct, double speedPct, int minutes, String statName) {
        super(p.stacksTo(1), rarity, "Nucléus",
                statName + " +" + fmt(pct) + " %" + (speedPct > 0 ? " et vitesse de déplacement +" + fmt(speedPct) + " %" : "") + " pendant " + (minutes >= 60 && minutes % 60 == 0 ? (minutes / 60 == 1 ? "60 min" : minutes / 60 + " h") : minutes + " min")
                        + ".\nPermanent : il n'est pas consommé.\nIl se réutilise une fois l'effet terminé ; se cumule avec les autres qualités de nucléus de " + statName + ", mais pas avec un second nucléus identique.\nVous entoure d'une aura.");
        this.type = type;
        this.pct = pct;
        this.speedPct = speedPct;
        this.minutes = minutes;
    }

    private static String fmt(double v) { return v == Math.floor(v) ? String.valueOf((int) v) : String.valueOf(v); }

    public BuffType type() { return type; }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        Buff active = RpgPlayers.buff(sp, type);
        long now = sp.level().getGameTime();
        if (active != null && active.expiresAt > now) {
            int secs = (int) Math.ceil(active.remaining(now) / 20.0);
            sp.sendOverlayMessage(Component.literal("Ce nucléus est déjà actif (" + (secs >= 3600 ? secs / 3600 + " h " + secs % 3600 / 60 + " min" : secs / 60 + " min " + secs % 60 + " s") + ")."));
            return InteractionResult.FAIL;
        }
        RpgPlayers.addBuff(sp, type, minutes * 60 * 20, pct / 100.0, speedPct / 100.0);
        sp.level().playSound(null, sp.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, .7f, 1.5f);
        sp.sendOverlayMessage(Component.literal(type.shortLabel() + " +" + fmt(pct) + " %"));
        return InteractionResult.SUCCESS;
    }
}
