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
            case DungeonHazardEntity.GAL_BOULET -> {
                // annonce : embruns qui montent du cercle ; apres l'impact, fumee et ecume
                if (t < d && r.nextInt(3) == 0) {
                    level.addParticle(p(GLINT, MorvranEntity.GHOST), h.getX() + j(r, rad * 1.4), h.getY() + 0.1, h.getZ() + j(r, rad * 1.4), 0, 0.04, 0);
                }
                if (t > d && t < d + 20) {
                    level.addParticle(p(DUST, MorvranEntity.MIST), h.getX() + j(r, 1.6), h.getY() + 0.3 + r.nextDouble(), h.getZ() + j(r, 1.6), 0, 0.03, 0);
                }
            }
            case DungeonHazardEntity.GAL_FLAQUE -> {
                if (r.nextInt(4) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad * 0.9;
                    level.addParticle(net.minecraft.core.particles.ParticleTypes.BUBBLE_POP, h.getX() + Math.cos(a) * k, h.getY() + 0.08,
                            h.getZ() + Math.sin(a) * k, 0, 0.01, 0);
                }
                if (r.nextInt(9) == 0) {
                    level.addParticle(p(GLINT, MorvranEntity.GHOST), h.getX() + j(r, rad), h.getY() + 0.1, h.getZ() + j(r, rad), 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.GAL_BRUME -> {
                if (t < h.life() - 10) {
                    for (int i = 0; i < 2; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                        level.addParticle(p(DUST, MorvranEntity.MIST), h.getX() + Math.cos(a) * k, h.getY() + 0.2 + r.nextDouble() * 1.6,
                                h.getZ() + Math.sin(a) * k, j(r, 0.02), 0.01, j(r, 0.02));
                    }
                }
            }
            case DungeonHazardEntity.GAL_VAGUE -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 4; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(net.minecraft.core.particles.ParticleTypes.SPLASH, h.getX() + Math.cos(a) * rr, h.getY() + 0.6 + r.nextDouble() * 0.5,
                                h.getZ() + Math.sin(a) * rr, 0, 0.1, 0);
                        if (i == 0) level.addParticle(p(GLINT, MorvranEntity.PALE), h.getX() + Math.cos(a) * rr, h.getY() + 0.9,
                                h.getZ() + Math.sin(a) * rr, 0, 0.02, 0);
                    }
                }
            }
            case DungeonHazardEntity.GAL_FRACAS -> {
                if (t < 6) {
                    for (int i = 0; i < 6; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad;
                        level.addParticle(net.minecraft.core.particles.ParticleTypes.SPLASH, h.getX() + Math.cos(a) * k, h.getY() + 0.3,
                                h.getZ() + Math.sin(a) * k, 0, 0.15, 0);
                    }
                }
            }
            case DungeonHazardEntity.MYC_VESSE -> {
                // annonce : spores qui montent du rond de sorciere ; apres l'impact, volute de spores
                if (t < d && r.nextInt(3) == 0) {
                    level.addParticle(p(GLINT, MycorhizeEntity.GLOW), h.getX() + j(r, rad * 1.4), h.getY() + 0.1, h.getZ() + j(r, rad * 1.4), 0, 0.03, 0);
                }
                if (t > d && t < d + 16) {
                    level.addParticle(p(DUST, MycorhizeEntity.SPORE), h.getX() + j(r, 1.8), h.getY() + 0.3 + r.nextDouble(), h.getZ() + j(r, 1.8), 0, 0.03, 0);
                }
            }
            case DungeonHazardEntity.MYC_NUAGE -> {
                if (t < h.life() - 10 && r.nextInt(2) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(p(DUST, MycorhizeEntity.SPORE), h.getX() + Math.cos(a) * k, h.getY() + 0.2 + r.nextDouble() * 1.4,
                            h.getZ() + Math.sin(a) * k, j(r, 0.01), 0.008, j(r, 0.01));
                }
                if (r.nextInt(6) == 0) {
                    level.addParticle(net.minecraft.core.particles.ParticleTypes.SPORE_BLOSSOM_AIR, h.getX() + j(r, rad), h.getY() + 0.5 + r.nextDouble(),
                            h.getZ() + j(r, rad), 0, 0, 0);
                }
            }
            case DungeonHazardEntity.MYC_RACINES -> {
                int n = Math.min(h.lineCount(), t - d);
                if (n > 0 && r.nextInt(2) == 0) {
                    Vec3 q = h.linePoint(r.nextInt(n));
                    level.addParticle(p(GLINT, MycorhizeEntity.GLOW), q.x + j(r, 0.6), q.y + 0.3 + r.nextDouble() * 1.2, q.z + j(r, 0.6), 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.MYC_ONDE -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 3; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(p(SPARK, MycorhizeEntity.PALE), h.getX() + Math.cos(a) * rr, h.getY() + 0.25 + r.nextDouble() * 0.4,
                                h.getZ() + Math.sin(a) * rr, 0, 0.01, 0);
                        if (i == 0) level.addParticle(p(DUST, MycorhizeEntity.SPORE), h.getX() + Math.cos(a) * rr, h.getY() + 0.3,
                                h.getZ() + Math.sin(a) * rr, 0, 0.04, 0);
                    }
                }
            }
            case DungeonHazardEntity.MYC_TERTRE -> {
                if (t < 8) {
                    for (int i = 0; i < 4; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad;
                        level.addParticle(p(SHARD, MycorhizeEntity.EARTH), h.getX() + Math.cos(a) * k, h.getY() + 0.3, h.getZ() + Math.sin(a) * k,
                                0, 0.12, 0);
                    }
                }
            }
            case DungeonHazardEntity.MYC_FILAMENTS -> {
                if (t < h.life() - 15 && r.nextInt(3) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad;
                    level.addParticle(p(GLINT, MycorhizeEntity.GLOW), h.getX() + Math.cos(a) * k, h.getY() + 0.1, h.getZ() + Math.sin(a) * k, 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.RON_RONCES -> {
                // annonce : feuilles qui tremblent dans le cercle ; a la frappe : eclats de ronce
                if (t < d && r.nextInt(3) == 0) {
                    double a = r.nextDouble() * Math.PI * 2;
                    level.addParticle(p(SHARD, RonceraineEntity.LEAF), h.getX() + Math.cos(a) * rad, h.getY() + 0.1, h.getZ() + Math.sin(a) * rad, 0, 0.08, 0);
                }
                if (t >= d && t < d + 5) {
                    for (int i = 0; i < 4; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = rad * (0.6 + r.nextDouble() * 0.4);
                        level.addParticle(p(SHARD, RonceraineEntity.THORN), h.getX() + Math.cos(a) * k, h.getY() + 0.4, h.getZ() + Math.sin(a) * k, 0, 0.18, 0);
                    }
                }
            }
            case DungeonHazardEntity.RON_COSSE -> {
                if (t < d && r.nextInt(4) == 0) {
                    level.addParticle(p(GLINT, RonceraineEntity.POLLEN), h.getX() + j(r, rad * 1.4), h.getY() + 0.1, h.getZ() + j(r, rad * 1.4), 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.RON_RONCIER -> {
                if (t < h.life() - 10 && r.nextInt(8) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(p(SHARD, RonceraineEntity.LEAF), h.getX() + Math.cos(a) * k, h.getY() + 0.3, h.getZ() + Math.sin(a) * k, 0, 0.04, 0);
                }
            }
            case DungeonHazardEntity.RON_ESSAIM -> {
                // l'essaim : nuee sombre et pollen dore qui tournoient
                for (int i = 0; i < 2; i++) {
                    double a = r.nextDouble() * Math.PI * 2, k = r.nextDouble() * rad;
                    level.addParticle(p(DUST, 0x1A1004), h.getX() + Math.cos(a) * k, h.getY() + 0.5 + r.nextDouble() * 1.6, h.getZ() + Math.sin(a) * k,
                            j(r, 0.08), j(r, 0.04), j(r, 0.08));
                }
                if (r.nextInt(2) == 0) level.addParticle(p(GLINT, RonceraineEntity.POLLEN), h.getX() + j(r, rad * 1.6), h.getY() + 0.6 + r.nextDouble() * 1.4,
                        h.getZ() + j(r, rad * 1.6), 0, 0.01, 0);
            }
            case DungeonHazardEntity.RON_PETALES -> {
                if (t < d && r.nextInt(2) == 0) {
                    level.addParticle(p(SHARD, RonceraineEntity.ROSE), h.getX() + j(r, rad), h.getY() + 2.5 + r.nextDouble(), h.getZ() + j(r, rad), 0, -0.1, 0);
                }
            }
            case DungeonHazardEntity.RON_RAYON -> {
                if (r.nextInt(2) == 0) {
                    level.addParticle(p(GLINT, RonceraineEntity.SUN), h.getX() + j(r, rad * 1.4), h.getY() + r.nextDouble() * 9, h.getZ() + j(r, rad * 1.4), 0, -0.04, 0);
                }
            }
            case DungeonHazardEntity.RON_ECLOSION -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 3; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(p(SPARK, RonceraineEntity.SUN), h.getX() + Math.cos(a) * rr, h.getY() + 0.3 + r.nextDouble() * 0.5,
                                h.getZ() + Math.sin(a) * rr, 0, 0.01, 0);
                    }
                }
            }
            case DungeonHazardEntity.FOR_FAILLE -> {
                if (t < h.life() - 10 && r.nextInt(2) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(p(GLINT, FornaxEntity.EMBER), h.getX() + Math.cos(a) * k, h.getY() + 0.1, h.getZ() + Math.sin(a) * k, 0, 0.06, 0);
                }
                if (t < 6) for (int i = 0; i < 3; i++) level.addParticle(p(SPARK, FornaxEntity.HOT), h.getX() + j(r, rad * 0.5), h.getY() + 0.2,
                        h.getZ() + j(r, rad * 0.5), j(r, 0.3), 0.25 + r.nextDouble() * 0.2, j(r, 0.3));
            }
            case DungeonHazardEntity.FOR_FLAQUE -> {
                if (t < h.life() - 10 && r.nextInt(4) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad * 0.8;
                    level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, h.getX() + Math.cos(a) * k, h.getY() + 0.15,
                            h.getZ() + Math.sin(a) * k, 0, 0.03, 0);
                }
            }
            case DungeonHazardEntity.FOR_ENCLUME -> {
                if (t < d && r.nextInt(3) == 0) level.addParticle(p(GLINT, FornaxEntity.EMBER), h.getX() + j(r, rad), h.getY() + 0.1,
                        h.getZ() + j(r, rad), 0, 0.03, 0);
                if (t >= d && t < d + 3) for (int i = 0; i < 6; i++) level.addParticle(p(SPARK, FornaxEntity.HOT), h.getX() + j(r, 0.6),
                        h.getY() + 0.3, h.getZ() + j(r, 0.6), j(r, 0.35), 0.2 + r.nextDouble() * 0.25, j(r, 0.35));
            }
            case DungeonHazardEntity.FOR_CHALEUR, DungeonHazardEntity.FOR_FRAPPE -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 2; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(p(GLINT, FornaxEntity.EMBER), h.getX() + Math.cos(a) * rr, h.getY() + 0.3 + r.nextDouble() * 0.5,
                                h.getZ() + Math.sin(a) * rr, 0, 0.02, 0);
                    }
                }
            }
            case DungeonHazardEntity.VES_FUMEE -> {
                if (t < h.life() - 10 && r.nextInt(3) == 0) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(p(DUST, VesperalEntity.SMOKE), h.getX() + Math.cos(a) * k, h.getY() + 0.2, h.getZ() + Math.sin(a) * k, 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.VES_GLAS -> {
                // annonce : poussiere d'ame qui tombe de la voute dans le cercle ; frappe : gerbe d'ame
                if (t < d && r.nextInt(2) == 0) {
                    level.addParticle(p(GLINT, VesperalEntity.LILAC), h.getX() + j(r, rad), h.getY() + 5.0 + r.nextDouble() * 2, h.getZ() + j(r, rad), 0, -0.2, 0);
                }
                if (t >= d && t < d + 4) {
                    for (int i = 0; i < 5; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = rad * r.nextDouble();
                        level.addParticle(p(SPARK, VesperalEntity.SOUL), h.getX() + Math.cos(a) * k, h.getY() + 0.3, h.getZ() + Math.sin(a) * k, 0, 0.2, 0);
                    }
                }
            }
            case DungeonHazardEntity.VES_NOTE -> {
                if (t < d && r.nextInt(4) == 0) {
                    level.addParticle(p(GLINT, VesperalEntity.LILAC), h.getX() + j(r, rad), h.getY() + 0.1, h.getZ() + j(r, rad), 0, 0.02, 0);
                }
            }
            case DungeonHazardEntity.VES_CIERGES -> {
                if (r.nextInt(2) == 0) {
                    double a = r.nextDouble() * Math.PI * 2;
                    level.addParticle(net.minecraft.core.particles.ParticleTypes.SMALL_FLAME, h.getX() + Math.cos(a) * rad, h.getY() + 0.3,
                            h.getZ() + Math.sin(a) * rad, 0, 0.01, 0);
                }
                if (r.nextInt(3) == 0) level.addParticle(p(GLINT, VesperalEntity.CANDLE), h.getX() + j(r, rad), h.getY() + 0.3 + r.nextDouble() * 2,
                        h.getZ() + j(r, rad), 0, 0.02, 0);
            }
            case DungeonHazardEntity.VES_DIES -> {
                if (t < d) {
                    for (int i = 0; i < 3; i++) {
                        double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                        level.addParticle(p(GLINT, VesperalEntity.SOUL), h.getX() + Math.cos(a) * k, h.getY() + 0.2, h.getZ() + Math.sin(a) * k, 0,
                                0.03 + 0.1 * t / Math.max(1, d), 0);
                    }
                }
            }
            case DungeonHazardEntity.VES_REQUIEM, DungeonHazardEntity.VES_ACCORD -> {
                if (t <= d) {
                    double rr = rad * t / (double) Math.max(1, d);
                    for (int i = 0; i < 2; i++) {
                        double a = r.nextDouble() * Math.PI * 2;
                        level.addParticle(p(GLINT, VesperalEntity.LILAC), h.getX() + Math.cos(a) * rr, h.getY() + 0.3 + r.nextDouble() * 0.5,
                                h.getZ() + Math.sin(a) * rr, 0, 0.01, 0);
                    }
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
        } else if (s.style() == DungeonShotEntity.ANCHOR) {
            Vec3 q = s.position();
            if (r.nextInt(2) == 0) level.addParticle(net.minecraft.core.particles.ParticleTypes.FALLING_WATER, q.x + j(r, 0.5), q.y, q.z + j(r, 0.5), 0, 0, 0);
            if (r.nextInt(3) == 0) level.addParticle(p(GLINT, MorvranEntity.GHOST), q.x + j(r, 0.4), q.y + j(r, 0.4), q.z + j(r, 0.4), 0, 0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Morvran

    static void mycorhizeTick(MycorhizeEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il se fletrit : spores qui s'echappent, la lueur s'eteint, la terre le reprend
            if (t % 2 == 0) {
                level.addParticle(p(DUST, MycorhizeEntity.SPORE), m.getX() + j(r, 2.4), m.getY() + 0.5 + r.nextDouble() * 3, m.getZ() + j(r, 2.4), 0, 0.03, 0);
                level.addParticle(p(GLINT, MycorhizeEntity.GLOW), m.getX() + j(r, 1.8), m.getY() + 0.5 + r.nextDouble() * 2, m.getZ() + j(r, 1.8), 0, 0.03, 0);
            }
            if (m.deathTime > 30 && t % 3 == 0) {
                level.addParticle(p(SHARD, MycorhizeEntity.EARTH), m.getX() + j(r, 2.4), m.getY() + 0.3, m.getZ() + j(r, 2.4), 0, 0.1, 0);
            }
            return;
        }
        if (m.isInvisible()) {
            if (t % 2 == 0) level.addParticle(p(SHARD, MycorhizeEntity.EARTH), m.getX() + j(r, 1.6), m.getY() + 0.2, m.getZ() + j(r, 1.6), 0, 0.1, 0);
            return;
        }
        // spores qui tombent du bord du chapeau, lueurs des taches, Coeur qui palpite, filaments a ses pieds
        if (t % 3 == 0) {
            Vec3 c = m.capRim(1.0F, r.nextDouble() * Math.PI * 2);
            level.addParticle(p(DUST, MycorhizeEntity.SPORE), c.x, c.y - 0.1, c.z, j(r, 0.01), -0.02, j(r, 0.01));
        }
        if (t % 7 == 0) {
            level.addParticle(p(GLINT, MycorhizeEntity.GLOW), m.getX() + j(r, 2.4), m.getY() + 3.4 + r.nextDouble() * 0.4, m.getZ() + j(r, 2.4), 0, 0.02, 0);
        }
        if (t % 9 == 0) {
            Vec3 c = m.heart(1.0F);
            level.addParticle(p(SPARK, MycorhizeEntity.HEART), c.x + j(r, 0.4), c.y + j(r, 0.4), c.z + j(r, 0.4), 0, 0, 0);
        }
        if (t % 6 == 0) {
            level.addParticle(p(GLINT, MycorhizeEntity.GLOW), m.getX() + j(r, 2.6), m.getY() + 0.08, m.getZ() + j(r, 2.6), 0, 0.006, 0);
        }
        if (m.blooming() && t % 2 == 0) {
            double a = t * 0.23 + r.nextDouble() * 0.3, rr = 2.0;
            level.addParticle(p(GLINT, MycorhizeEntity.GLOW), m.getX() + Math.cos(a) * rr, m.getY() + 0.3 + r.nextDouble() * 3.6, m.getZ() + Math.sin(a) * rr, 0, 0.02, 0);
            level.addParticle(p(DUST, MycorhizeEntity.SPORE), m.getX() + j(r, 5), m.getY() + 3.5 + r.nextDouble(), m.getZ() + j(r, 5), 0, -0.02, 0);
        }
        if (m.clientAttack() == MycorhizeAnims.VESSES && t % 2 == 0) {
            for (int s = -1; s <= 1; s += 2) {
                Vec3 c = m.sac(1.0F, s);
                level.addParticle(p(DUST, MycorhizeEntity.SPORE), c.x + j(r, 0.3), c.y + 0.2, c.z + j(r, 0.3), 0, 0.03, 0);
            }
        }
    }

    static void ronceraineTick(RonceraineEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // elle se fane : petales qui tombent, feuilles mortes, le pollen s'eteint
            if (t % 2 == 0) {
                Vec3 c = m.crown(1.0F);
                level.addParticle(p(SHARD, RonceraineEntity.ROSE), c.x + j(r, 1.6), c.y + j(r, 0.6), c.z + j(r, 1.6), 0, -0.05, 0);
                level.addParticle(p(SHARD, 0x6E5A2A), m.getX() + j(r, 2.0), m.getY() + 0.5 + r.nextDouble() * 2.5, m.getZ() + j(r, 2.0), 0, -0.03, 0);
            }
            return;
        }
        // pollen qui s'echappe de la rose, abeilles autour de la ruche, petales qui tombent parfois, feuilles a ses pieds
        if (t % 4 == 0) {
            Vec3 c = m.crown(1.0F);
            level.addParticle(p(GLINT, RonceraineEntity.POLLEN), c.x + j(r, 0.6), c.y + 0.2, c.z + j(r, 0.6), 0, 0.02, 0);
        }
        if (t % 5 == 0) {
            Vec3 c = m.hive(1.0F);
            double a = t * 0.4;
            level.addParticle(p(DUST, 0x1A1004), c.x + Math.cos(a) * 0.5, c.y + j(r, 0.4), c.z + Math.sin(a) * 0.5, 0, 0, 0);
        }
        if (t % 23 == 0) {
            Vec3 c = m.crown(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.CHERRY_LEAVES, c.x + j(r, 1.4), c.y, c.z + j(r, 1.4), 0, 0, 0);
        }
        if (m.communing() && t % 2 == 0) {
            double a = t * 0.21 + r.nextDouble() * 0.3, rr = 1.8;
            level.addParticle(p(GLINT, RonceraineEntity.SUN), m.getX() + Math.cos(a) * rr, m.getY() + 0.3 + r.nextDouble() * 4, m.getZ() + Math.sin(a) * rr, 0, 0.03, 0);
        }
        if (m.clientAttack() == RonceraineAnims.PETALES && t % 1 == 0) {
            Vec3 c = m.crown(1.0F);
            level.addParticle(p(SHARD, RonceraineEntity.ROSE), c.x + j(r, 1.2), c.y, c.z + j(r, 1.2), j(r, 0.3), 0.05, j(r, 0.3));
        }
        if (m.clientAttack() == RonceraineAnims.ESSAIM && t % 2 == 0) {
            Vec3 c = m.hive(1.0F);
            level.addParticle(p(GLINT, RonceraineEntity.POLLEN), c.x, c.y, c.z, j(r, 0.2), 0.03, j(r, 0.2));
        }
    }

    static void morvranTick(MorvranEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il sombre : bulles qui remontent, la lueur s'echappe, la brume se referme
            if (t % 2 == 0) {
                level.addParticle(net.minecraft.core.particles.ParticleTypes.BUBBLE_POP, m.getX() + j(r, 2), m.getY() + 0.1, m.getZ() + j(r, 2), 0, 0.05, 0);
                level.addParticle(p(GLINT, MorvranEntity.GHOST), m.getX() + j(r, 1.6), m.getY() + 0.5 + r.nextDouble() * 2, m.getZ() + j(r, 1.6), 0, 0.04, 0);
            }
            if (m.deathTime > 30 && t % 3 == 0) {
                level.addParticle(p(DUST, MorvranEntity.MIST), m.getX() + j(r, 3), m.getY() + 0.3, m.getZ() + j(r, 3), 0, 0.02, 0);
            }
            return;
        }
        if (m.isInvisible()) {
            if (t % 2 == 0) level.addParticle(p(DUST, MorvranEntity.MIST), m.getX() + j(r, 1.5), m.getY() + r.nextDouble() * 3, m.getZ() + j(r, 1.5), 0, 0.01, 0);
            return;
        }
        // la mer ne l'a pas lache : il ruisselle, la lanterne luit, la brume traine a ses pieds
        if (t % 4 == 0) {
            level.addParticle(net.minecraft.core.particles.ParticleTypes.FALLING_WATER, m.getX() + j(r, 1.6), m.getY() + 1.0 + r.nextDouble() * 2.4,
                    m.getZ() + j(r, 1.6), 0, 0, 0);
        }
        if (t % 5 == 0) {
            Vec3 l = m.lantern(1.0F);
            level.addParticle(p(GLINT, MorvranEntity.GHOST), l.x + j(r, 0.3), l.y + j(r, 0.3), l.z + j(r, 0.3), 0, 0.02, 0);
        }
        if (t % 9 == 0) {
            Vec3 c = m.chest(1.0F);
            level.addParticle(p(SPARK, MorvranEntity.PALE), c.x + j(r, 0.5), c.y + j(r, 0.5), c.z + j(r, 0.5), 0, 0, 0);
        }
        if (t % 6 == 0) {
            level.addParticle(p(DUST, MorvranEntity.MIST), m.getX() + j(r, 2.4), m.getY() + 0.15, m.getZ() + j(r, 2.4), j(r, 0.02), 0.004, j(r, 0.02));
        }
        if (m.calling() && t % 2 == 0) {
            double a = t * 0.27 + r.nextDouble() * 0.3, rr = 1.9;
            level.addParticle(p(GLINT, MorvranEntity.GHOST), m.getX() + Math.cos(a) * rr, m.getY() + 0.4 + r.nextDouble() * 3.4, m.getZ() + Math.sin(a) * rr, 0, 0.02, 0);
        }
        int atk = m.clientAttack();
        if ((atk == MorvranAnims.BORDEE || atk == MorvranAnims.CLOCHE) && t % 2 == 0) {
            Vec3 l = m.lantern(1.0F).add(0, 2.4, 0);
            level.addParticle(p(GLINT, MorvranEntity.PALE), l.x + j(r, 0.6), l.y + j(r, 0.6), l.z + j(r, 0.6), 0, 0.04, 0);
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

    static void vesperalTick(VesperalEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il tombe en poussiere : os et poussiere, l'ame s'echappe vers la voute
            if (t % 2 == 0) {
                level.addParticle(p(DUST, 0x837556), m.getX() + j(r, 1.6), m.getY() + 0.5 + r.nextDouble() * 2.5, m.getZ() + j(r, 1.6), 0, -0.03, 0);
                Vec3 c = m.heart(1.0F);
                level.addParticle(p(GLINT, VesperalEntity.LILAC), c.x + j(r, 0.4), c.y, c.z + j(r, 0.4), 0, 0.08, 0);
            }
            return;
        }
        // flammes d'ame des cierges, ame qui monte de la cage, brume sous la soutane, fumee de l'encensoir
        if (t % 3 == 0) {
            Vec3 c = m.candles(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SOUL_FIRE_FLAME, c.x + j(r, 0.35), c.y + 0.1, c.z + j(r, 0.35), 0, 0.01, 0);
        }
        if (t % 5 == 0) {
            Vec3 c = m.heart(1.0F);
            level.addParticle(p(GLINT, VesperalEntity.LILAC), c.x + j(r, 0.25), c.y + j(r, 0.3), c.z + j(r, 0.25), 0, 0.02, 0);
        }
        if (t % 2 == 0) {
            level.addParticle(p(DUST, VesperalEntity.SOUL), m.getX() + j(r, 0.9), m.getY() + 0.15, m.getZ() + j(r, 0.9), j(r, 0.02), 0.0, j(r, 0.02));
        }
        if (t % 4 == 0) {
            Vec3 c = m.censer(1.0F);
            level.addParticle(p(DUST, VesperalEntity.SMOKE), c.x + j(r, 0.15), c.y + 0.1, c.z + j(r, 0.15), 0, 0.03, 0);
        }
        int atk = m.clientAttack();
        if ((m.singing() || atk == VesperalAnims.ACCORD || atk == VesperalAnims.NOTES || atk == VesperalAnims.DIES_IRAE) && t % 2 == 0) {
            Vec3 c = m.organ(1.0F);
            level.addParticle(p(GLINT, VesperalEntity.LILAC), c.x + j(r, 0.8), c.y + j(r, 0.3), c.z + j(r, 0.8), 0, 0.05, 0);
        }
    }

    static void fornaxTick(FornaxEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // le foyer s'eteint : fumee noire de la cheminee, dernieres braises qui tombent
            if (t % 2 == 0) {
                Vec3 c = m.chimney(1.0F);
                level.addParticle(net.minecraft.core.particles.ParticleTypes.LARGE_SMOKE, c.x + j(r, 0.2), c.y, c.z + j(r, 0.2), 0, 0.06, 0);
                Vec3 f = m.furnace(1.0F);
                if (m.deathTime < 40) level.addParticle(p(GLINT, FornaxEntity.EMBER), f.x + j(r, 0.4), f.y + j(r, 0.4), f.z + j(r, 0.4), 0, -0.04, 0);
            }
            return;
        }
        // cheminee qui fume (plus fort pendant la forge), braises du foyer, lingot chauffe a blanc, escarbilles
        Vec3 c = m.chimney(1.0F);
        if (t % (m.forging() ? 1 : 3) == 0) {
            level.addParticle(net.minecraft.core.particles.ParticleTypes.LARGE_SMOKE, c.x + j(r, 0.15), c.y + 0.1, c.z + j(r, 0.15), j(r, 0.01), 0.07, j(r, 0.01));
        }
        if (t % 4 == 0) level.addParticle(p(GLINT, FornaxEntity.EMBER), c.x + j(r, 0.15), c.y + 0.1, c.z + j(r, 0.15), j(r, 0.03), 0.1, j(r, 0.03));
        if (t % 3 == 0) {
            Vec3 f = m.furnace(1.0F);
            level.addParticle(p(SPARK, FornaxEntity.HOT), f.x + j(r, 0.3), f.y + j(r, 0.25), f.z + j(r, 0.3), j(r, 0.03), 0.06, j(r, 0.03));
        }
        if (t % 5 == 0) {
            Vec3 g = m.ingot(1.0F);
            level.addParticle(p(GLINT, FornaxEntity.HOT), g.x + j(r, 0.15), g.y + 0.05, g.z + j(r, 0.15), 0, 0.03, 0);
        }
        int atk = m.clientAttack();
        if ((atk == FornaxAnims.SOUFFLET || atk == FornaxAnims.FORGE || m.forging()) && t % 2 == 0) {
            for (int s = -1; s <= 1; s += 2) {
                Vec3 b = m.bellows(1.0F, s);
                level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, b.x, b.y, b.z, j(r, 0.04), -0.05, j(r, 0.04));
            }
        }
        if (atk == FornaxAnims.COULEE && t % 1 == 0) {
            Vec3 f = m.furnace(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.LAVA, f.x, f.y - 0.3, f.z, 0, 0, 0);
        }
    }
    static void ysoldeTick(YsoldeEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // l'ame s'echappe du medaillon brise : givre qui monte, la robe retombe en brume
            if (t % 2 == 0) {
                Vec3 h = m.heart(1.0F);
                level.addParticle(p(GLINT, YsoldeEntity.FROST), h.x + j(r, 0.3), h.y + j(r, 0.3), h.z + j(r, 0.3), 0, 0.06, 0);
                level.addParticle(p(DUST, YsoldeEntity.SPECTRE), m.getX() + j(r, 1.0), m.getY() + 0.3, m.getZ() + j(r, 1.0), 0, 0.01, 0);
            }
            return;
        }
        if (m.balling()) return;                                         // au bal, rien ne doit la distinguer de ses doubles
        // flammes fantomes du candelabre, brume qui s'effiloche au bas de la robe
        if (t % 3 == 0) {
            Vec3 c = m.candles(1.0F);
            level.addParticle(p(GLINT, YsoldeEntity.SPECTRE), c.x + j(r, 0.25), c.y + 0.1, c.z + j(r, 0.25), 0, 0.03, 0);
        }
        if (t % 4 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(DUST, YsoldeEntity.SPECTRE), m.getX() + Math.cos(a) * 0.9, m.getY() + 0.2 + r.nextDouble() * 0.4,
                    m.getZ() + Math.sin(a) * 0.9, Math.cos(a) * 0.02, 0.01, Math.sin(a) * 0.02);
        }
        int atk = m.clientAttack();
        if (atk == YsoldeAnims.VALSE && t % 1 == 0) {
            level.addParticle(p(GLINT, YsoldeEntity.FROST), m.getX() + j(r, 1.0), m.getY() + 0.5 + r.nextDouble(), m.getZ() + j(r, 1.0), 0, 0.02, 0);
        }
        if (atk == YsoldeAnims.SOUPIR && t % 2 == 0) {
            Vec3 b = m.mouth(1.0F);
            level.addParticle(p(GLINT, YsoldeEntity.FROST), b.x, b.y, b.z, j(r, 0.04), 0.02, j(r, 0.04));
        }
    }

    static void jadeonTick(JadeonEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // le halo se brise : eclats de jade qui tombent, lueurs d'or qui s'eteignent
            if (t % 2 == 0) {
                Vec3 h = m.halo(1.0F);
                level.addParticle(p(SHARD, JadeonEntity.JADE), h.x + j(r, 0.8), h.y + j(r, 0.8), h.z + j(r, 0.8), j(r, 0.1), 0.05, j(r, 0.1));
                level.addParticle(p(GLINT, JadeonEntity.GOLD), h.x + j(r, 0.6), h.y + j(r, 0.6), h.z + j(r, 0.6), 0, 0.03, 0);
            }
            return;
        }
        // poussiere d'or qui tombe du halo, souffle d'esprit sous le lotus qui flotte
        if (t % 3 == 0) {
            Vec3 h = m.halo(1.0F);
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(GLINT, JadeonEntity.GOLD), h.x + Math.cos(a) * 0.9, h.y + Math.sin(a) * 0.9, h.z, 0, -0.01, 0);
        }
        if (t % 4 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(DUST, JadeonEntity.SPIRIT), m.getX() + Math.cos(a) * 1.1, m.getY() + 0.15, m.getZ() + Math.sin(a) * 1.1,
                    Math.cos(a) * 0.02, 0.005, Math.sin(a) * 0.02);
        }
        if (m.meditating() && t % 2 == 0) {                              // les yeux d'or brulent pendant le regard
            Vec3 e = m.eyes(1.0F);
            level.addParticle(p(GLINT, JadeonEntity.GOLD), e.x + j(r, 0.15), e.y + j(r, 0.08), e.z + j(r, 0.15), 0, 0.01, 0);
        }
        int atk = m.clientAttack();
        if (atk == JadeonAnims.DRAGON && t % 2 == 0) {
            Vec3 s = m.scepter(1.0F);
            level.addParticle(p(GLINT, JadeonEntity.SPIRIT), s.x + j(r, 0.2), s.y + j(r, 0.2), s.z + j(r, 0.2), 0, 0.03, 0);
        }
        if (atk == JadeonAnims.PAUME && t % 2 == 0) {
            Vec3 s = m.palm(1.0F);
            level.addParticle(p(GLINT, JadeonEntity.GOLD), s.x + j(r, 0.2), s.y + j(r, 0.2), s.z + j(r, 0.2), 0, 0.02, 0);
        }
    }

    static void thalassarTick(ThalassarEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il sombre : remous, ecume et lueurs qui s'eteignent
            if (t % 2 == 0) {
                level.addParticle(net.minecraft.core.particles.ParticleTypes.SPLASH, m.getX() + j(r, 1.6), m.getY() + 0.3, m.getZ() + j(r, 1.6), 0, 0.1, 0);
                Vec3 l = m.lure(1.0F);
                level.addParticle(p(GLINT, ThalassarEntity.CYAN), l.x + j(r, 0.6), l.y + j(r, 0.6), l.z + j(r, 0.6), 0, -0.02, 0);
            }
            return;
        }
        // le leurre luit et seme des lueurs, l'eau ruisselle de la gueule, remous a la base du corps
        if (t % 3 == 0) {
            Vec3 l = m.lure(1.0F);
            level.addParticle(p(GLINT, ThalassarEntity.CYAN), l.x + j(r, 0.15), l.y + j(r, 0.15), l.z + j(r, 0.15), 0, -0.01, 0);
        }
        if (t % 5 == 0) {
            Vec3 mo = m.mouth(1.0F);
            level.addParticle(p(DUST, 0x6FC8DA), mo.x + j(r, 0.3), mo.y - 0.3, mo.z + j(r, 0.3), 0, -0.06, 0);
        }
        if (t % 4 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SPLASH, m.getX() + Math.cos(a) * 1.3, m.getY() + 0.15, m.getZ() + Math.sin(a) * 1.3, 0, 0.05, 0);
        }
        if (m.inAbyss() && t % 2 == 0) {                                // le gouffre tourne : ecume en spirale
            double a = t * 0.3 + r.nextDouble() * 0.5;
            double rr = 1.5 + r.nextDouble() * 2.8;
            level.addParticle(p(GLINT, ThalassarEntity.FOAM), m.getX() + Math.cos(a) * rr, m.getY() + 0.2, m.getZ() + Math.sin(a) * rr,
                    -Math.sin(a) * 0.1, 0.01, Math.cos(a) * 0.1);
        }
        int atk = m.clientAttack();
        if ((atk == ThalassarAnims.TROMBE || atk == ThalassarAnims.CRACHE) && t % 2 == 0) {
            Vec3 mo = m.mouth(1.0F);
            level.addParticle(p(GLINT, ThalassarEntity.FOAM), mo.x + j(r, 0.3), mo.y + j(r, 0.3), mo.z + j(r, 0.3), 0, 0.02, 0);
        }
    }

    static void palimpsesteTick(PalimpsesteEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il tombe en lambeaux : pages qui s'envolent, lueurs qui s'eteignent
            if (t % 2 == 0) {
                Vec3 c = m.chest(1.0F);
                level.addParticle(p(SHARD, PalimpsesteEntity.PARCH), c.x + j(r, 1.2), c.y + j(r, 1.2), c.z + j(r, 1.2), j(r, 0.2), 0.08, j(r, 0.2));
                level.addParticle(p(GLINT, PalimpsesteEntity.ARCANE), c.x + j(r, 1.0), c.y + j(r, 1.0), c.z + j(r, 1.0), 0, 0.03, 0);
            }
            return;
        }
        // flammes bleues des chandelles, lueur de l'oeil, pages qui tournent sous lui, encre qui goutte de la gueule
        if (t % 3 == 0) {
            Vec3 c = m.candles(1.0F);
            level.addParticle(p(GLINT, PalimpsesteEntity.ARCANE), c.x + j(r, 0.6), c.y + 0.1, c.z + j(r, 0.4), 0, 0.03, 0);
        }
        if (t % 5 == 0) {
            Vec3 e = m.eye(1.0F);
            level.addParticle(p(GLINT, PalimpsesteEntity.PALE), e.x + j(r, 0.2), e.y + j(r, 0.2), e.z + j(r, 0.2), 0, 0.01, 0);
        }
        if (t % 9 == 0) {
            Vec3 mo = m.mouth(1.0F);
            level.addParticle(p(DUST, 0x161A42), mo.x + j(r, 0.6), mo.y - 0.2, mo.z + j(r, 0.4), 0, -0.05, 0);
        }
        boolean riddle = m.inRiddle();
        if (t % (riddle ? 1 : 3) == 0) {
            double a = t * 0.12 + r.nextDouble() * Math.PI * 2;
            double rr = (riddle ? 2.2 : 1.6) + r.nextDouble() * 0.6;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.ENCHANT, m.getX() + Math.cos(a) * rr, m.getY() + 0.3 + r.nextDouble() * 1.2,
                    m.getZ() + Math.sin(a) * rr, -Math.sin(a) * 0.3, 0.1, Math.cos(a) * 0.3);
        }
        int atk = m.clientAttack();
        if ((atk == PalimpsesteAnims.RUNES || atk == PalimpsesteAnims.PAGES) && t % 2 == 0) {
            Vec3 b = atk == PalimpsesteAnims.RUNES ? m.quill(1.0F) : m.spellbook(1.0F);
            level.addParticle(p(GLINT, PalimpsesteEntity.ARCANE), b.x + j(r, 0.3), b.y + j(r, 0.3), b.z + j(r, 0.3), 0, 0.02, 0);
        }
    }

    static void cycloneTick(CycloneEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // le cyclone se defait en nuees, la foudre s'echappe du marbre
            if (t % 2 == 0) {
                Vec3 c = m.funnel(1.0F).add(0, 1.0 + r.nextDouble() * 3, 0);
                level.addParticle(net.minecraft.core.particles.ParticleTypes.CLOUD, c.x + j(r, 1.6), c.y, c.z + j(r, 1.6), j(r, 0.1), 0.02, j(r, 0.1));
                level.addParticle(net.minecraft.core.particles.ParticleTypes.ELECTRIC_SPARK, c.x + j(r, 1.0), c.y + 1, c.z + j(r, 1.0), 0, 0.05, 0);
            }
            return;
        }
        // nuees qui tournent au pied du cyclone, etincelles dans la couronne et sur le javelot, l'oeil qui luit
        if (t % 2 == 0) {
            double a = t * 0.35 + r.nextDouble();
            Vec3 f = m.funnel(1.0F);
            double rr = 0.6 + r.nextDouble() * 1.4;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.CLOUD, f.x + Math.cos(a) * rr, f.y + r.nextDouble() * 2.2, f.z + Math.sin(a) * rr,
                    -Math.sin(a) * 0.12, 0.03, Math.cos(a) * 0.12);
        }
        if (t % 6 == 0) {
            Vec3 c = m.crown(1.0F);
            level.addParticle(p(GLINT, CycloneEntity.BOLT), c.x + j(r, 0.7), c.y + j(r, 0.3), c.z + j(r, 0.7), 0, 0.02, 0);
        }
        if (t % 5 == 0) {
            Vec3 s = m.spear(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.ELECTRIC_SPARK, s.x + j(r, 0.3), s.y + j(r, 0.6), s.z + j(r, 0.3), 0, 0.02, 0);
        }
        if (m.inEye() && t % 2 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.CLOUD, m.getX() + Math.cos(a) * 2.2, m.getY() - r.nextDouble() * 3, m.getZ() + Math.sin(a) * 2.2,
                    -Math.sin(a) * 0.2, 0.05, Math.cos(a) * 0.2);
        }
        int atk = m.clientAttack();
        if (atk == CycloneAnims.ECLAIRS && t % 2 == 0) {
            Vec3 s = m.spear(1.0F);
            level.addParticle(p(GLINT, CycloneEntity.WHITE), s.x + j(r, 0.5), s.y + 0.5 + r.nextDouble(), s.z + j(r, 0.5), 0, 0.08, 0);
        }
        if (atk == CycloneAnims.GRELE && t % 2 == 0) {
            Vec3 o = m.orb(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SNOWFLAKE, o.x + j(r, 0.5), o.y + j(r, 0.5), o.z + j(r, 0.5), 0, 0.02, 0);
        }
    }

    static void cadranTick(CadranEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il se disloque : ressorts et eclats de laiton, la chaudiere s'eteint en fumee
            if (t % 2 == 0) {
                Vec3 c = m.face(1.0F);
                level.addParticle(p(SHARD, CadranEntity.BRASS), c.x + j(r, 1.0), c.y + j(r, 1.2), c.z + j(r, 1.0), j(r, 0.2), 0.06, j(r, 0.2));
                level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, c.x + j(r, 0.8), c.y + j(r, 1.0), c.z + j(r, 0.8), 0, 0.04, 0);
            }
            return;
        }
        // braises aux ouies de la chaudiere, vapeur au clocheton, etincelles de laiton sur les engrenages, sable qui luit
        if (t % 4 == 0) {
            Vec3 v = m.vents(1.0F, r.nextBoolean() ? 1 : -1);
            level.addParticle(p(GLINT, CadranEntity.AMBER), v.x + j(r, 0.1), v.y + j(r, 0.6), v.z + j(r, 0.4), j(r, 0.02), 0.02, j(r, 0.02));
        }
        if (t % 9 == 0) {
            Vec3 b = m.bell(1.0F);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.WHITE_SMOKE, b.x + j(r, 0.3), b.y + 0.8, b.z + j(r, 0.3), 0, 0.03, 0);
        }
        if (t % 7 == 0) {
            Vec3 h = m.hourglass(1.0F);
            level.addParticle(p(GLINT, 0xFFD080), h.x + j(r, 0.1), h.y + j(r, 0.15), h.z + j(r, 0.1), 0, -0.01, 0);
        }
        if (m.inClock() && t % 2 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(GLINT, CadranEntity.BRASS), m.getX() + Math.cos(a) * 1.8, m.getY() + 0.5 + r.nextDouble() * 4.5, m.getZ() + Math.sin(a) * 1.8,
                    0, 0.04, 0);
        }
        int atk = m.clientAttack();
        if ((atk == CadranAnims.AIGUILLE || atk == CadranAnims.REMBOBINE) && t % 2 == 0) {
            Vec3 b = m.blade(1.0F);
            level.addParticle(p(GLINT, CadranEntity.AMBER), b.x + j(r, 0.3), b.y + j(r, 0.3), b.z + j(r, 0.3), 0, 0.01, 0);
        }
        if (atk == CadranAnims.ARRET && t % 2 == 0) {
            Vec3 h = m.hourglass(1.0F);
            level.addParticle(p(GLINT, CadranEntity.TIME), h.x + j(r, 0.4), h.y + j(r, 0.4), h.z + j(r, 0.4), 0, 0.02, 0);
        }
    }

    static void invictusTick(InvictusEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il se fend : eclats de marbre, l'or des felures qui s'echappe
            if (t % 2 == 0) {
                Vec3 c = m.chest(1.0F);
                level.addParticle(p(SHARD, InvictusEntity.MARBLE), c.x + j(r, 1.0), c.y + j(r, 1.4), c.z + j(r, 1.0), j(r, 0.2), 0.05, j(r, 0.2));
                level.addParticle(p(GLINT, InvictusEntity.GOLD), c.x + j(r, 0.8), c.y + j(r, 1.2), c.z + j(r, 0.8), 0, 0.04, 0);
            }
            return;
        }
        // or qui luit dans les felures, yeux d'or derriere la grille, sable souleve par les pas
        if (t % 4 == 0) {
            Vec3 c = m.chest(1.0F);
            level.addParticle(p(GLINT, InvictusEntity.GOLD), c.x + j(r, 0.9), c.y + j(r, 1.6), c.z + j(r, 0.9), 0, 0.015, 0);
        }
        if (t % 7 == 0) {
            Vec3 v = m.visor(1.0F);
            level.addParticle(p(GLINT, 0xFFF0B0), v.x + j(r, 0.15), v.y + j(r, 0.1), v.z + j(r, 0.15), 0, 0.005, 0);
        }
        if (m.getDeltaMovement().horizontalDistanceSqr() > 0.002 && t % 3 == 0)
            level.addParticle(p(DUST, InvictusEntity.SAND), m.getX() + j(r, 0.9), m.getY() + 0.1, m.getZ() + j(r, 0.9), j(r, 0.03), 0.03, j(r, 0.03));
        if (m.inGames() && t % 3 == 0) {
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(GLINT, InvictusEntity.GOLD), m.getX() + Math.cos(a) * 1.6, m.getY() + 0.2 + r.nextDouble() * 3.5, m.getZ() + Math.sin(a) * 1.6,
                    0, 0.05, 0);
        }
        int atk = m.clientAttack();
        if ((atk == InvictusAnims.TAILLE || atk == InvictusAnims.PILUMS) && t % 2 == 0) {
            Vec3 b = m.blade(1.0F);
            level.addParticle(p(GLINT, InvictusEntity.GOLD), b.x + j(r, 0.3), b.y + j(r, 0.3), b.z + j(r, 0.3), 0, 0.01, 0);
        }
        if (atk == InvictusAnims.SABLE && t % 1 == 0) {
            Vec3 s = m.shield(1.0F);
            level.addParticle(p(DUST, InvictusEntity.SAND), s.x + j(r, 0.5), m.getY() + 0.2, s.z + j(r, 0.5), j(r, 0.1), 0.06, j(r, 0.1));
        }
    }

    static void alchimereTick(AlchimereEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // il se dissout : bulles et vapeur qui montent de la cuve
            if (t % 2 == 0) {
                Vec3 v = m.vatTop(1.0F);
                level.addParticle(p(DUST, AlchimereEntity.ACID), v.x + j(r, 1.0), v.y - 0.5, v.z + j(r, 1.0), 0, 0.06, 0);
                level.addParticle(net.minecraft.core.particles.ParticleTypes.CLOUD, v.x + j(r, 0.8), v.y, v.z + j(r, 0.8), 0, 0.04, 0);
            }
            return;
        }
        // fumee de la cheminee, bulles qui crevent au-dessus de la cuve, gouttes d'acide sous le chassis
        if (t % 4 == 0) {
            Vec3 c = m.chimney(1.0F);
            level.addParticle(p(DUST, m.neutralizing() ? AlchimereEntity.STEAM : 0x9AA890), c.x + j(r, 0.1), c.y, c.z + j(r, 0.1), j(r, 0.01), 0.05, j(r, 0.01));
        }
        if (t % 3 == 0) {
            Vec3 v = m.vatTop(1.0F);
            level.addParticle(p(GLINT, AlchimereEntity.PALE), v.x + j(r, 0.5), v.y, v.z + j(r, 0.5), 0, 0.03, 0);
        }
        if (t % 6 == 0) level.addParticle(p(DUST, AlchimereEntity.ACID), m.getX() + j(r, 0.3), m.getY() + 0.5, m.getZ() + j(r, 0.3), 0, -0.05, 0);
        if (m.neutralizing() && t % 2 == 0) {                          // la cuve bout a gros bouillons
            Vec3 v = m.vatTop(1.0F);
            level.addParticle(p(DUST, AlchimereEntity.ACID), v.x + j(r, 0.6), v.y + 0.2, v.z + j(r, 0.6), j(r, 0.04), 0.08, j(r, 0.04));
        }
        int atk = m.clientAttack();
        if (atk == AlchimereAnims.JET && t % 2 == 0) {
            Vec3 s = m.hand(1.0F);
            level.addParticle(p(DUST, AlchimereEntity.ACID), s.x + j(r, 0.2), s.y + j(r, 0.2), s.z + j(r, 0.2), 0, -0.02, 0);
        }
        if (atk == AlchimereAnims.PINCE && t % 2 == 0) {
            Vec3 s = m.claw(1.0F);
            level.addParticle(p(SPARK, AlchimereEntity.BRASS), s.x + j(r, 0.2), s.y + j(r, 0.2), s.z + j(r, 0.2), 0, 0.02, 0);
        }
    }

    static void silenceTick(SilenceEntity m) {
        Level level = m.level();
        RandomSource r = m.getRandom();
        int t = m.tickCount;
        if (m.deathTime > 0) {
            // le coeur se fend : eclats sarcelle, poussiere de pierre qui retombe
            if (t % 2 == 0) {
                Vec3 c = m.heart(1.0F);
                level.addParticle(p(GLINT, SilenceEntity.TEAL), c.x + j(r, 0.5), c.y + j(r, 0.5), c.z + j(r, 0.5), j(r, 0.08), 0.04, j(r, 0.08));
                level.addParticle(p(DUST, SilenceEntity.STONE), c.x + j(r, 1.2), c.y + r.nextDouble(), c.z + j(r, 1.2), 0, -0.04, 0);
            }
            return;
        }
        // le coeur luit dans la poitrine ouverte, poussiere qui tombe de l'ourlet, lueur qui coule des yeux du masque
        if (t % 5 == 0) {
            Vec3 c = m.heart(1.0F);
            level.addParticle(p(GLINT, SilenceEntity.TEAL), c.x + j(r, 0.25), c.y + j(r, 0.25), c.z + j(r, 0.25), 0, 0.01, 0);
        }
        if (t % 4 == 0) {
            Vec3 h = m.hem(1.0F);
            double a = r.nextDouble() * Math.PI * 2;
            level.addParticle(p(DUST, SilenceEntity.STONE), h.x + Math.cos(a) * 1.4, h.y + 0.1, h.z + Math.sin(a) * 1.4, 0, 0.01, 0);
        }
        if (t % 9 == 0) {
            Vec3 k = m.mask(1.0F);
            level.addParticle(p(DUST, SilenceEntity.TEAL), k.x + j(r, 0.2), k.y - 0.1, k.z + j(r, 0.2), 0, -0.03, 0);
        }
        if (m.inMaze() && t % 3 == 0) {
            Vec3 c = m.heart(1.0F);
            double a = r.nextDouble() * Math.PI * 2, rr = 0.6 + r.nextDouble() * 0.8;
            level.addParticle(p(GLINT, SilenceEntity.WHITE), c.x + Math.cos(a) * rr, c.y + j(r, 0.4), c.z + Math.sin(a) * rr, -Math.cos(a) * 0.03, 0, -Math.sin(a) * 0.03);
        }
    }
}
