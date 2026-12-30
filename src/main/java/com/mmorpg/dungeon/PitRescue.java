package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.registry.ModSounds;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;

import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Vides des donjons : qui y tombe revient au dernier sol sur qu'il a foule (le bord de la salle), sinon au depart du donjon.
 * Les parcours gardent leurs propres paliers.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class PitRescue {
    private record Safe(int slotX, int slotZ, Vec3 at, float yaw) {
    }

    private static final Map<UUID, Safe> SAFE = new HashMap<>();

    private PitRescue() {
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        var server = event.getServer();
        if (server.getTickCount() % 5 != 0) return;
        ServerLevel level = server.getLevel(InstanceManager.DIM);
        if (level == null) return;
        for (ServerPlayer p : level.players()) {
            if (!p.isAlive() || p.isSpectator() || p.getAbilities().flying) continue;
            var slot = InstanceManager.slotAt(server, level, p.getX(), p.getZ());
            if (slot == null) continue;
            var type = InstanceManager.typeOf(slot.pool);
            if (type != null) check(level, p, Blueprint.of(type), slot.origin(), slot.x, slot.z);
        }
    }

    /** @return vrai si le joueur vient d'etre ramene */
    static boolean check(ServerLevel level, ServerPlayer p, Blueprint plan, net.minecraft.core.BlockPos o, int slotX, int slotZ) {
        int x = p.getBlockX() - o.getX(), z = p.getBlockZ() - o.getZ();
        double y = p.getY() - o.getY() + 1;
        boolean over = false, fallen = y < plan.y0 - 4;                    // sorti du plan par le bas
        for (int[] r : plan.meta.pits) {
            if (x < r[0] || x > r[2] || z < r[1] || z > r[3]) continue;
            over = true;
            if (y < r[4] - 0.5 && y >= r[5] - 2) fallen = true;
        }
        if (!fallen) {
            if (!over && p.onGround() && !p.isInWater() && !p.isInLava()) SAFE.put(p.getUUID(), new Safe(slotX, slotZ, p.position(), p.getYRot()));
            return false;
        }
        if (Course.covers(level, p.getX(), p.getZ())) return false;
        Safe s = SAFE.get(p.getUUID());
        Vec3 to;
        float yaw;
        if (s != null && s.slotX == slotX && s.slotZ == slotZ) {
            to = s.at;
            yaw = s.yaw;
        } else {
            int[] spawn = plan.meta.spawn;
            to = Vec3.atBottomCenterOf(Blueprint.at(o, spawn));
            yaw = spawn.length > 3 ? spawn[3] : 0F;
        }
        p.stopRiding();
        p.setDeltaMovement(Vec3.ZERO);
        p.teleportTo(level, to.x, to.y, to.z, Set.of(), yaw, 12F, true);
        p.resetFallDistance();
        p.clearFire();
        Epreuve.say(p, "Chute ! Retour à l'entrée de la salle.", Epreuve.WARN);
        level.playSound(null, p.blockPosition(), ModSounds.TELEPORT.get(), SoundSource.PLAYERS, 0.8F, 1.0F);
        return true;
    }
}
