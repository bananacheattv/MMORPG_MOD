package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.server.RpgPlayers;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Secrets d'un donjon : des runes cachees dans les murs (leur place vient du plan). Une rune touchee s'illumine ; quand toutes brillent,
 * tout le groupe recoit un effet cosmetique (aura arcanique, et trainee d'etoiles a partir de la difficulte heroique).
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DungeonSecrets {
    private static final String LIT = "pearlescent_froglight";

    private DungeonSecrets() {
    }

    private static void reward(ServerPlayer p, String id, String name) {
        var d = RpgPlayers.get(p);
        if (!d.cosmetics.add(id)) return;
        d.dirty = true;
        RpgPlayers.sync(p);
        p.sendSystemMessage(Component.literal("Secret découvert : " + name + " débloquée !").withColor(0xC090FF));
    }

    @SubscribeEvent
    public static void interact(PlayerInteractEvent.RightClickBlock e) {
        if (!(e.getEntity() instanceof ServerPlayer p) || !(p.level() instanceof ServerLevel level)) return;
        var slot = InstanceManager.slotAt(level.getServer(), level, p.getX(), p.getZ());
        if (slot == null || slot.owner.isEmpty() || !slot.ready) return;
        if (touch(p, level, slot, e.getPos())) e.setCanceled(true);
    }

    static boolean touch(ServerPlayer p, ServerLevel level, InstanceData.Slot slot, BlockPos pos) {
        int[][] runes = Blueprint.of(InstanceManager.typeOf(slot.pool)).meta.runes;
        var lit = Blueprint.state(LIT);
        boolean mine = false;
        int found = 0;
        for (int[] r : runes) {
            BlockPos at = Blueprint.at(slot.origin(), r);
            if (at.equals(pos)) {
                if (level.getBlockState(at) == lit) return true;
                mine = true;
                level.setBlock(at, lit, 2);
            }
            if (level.getBlockState(at) == lit) found++;
        }
        if (!mine) return false;
        level.playSound(null, pos, ModSounds.ARCANE.get(), SoundSource.BLOCKS, 1F, 0.8F + found * 0.15F);
        level.sendParticles(ParticleTypes.ENCHANT, pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5, 40, 0.6, 0.6, 0.6, 0.6);
        for (ServerPlayer q : DungeonRun.inside(level, slot)) {
            q.sendSystemMessage(Component.literal("✦ Rune cachée trouvée : " + found + " / " + runes.length).withColor(0xC090FF));
            if (found < runes.length) continue;
            reward(q, "aura_arcane", "Aura arcanique");
            if (InstanceManager.difficultyOf(slot.pool) >= 1) reward(q, "trainee_etoiles", "Traînée d'étoiles");
        }
        return true;
    }
}
