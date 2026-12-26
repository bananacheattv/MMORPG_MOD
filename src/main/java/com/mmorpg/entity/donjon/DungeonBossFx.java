package com.mmorpg.entity.donjon;

import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.DUST;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.GLINT;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SHARD;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.SPARK;
import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Effets de particules des boss de donjon calcules chez le client (aucun trafic reseau) : vie des zones, trainees des tirs,
 * aura et mort de chaque boss. N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class DungeonBossFx {
    private DungeonBossFx() {
    }

    private static double j(RandomSource r, double spread) {
        return (r.nextDouble() - 0.5) * spread;
    }

    // ---------------------------------------------------------------------------------------------- commun

    static void hazardTick(DungeonHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        int t = h.tickCount, d = h.delay();
        float rad = h.radius();
        switch (h.style()) {
            case DungeonHazardEntity.GEO_STALACTITE -> {
                // pendant l'annonce : la voute s'effrite au-dessus du cercle (poussiere et graviers qui tombent)
                if (t < d && r.nextInt(Math.max(1, 3 - t * 3 / Math.max(1, d))) == 0) {
                    level.addParticle(p(DUST, GeodraxEntity.ROCK), h.getX() + j(r, 1.2), h.getY() + 6.0 + r.nextDouble(), h.getZ() + j(r, 1.2), 0, -0.15, 0);
                }
                if (t > d && t < d + 30 && r.nextInt(4) == 0) {
                    level.addParticle(p(GLINT, GeodraxEntity.AME), h.getX() + j(r, 1.0), h.getY() + 0.4, h.getZ() + j(r, 1.0), 0, 0.03, 0);
                }
            }
            case DungeonHazardEntity.GEO_SPIKES -> {
                int n = Math.min(h.lineCount(), t - d);
                if (n > 0 && r.nextInt(2) == 0) {
                    Vec3 q = h.linePoint(r.nextInt(n));
                    level.addParticle(p(GLINT, GeodraxEntity.AME), q.x + j(r, 0.6), q.y + 0.3 + r.nextDouble() * 1.4, q.z + j(r, 0.6), 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.GEO_WAVE -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 3; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(p(SPARK, GeodraxEntity.PALE), h.getX() + Math.cos(a) * rr, h.getY() + 0.3 + r.nextDouble() * 0.5,
                                h.getZ() + Math.sin(a) * rr, 0, 0.01, 0);
                    }
                }
            }
            case DungeonHazardEntity.GEO_CRACKS -> {
                if (t < h.life() - 15 && r.nextInt(3) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad;
                    level.addParticle(p(GLINT, GeodraxEntity.AME), h.getX() + Math.cos(a) * k, h.getY() + 0.1, h.getZ() + Math.sin(a) * k, 0, 0.025, 0);
                }
            }
            default -> {
            }
        }
    }

    static void shotTick(DungeonShotEntity s) {
        Level level = s.level();
        RandomSource r = s.getRandom();
        if (s.style() == DungeonShotEntity.GEODE_SHARD) {
            Vec3 q = s.position();
            if (r.nextInt(2) == 0) level.addParticle(p(GLINT, GeodraxEntity.AME), q.x + j(r, 0.15), q.y + j(r, 0.15), q.z + j(r, 0.15), 0, 0, 0);
            if (r.nextInt(5) == 0) level.addParticle(p(SPARK, GeodraxEntity.PALE), q.x, q.y, q.z, 0, 0, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Geodrax

    static void geodraxTick(GeodraxEntity g) {
        Level level = g.level();
        RandomSource r = g.getRandom();
        int t = g.tickCount;
        if (g.deathTime > 0) {
            // mort : les cristaux se detachent et retombent, la lueur s'echappe et s'eteint
            if (g.deathTime < 50 && t % 2 == 0) {
                Vec3 c = g.crest(1.0F, r.nextInt(3));
                level.addParticle(p(SHARD, GeodraxEntity.AME), c.x + j(r, 1.2), c.y - 0.6, c.z + j(r, 1.2), j(r, 0.2), 0.1, j(r, 0.2));
                level.addParticle(p(GLINT, GeodraxEntity.AME), c.x + j(r, 1.5), c.y - 0.5, c.z + j(r, 1.5), 0, 0.04, 0);
            }
            if (g.deathTime > 36 && g.deathTime < 48) {
                for (int i = 0; i < 4; i++) level.addParticle(p(DUST, GeodraxEntity.ROCK), g.getX() + j(r, 4), g.getY() + 0.2, g.getZ() + j(r, 4), j(r, 0.1), 0.02, j(r, 0.1));
            }
            return;
        }
        // aura : lueurs qui montent des grappes du dos, scintillement du coeur
        if (t % 3 == 0) {
            Vec3 c = g.crest(1.0F, r.nextInt(3));
            level.addParticle(p(GLINT, GeodraxEntity.AME), c.x + j(r, 1.4), c.y - 0.4 + r.nextDouble() * 0.6, c.z + j(r, 1.4), 0, 0.015, 0);
        }
        if (t % 11 == 0) {
            Vec3 h = g.heart(1.0F);
            level.addParticle(p(SPARK, GeodraxEntity.PALE), h.x + j(r, 0.4), h.y + j(r, 0.4), h.z + j(r, 0.4), 0, 0, 0);
        }
        if (g.singing() && t % 2 == 0) {
            // barriere de resonance : etincelles qui tournent autour de lui
            double a = t * 0.31 + r.nextDouble() * 0.3, rr = 2.6;
            level.addParticle(p(SPARK, GeodraxEntity.PALE), g.getX() + Math.cos(a) * rr, g.getY() + 0.5 + r.nextDouble() * 3.0, g.getZ() + Math.sin(a) * rr, 0, 0.01, 0);
        }
        int atk = g.clientAttack();
        if (atk == GeodraxAnims.ROULADE && g.getDeltaMovement().horizontalDistanceSqr() > 0.05) {
            for (int i = 0; i < 2; i++) level.addParticle(p(DUST, GeodraxEntity.ROCK), g.getX() + j(r, 2), g.getY() + 0.1, g.getZ() + j(r, 2), 0, 0.03, 0);
        }
        if (atk == GeodraxAnims.CHANT && t % 2 == 0) {
            Vec3 c = g.crest(1.0F, r.nextInt(3));
            level.addParticle(p(GLINT, GeodraxEntity.PALE), c.x + j(r, 0.8), c.y, c.z + j(r, 0.8), 0, 0.05, 0);
        }
    }
}
