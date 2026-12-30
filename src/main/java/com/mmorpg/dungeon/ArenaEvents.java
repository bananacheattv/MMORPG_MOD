package com.mmorpg.dungeon;

import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModAttachments;
import com.mmorpg.zone.ZoneManager;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Mob;

import java.util.List;
import java.util.Map;

/**
 * Evenements d'arene : quand un boss change de phase dans l'antre d'un donjon, des renforts surgissent et une annonce s'affiche.
 * Le solo reste la reference (peu de renforts, de niveau inferieur au boss) ; chaque joueur de plus dans l'arene en ajoute un.
 */
@net.neoforged.fml.common.EventBusSubscriber(modid = com.mmorpg.MMORPG.MODID)
public final class ArenaEvents {
    private ArenaEvents() {
    }

    static void forget(String group) {
        SUMMONED.remove(group);
        DWELL.remove(group);
    }

    /** Exemplaires de donjon dont le boss a deja ete invoque (une fois par partie ; remis a zero avec l'exemplaire). */
    private static final java.util.Set<String> SUMMONED = new java.util.HashSet<>();
    /** Temps de jeu auquel un joueur est entre au fond de l'arene, par exemplaire. */
    private static final Map<String, Long> DWELL = new java.util.HashMap<>();
    /** Delai (ticks) entre l'entree dans l'arene et le reveil du boss : le temps de decouvrir la salle. */
    private static final int WAKE_DELAY = 70;

    /** Le boss se reveille tout seul quand un joueur entre au fond de son antre (il surgit du sol, sans autel), au niveau du donjon et de sa difficulte. */
    @net.neoforged.bus.api.SubscribeEvent
    public static void onServerTick(net.neoforged.neoforge.event.tick.ServerTickEvent.Post event) {
        var server = event.getServer();
        if (server.getTickCount() % 10 != 0) return;
        for (ServerLevel level : server.getAllLevels()) {
            for (ServerPlayer p : level.players()) {
                if (!p.isAlive() || p.isSpectator()) continue;
                var zone = ZoneManager.zoneAt(level, p.blockPosition());
                if (zone == null || !zone.boss()) continue;
                String group = zone.id().replace("_boss", "");
                if (SUMMONED.contains(group)) continue;
                var type = TrialManager.typeOf(group);
                var trials = com.mmorpg.dungeon.TrialData.get(server).inGroup(group);
                if (type == null || trials.isEmpty()) continue;
                var spec = TrialManager.spec(trials.getFirst());
                if (spec == null) continue;
                var meta = Blueprint.of(type).meta;
                BlockPos center = Blueprint.at(TrialManager.origin(trials.getFirst(), spec), meta.altar);
                // au fond de la salle (pas sur le seuil) et a son etage : une crypte peut passer dessous
                if (Math.hypot(p.getX() - center.getX() - 0.5, p.getZ() - center.getZ() - 0.5) > meta.arena[3] - 5 || p.getY() < center.getY() - 2 || p.getY() > center.getY() + 14) continue;
                long now = level.getGameTime();
                long since = DWELL.computeIfAbsent(group, k -> now);
                if (now - since < WAKE_DELAY) continue;
                var slot = InstanceManager.slotAt(server, level, center.getX(), center.getZ());
                if (slot != null && InstanceManager.isSetup(slot.pool)) continue;
                var run = slot == null ? null : DungeonRun.find(server, slot);
                SUMMONED.add(group);
                DWELL.remove(group);
                if (run != null && run.done) continue;                                    // deja vaincu avant un redemarrage
                int level2 = type.level + (slot == null ? 0 : 5 * InstanceManager.difficultyOf(slot.pool));
                com.mmorpg.MMORPG.LOGGER.info("[MMORPG] Boss de {} : apparition au centre de la salle ({})", group, center.toShortString());
                com.mmorpg.entity.boss.BossManager.emerge(level, center, type.boss, level2);
            }
        }
    }

    /** Appele par {@code RpgBoss.onPhaseChange}. */
    public static void phase(ServerLevel level, Mob boss, int phase) {
        var zone = ZoneManager.zoneAt(level, boss.blockPosition());
        if (zone == null || !zone.boss()) return;
        var data = boss.getExistingDataOrNull(ModAttachments.MOB);
        if (data == null || !data.boss) return;
        List<ServerPlayer> near = level.players().stream().filter(p -> p.isAlive() && !p.isSpectator() && p.distanceToSqr(boss) < 48 * 48).toList();
        // les renforts sont invoques par BossFury.onPhase (tous les boss, nombre selon les joueurs)
        for (int i = 0; i < 24; i++) {
            double a = Math.PI * 2 * i / 24;
            level.sendParticles(ParticleTypes.FLAME, boss.getX() + Math.cos(a) * 3, boss.getY() + 0.3, boss.getZ() + Math.sin(a) * 3, 1, 0, 0.05, 0, 0.02);
        }
        level.playSound(null, boss.blockPosition(), com.mmorpg.registry.ModSounds.GROWL.get(), SoundSource.HOSTILE, 1.5F, 1.0F);
        level.playSound(null, boss.blockPosition(), com.mmorpg.registry.ModSounds.BOOM.get(), SoundSource.HOSTILE, 1.2F, 1.0F);
        String name = boss.getName().getString().toUpperCase(java.util.Locale.ROOT);
        for (ServerPlayer p : near) {
            Net.toPlayer(p, new Payloads.AreaEntry(name, "Des renforts surgissent !", Payloads.AreaEntry.PHASE, phase >= 3 ? 0xFF3030 : 0xFF8040, String.valueOf(phase)));
        }
    }

