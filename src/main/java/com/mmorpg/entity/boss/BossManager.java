package com.mmorpg.entity.boss;

import com.mmorpg.config.ConfigManager;
import com.mmorpg.config.MobConfig;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.server.MobLevels;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.AABB;

/** Apparition des boss : au centre de leur salle dans un donjon, sur un Autel d'Invocation ailleurs, ou par commande. */
public final class BossManager {
    private BossManager() {
    }

    /** Type d'entite d'un boss par sa cle (aucun boss n'est enregistre depuis la suppression des monstres du mod). */
    @SuppressWarnings("unchecked")
    public static EntityType<? extends Mob> typeFor(String key) {
        var holder = ModEntities.SPAWNABLE.get(key);
        MobConfig cfg = ConfigManager.mob(key);
        return holder == null || cfg == null || !cfg.boss ? null : (EntityType<? extends Mob>) holder.get();
    }

    public static boolean summon(ServerLevel level, BlockPos altar, String key, ServerPlayer summoner) {
        return summon(level, altar, key, summoner, 0);
    }

    /** @param lvl niveau du boss, ou 0 pour celui de sa fiche */
    public static boolean summon(ServerLevel level, BlockPos altar, String key, ServerPlayer summoner, int lvl) {
        EntityType<? extends Mob> type = typeFor(key);
        MobConfig cfg = ConfigManager.mob(key);
        if (type == null || cfg == null) return false;
        if (!level.getEntitiesOfClass(RpgBoss.class, new AABB(altar).inflate(48)).isEmpty()) {
            summoner.sendOverlayMessage(Component.literal("Un boss est déjà présent dans les environs !").withColor(0xFF5050));
            return false;
        }
        com.mmorpg.dungeon.BossReveal.play(level, altar);                       // camera du rituel dans l'antre d'un donjon
        level.playSound(null, altar, com.mmorpg.registry.ModSounds.RITUAL.get(), SoundSource.HOSTILE, 1.5f, 1.0f);
        for (int t = 0; t < 60; t += 4) {
            final int tt = t;
            Scheduler.later(level, t, () -> {
                for (int i = 0; i < 12; i++) {
                    double a = Math.PI * 2 * i / 12 + tt * 0.15;
                    double r = 3.0 - tt * 0.04;
                    level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, altar.getX() + 0.5 + Math.cos(a) * r, altar.getY() + 1.2 + tt * 0.03,
                            altar.getZ() + 0.5 + Math.sin(a) * r, 1, 0, 0, 0, 0);
                }
            });
        }
        Scheduler.later(level, 60, () -> spawnBoss(level, type, key, altar.above(), summoner.getName().getString(), lvl));
        com.mmorpg.block.AltarBlock.activate(level, altar, 120);      // runes allumees, cristaux en rotation
        return true;
    }

    /**
     * Apparition naturelle dans l'antre d'un donjon, sans autel : le sol tremble et se souleve au centre de la salle, puis le boss surgit.
     *
     * @param center case libre au centre de la salle (hauteur des pieds)
     */
    public static boolean emerge(ServerLevel level, BlockPos center, String key, int lvl) {
        EntityType<? extends Mob> type = typeFor(key);
        if (type == null || !level.getEntitiesOfClass(RpgBoss.class, new AABB(center).inflate(48)).isEmpty()) return false;
        com.mmorpg.dungeon.BossReveal.play(level, center);
        var floor = level.getBlockState(center.below());
        var dust = new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, floor.isAir() ? net.minecraft.world.level.block.Blocks.STONE.defaultBlockState() : floor);
        for (int t = 0; t < 60; t += 3) {
            final int tt = t;
            Scheduler.later(level, t, () -> {
                double reach = 0.8 + tt * 0.06;                                      // la zone soulevee s'elargit jusqu'a l'apparition
                var rnd = level.getRandom();
                for (int i = 0; i < 12 + tt / 2; i++) {
                    double a = rnd.nextDouble() * Math.PI * 2, r = Math.sqrt(rnd.nextDouble()) * reach;
                    double x = center.getX() + 0.5 + Math.cos(a) * r, z = center.getZ() + 0.5 + Math.sin(a) * r;
                    level.sendParticles(dust, x, center.getY() + 0.15, z, 5, 0.15, 0.1 + tt * 0.008, 0.15, 0.2);
                    if (i % 5 == 0) level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, x, center.getY() + 0.1, z, 0, Math.cos(a) * 0.4, 0.35 + tt * 0.01, Math.sin(a) * 0.4, 0.06);
                }
                if (tt >= 54) for (int i = 0; i < 40; i++) {                         // le sol eclate en couronne juste avant la sortie
                    double a = Math.PI * 2 * i / 40;
                    level.sendParticles(dust, center.getX() + 0.5 + Math.cos(a) * reach, center.getY() + 0.3, center.getZ() + 0.5 + Math.sin(a) * reach, 6, 0.2, 0.5, 0.2, 0.3);
                }
                if (tt % 15 == 0) level.playSound(null, center, com.mmorpg.registry.ModSounds.BOOM.get(), SoundSource.HOSTILE, 0.35F + tt * 0.012F, 0.55F + tt * 0.004F);
            });
        }
        Scheduler.later(level, 60, () -> spawnBoss(level, type, key, center, "", lvl));
        return true;
    }

    /** Vrai si un volume de cette taille, pose au sol en (x, y, z), ne touche aucun bloc. */
    private static boolean fits(ServerLevel level, double x, double y, double z, float w, float h) {
        AABB box = new AABB(x - w / 2.0, y + 0.01, z - w / 2.0, x + w / 2.0, y + h, z + w / 2.0);
        if (!level.noCollision(box)) return false;
        BlockPos below = BlockPos.containing(x, y - 0.5, z);
        return !level.getBlockState(below).getCollisionShape(level, below).isEmpty();
    }

    /**
     * Point libre ou poser un boss : {@code pos} s'il convient, sinon le plus proche autour. L'autel d'invocation est une structure
     * de 5 x 5 x 4 blocs pleine de collisions : un boss apparu en son centre y restait coince (et y revenait a chaque retour a la base).
     */
    public static net.minecraft.world.phys.Vec3 freeSpot(ServerLevel level, BlockPos pos, float w, float h) {
        double cx = pos.getX() + 0.5, cz = pos.getZ() + 0.5;
        for (double r = 0; r <= 14; r += r < 3 ? 3 : 1) {
            int steps = r == 0 ? 1 : (int) Math.max(12, Math.round(r * 6));
            for (int i = 0; i < steps; i++) {
                double a = Math.PI * 2 * i / steps;
                double x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
                for (int y = pos.getY() + 3; y >= pos.getY() - 2; y--) {
                    if (fits(level, x, y, z, w, h)) return new net.minecraft.world.phys.Vec3(x, y, z);
                }
            }
        }
        return new net.minecraft.world.phys.Vec3(cx, pos.getY(), cz);
    }

    public static Mob spawnBoss(ServerLevel level, EntityType<? extends Mob> type, String key, BlockPos pos, String summonerName) {
        return spawnBoss(level, type, key, pos, summonerName, 0);
    }

    private static Mob spawnBoss(ServerLevel level, EntityType<? extends Mob> type, String key, BlockPos pos, String summonerName, int wanted) {
        Mob boss = type.create(level, EntitySpawnReason.MOB_SUMMONED);
        if (boss == null) return null;
        var spot = freeSpot(level, pos, boss.getBbWidth(), boss.getBbHeight());
        pos = BlockPos.containing(spot);
        boss.snapTo(spot.x, spot.y, spot.z, 0, 0);
        boss.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), EntitySpawnReason.MOB_SUMMONED, null);
        MobConfig cfg = ConfigManager.mob(key);
        int lvl = wanted > 0 ? wanted : cfg.minLevel;
        MobLevels.forceLevel(boss, key, lvl);
        level.addFreshEntity(boss);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, boss.getX(), boss.getY() + 1, boss.getZ(), 1, 0, 0, 0, 0);
        level.playSound(null, pos, com.mmorpg.registry.ModSounds.BOOM.get(), SoundSource.HOSTILE, 2f, 1.0f);
        level.playSound(null, pos, com.mmorpg.registry.ModSounds.GROWL.get(), SoundSource.HOSTILE, 2f, 1.0f);
        String name = cfg.displayName.isEmpty() ? boss.getName().getString() : cfg.displayName;
        if (com.mmorpg.dungeon.ArenaEvents.begin(level, boss, name, lvl, summonerName)) return boss;      // annonce cinematique dans l'antre d'un donjon
        for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(boss) < 96 * 96) {
                Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.BOSS, name.toUpperCase(java.util.Locale.ROOT),
                        "Niveau " + lvl + (summonerName.isEmpty() ? "" : " — invoqué par " + summonerName), 0xFF4040));
            }
        }
        return boss;
    }
}
