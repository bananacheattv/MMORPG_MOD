package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.zone.ZoneData;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Remise a zero des donjons : sur commande, ou automatiquement quand plus personne n'y est depuis cinq minutes. Un joueur seul
 * retrouve ainsi un donjon intact a chaque nouvelle tentative, sans rien devoir attendre d'un groupe ; tant qu'il reste dedans
 * (ou qu'il revient avant le delai), sa progression est conservee.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DungeonManager {
    /** Delai sans joueur avant la remise a zero automatique (en ticks). */
    public static final int AUTO_RESET_TICKS = 20 * 60 * 5;
    private static final Map<String, Long> EMPTY_SINCE = new HashMap<>();

    private DungeonManager() {
    }

    @SubscribeEvent
    public static void onServerTick(ServerTickEvent.Post event) {
        if (!com.mmorpg.network.NetworkConfig.hosts(com.mmorpg.network.NetworkConfig.Role.DUNGEONS)) return;
        MinecraftServer server = event.getServer();
        if (server.getTickCount() % 200 != 0) return;
        InstanceManager.releaseTick(server);
        TrialData data = TrialData.get(server);
        ZoneData zones = ZoneData.get(server);
        Set<String> groups = new HashSet<>();
        for (Trial t : data.all()) groups.add(TrialData.group(t.id()));
        for (String g : groups) {
            if (data.inGroup(g).stream().noneMatch(Trial::done) || reserved(server, g)) {
                EMPTY_SINCE.remove(g);
                continue;
            }
            ZoneData.Zone z = zones.byId(g);
            ServerLevel level = z == null ? null : server.getLevel(z.dimension());
            if (level == null) continue;
            boolean occupied = false;
            for (ServerPlayer p : level.players()) {
                if (!p.isSpectator() && z.contains(level.dimension(), p.blockPosition())) {
                    occupied = true;
                    break;
                }
            }
            if (occupied) {
                EMPTY_SINCE.remove(g);
                continue;
            }
            long now = server.getTickCount();
            long since = EMPTY_SINCE.computeIfAbsent(g, k -> now);
            if (now - since >= AUTO_RESET_TICKS) {
                reset(server, g);
                EMPTY_SINCE.remove(g);
                MMORPG.LOGGER.info("[MMORPG] Donjon {} remis a zero (vide depuis 5 minutes)", g);
            }
        }
    }

    /** Donjon dont l'emprise contient la position, ou {@code null}. */
    public static @Nullable String groupAt(ServerLevel level, BlockPos pos) {
        for (ZoneData.Zone z : ZoneData.get(level.getServer()).all()) {
            if (!z.boss() && z.contains(level.dimension(), pos) && !TrialData.get(level.getServer()).inGroup(z.id()).isEmpty()) return z.id();
        }
        return null;
    }

    /** Exemplaire encore reserve par un groupe : c'est sa liberation qui le remet a neuf, jamais l'attente. */
    private static boolean reserved(MinecraftServer server, String group) {
        var slot = slotOf(server, group);
        return slot != null && !slot.owner.isEmpty();
    }

    private static InstanceData.@Nullable Slot slotOf(MinecraftServer server, String group) {
        for (var s : InstanceData.get(server).slots) if (InstanceManager.group(s.pool, s).equals(group)) return s;
        return null;
    }

    /** Oublie l'avancee des epreuves d'un donjon (monstres et textes retires) sans toucher a ses blocs. @return le nombre d'epreuves */
    static int forget(MinecraftServer server, String group) {
        TrialData data = TrialData.get(server);
        ArenaEvents.forget(group);
        int n = 0;
        for (Trial t : data.inGroup(group)) {
            ServerLevel level = server.getLevel(t.dim());
            if (level == null) continue;
            TrialManager.forget(level, t.id());
            data.markUndone(t.id());
            n++;
        }
        return n;
    }

    /** Remet un donjon a neuf sur place : epreuves, herses, dalles et coffres. @return le nombre d'epreuves */
    public static int reset(MinecraftServer server, String group) {
        var trials = TrialData.get(server).inGroup(group);
        int n = forget(server, group);
        if (n == 0) return 0;
        var slot = slotOf(server, group);
        if (slot != null) {
            slot.ready = false;
            if (!slot.owner.isEmpty()) InstanceManager.finishNow(server, slot);
            InstanceData.get(server).dirty();
            return n;
        }
        ServerLevel level = server.getLevel(trials.getFirst().dim());
        var type = TrialManager.typeOf(group);
        var spec = TrialManager.spec(trials.getFirst());
        if (level != null && type != null && spec != null) StyledDungeon.build(level, TrialManager.origin(trials.getFirst(), spec), type);
        return n;
    }
}