    /** Debut du combat (apparition) dans l'antre d'un donjon : annonce de la phase I. @return vrai si l'annonce a ete faite */
    public static boolean begin(ServerLevel level, Mob boss, String displayName, int bossLevel, String summoner) {
        var zone = ZoneManager.zoneAt(level, boss.blockPosition());
        if (zone == null || !zone.boss()) return false;
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(boss) < 64 * 64) {
                Net.toPlayer(p, new Payloads.AreaEntry(displayName.toUpperCase(java.util.Locale.ROOT), "Niveau " + bossLevel + (summoner.isEmpty() ? "" : " — invoqué par " + summoner),
                        Payloads.AreaEntry.PHASE, 0xFF5A3C, "1"));
            }
        }
        return true;
    }

    /** Victoire : le boss d'un antre de donjon meurt. */
    @net.neoforged.bus.api.SubscribeEvent
    public static void onBossDeath(net.neoforged.neoforge.event.entity.living.LivingDeathEvent event) {
        if (!(event.getEntity() instanceof com.mmorpg.entity.boss.RpgBoss boss) || !(boss.level() instanceof ServerLevel level)) return;
        var zone = ZoneManager.zoneAt(level, boss.blockPosition());
        if (zone == null || !zone.boss()) return;
        var dungeonZone = com.mmorpg.zone.ZoneData.get(level.getServer()).byId(zone.id().replace("_boss", ""));
        String label = dungeonZone == null ? "Donjon vaincu" : dungeonZone.name() + " vaincu";
        String name = boss.getName().getString();
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(boss) < 64 * 64) {
                Net.toPlayer(p, new Payloads.AreaEntry("VICTOIRE", name + " est tombé !", Payloads.AreaEntry.VICTORY, 0xFFD060, label));
                com.mmorpg.db.Audit.log(p, com.mmorpg.db.Audit.DUNGEON_WIN, 0, label);
                com.mmorpg.leaderboard.Leaderboards.add(p, com.mmorpg.leaderboard.Board.DONJONS, 1);
            }
        }
        level.playSound(null, boss.blockPosition(), com.mmorpg.registry.ModSounds.FANFARE.get(), SoundSource.PLAYERS, 1.6F, 1.0F);
        // retour automatique a l'entree du donjon apres quinze secondes (hors instance : le hall du donjon)
        net.minecraft.world.phys.Vec3 hall = boss.position();
        var trials = TrialData.get(level.getServer()).inGroup(zone.id().replace("_boss", ""));
        var spec = trials.isEmpty() ? null : TrialManager.spec(trials.getFirst());
        if (spec != null) hall = net.minecraft.world.phys.Vec3.atBottomCenterOf(Blueprint.at(TrialManager.origin(trials.getFirst(), spec), Blueprint.of(TrialManager.typeOf(trials.getFirst().id())).meta.spawn));
        net.minecraft.world.phys.Vec3 exit = hall;
        DungeonRun.victory(level, boss.blockPosition());
        InstanceManager.victoryExit(level, boss.getX(), boss.getZ(), hall);
        var bossPos = boss.blockPosition();
        com.mmorpg.server.Scheduler.later(level, 60, () -> InstanceManager.spawnPasseur(level, bossPos, exit));         // apres la fanfare : sortie immediate
        for (int i = 0; i < 10; i++) {
            int step = i;
            com.mmorpg.server.Scheduler.later(level, 10 + i * 14, () -> {
                var rnd = level.getRandom();
                double x = boss.getX() + (rnd.nextDouble() - 0.5) * 14;
                double z = boss.getZ() + (rnd.nextDouble() - 0.5) * 14;
                double y = boss.getY() + 4 + rnd.nextDouble() * 6;
                level.sendParticles(ParticleTypes.FIREWORK, x, y, z, 60, 1.6, 1.6, 1.6, 0.12);
                level.sendParticles(step % 3 == 0 ? ParticleTypes.TOTEM_OF_UNDYING : ParticleTypes.END_ROD, x, y, z, 24, 1.2, 1.2, 1.2, 0.2);
                level.playSound(null, BlockPos.containing(x, y, z), com.mmorpg.registry.ModSounds.FIREWORK.get(), SoundSource.PLAYERS, 1.0F, 0.9F + rnd.nextFloat() * 0.3F);
            });
        }
    }
}
