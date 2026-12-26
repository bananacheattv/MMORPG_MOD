package com.mmorpg.entity.feu;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules de la famille de feu calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class FireFamilyFx {
    private FireFamilyFx() {
    }

    private static void ember(Level level, Vec3 p, double spread, double vy, RandomSource r) {
        level.addParticle(FireFamilyRegistry.EMBER.get(), p.x + (r.nextDouble() - 0.5) * spread, p.y + (r.nextDouble() - 0.5) * spread,
                p.z + (r.nextDouble() - 0.5) * spread, (r.nextDouble() - 0.5) * 0.02, vy, (r.nextDouble() - 0.5) * 0.02);
    }

    private static void flame(Level level, Vec3 p, double spread, double vy, RandomSource r) {
        level.addParticle(FireFamilyRegistry.FLAME.get(), p.x + (r.nextDouble() - 0.5) * spread, p.y + (r.nextDouble() - 0.5) * spread,
                p.z + (r.nextDouble() - 0.5) * spread, 0, vy, 0);
    }

    // ---------------------------------------------------------------------------------------------- commun

    static void shotTick(FireShotEntity s) {
        Level level = s.level();
        RandomSource r = s.getRandom();
        if (s.kind() == FireShotEntity.ORB) {
            Vec3 p = s.position();
            flame(level, p, 0.25, 0.01, r);
            if (r.nextInt(2) == 0) ember(level, p, 0.3, 0.03, r);
            if (r.nextInt(3) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), p.x, p.y, p.z, 0, 0.02, 0);
        }
    }

    static void hazardTick(FireHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        int t = h.tickCount;
        float rad = h.radius();
        if (h.kind() == FireHazardEntity.PILLAR) {
            if (t < FireHazardEntity.PILLAR_DELAY) {               // le sol se fend : braises et fumee qui suintent, de plus en plus
                int n = 1 + t / 8;
                for (int i = 0; i < n; i++) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(FireFamilyRegistry.EMBER.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.05, h.getZ() + Math.sin(a) * k, 0, 0.03 + t * 0.002, 0);
                }
                if (r.nextInt(3) == 0)
                    level.addParticle(FireFamilyRegistry.SMOKE.get(), h.getX() + (r.nextDouble() - 0.5) * rad, h.getY() + 0.1, h.getZ() + (r.nextDouble() - 0.5) * rad, 0, 0.02, 0);
            } else if (t < FireHazardEntity.PILLAR_DELAY + 12) {     // la colonne : flammes qui montent vite
                for (int i = 0; i < 4; i++) {
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad * 0.7;
                    level.addParticle(FireFamilyRegistry.FLAME.get(), h.getX() + Math.cos(a) * k, h.getY() + r.nextDouble() * 3.0, h.getZ() + Math.sin(a) * k,
                            0, 0.25 + r.nextDouble() * 0.15, 0);
                }
                ember(level, h.position().add(0, 2.0 + r.nextDouble() * 2, 0), rad, 0.2, r);
            } else if (r.nextInt(2) == 0) {
                level.addParticle(FireFamilyRegistry.SMOKE.get(), h.getX() + (r.nextDouble() - 0.5) * rad, h.getY() + 0.3 + r.nextDouble() * 2,
                        h.getZ() + (r.nextDouble() - 0.5) * rad, 0, 0.04, 0);
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- Djinnar

    static void djinnarTick(DjinnarEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == DjinnarAnims.FOUET) {
            float ms = e.animMillis(a);
            if (ms < 520) flame(level, e.hand(1.0F, true).add(0, ms > 250 ? 1.3 : 0.4, 0), 0.15, 0.02, r);     // la main s'embrase
        } else if (a == DjinnarAnims.ORBES) {
            float ms = e.animMillis(a);
            if (ms > 350 && ms < 1000) {          // trois orbes tournent autour de lui puis montent au-dessus de sa tete
                float k = Mth.clamp((ms - 650) / 300.0F, 0.0F, 1.0F);
                for (int i = 0; i < 3; i++) {
                    double ang = ms * 0.012 + i * Math.PI * 2 / 3, rad = 1.1 * (1 - k) + 0.6 * k;
                    Vec3 p = e.position().add(Math.cos(ang) * rad, 1.3 + 1.1 * k + 0.15 * Math.sin(ms * 0.02 + i), Math.sin(ang) * rad);
                    flame(level, p, 0.12, 0.0, r);
                    if (r.nextInt(2) == 0) ember(level, p, 0.2, 0.02, r);
                }
            }
        } else if (a == DjinnarAnims.COLONNE) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 800) {           // le feu se concentre entre ses mains jointes : flammes aspirees
                Vec3 c = e.position().add(-Mth.sin(yaw) * 0.55, 1.25, Mth.cos(yaw) * 0.55);
                double ang = r.nextDouble() * Math.PI * 2, k = 0.9;
                Vec3 from = c.add(Math.cos(ang) * k, (r.nextDouble() - 0.5) * k, Math.sin(ang) * k);
                Vec3 v = c.subtract(from).scale(0.15);
                level.addParticle(FireFamilyRegistry.FLAME.get(), from.x, from.y, from.z, v.x, v.y, v.z);
            } else if (ms >= 800 && ms < 1100) {  // bras au ciel : gerbe de braises
                ember(level, e.position().add(0, 2.9, 0), 0.6, 0.12, r);
            }
        } else if (a == DjinnarAnims.MIRAGE) {
            float ms = e.animMillis(a);
            if (ms < 600) {                        // il s'enroule : spirale de fumee et de flammes
                double ang = ms * 0.03, rad = 0.7 * (1 - ms / 600.0) + 0.2;
                Vec3 p = e.position().add(Math.cos(ang) * rad, 0.3 + ms / 600.0 * 1.6, Math.sin(ang) * rad);
                level.addParticle(FireFamilyRegistry.SMOKE.get(), p.x, p.y, p.z, 0, 0.02, 0);
                flame(level, p, 0.1, 0.02, r);
            }
        }
        if (!e.isAlive()) return;
        Vec3 tip = e.tailTip(1.0F);
        if (r.nextInt(2) == 0) ember(level, tip.add(0, 0.2, 0), 0.4, 0.04, r);               // le tourbillon crache des braises
        if (r.nextInt(3) == 0) flame(level, tip.add(0, 0.35 + r.nextDouble() * 0.4, 0), 0.4, 0.03, r);
        if (r.nextInt(6) == 0)                                                                 // la crete et la barbe fument
            level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 0.2, e.getY() + 2.35, e.getZ() + (r.nextDouble() - 0.5) * 0.2, 0, 0.03, 0);
        if (r.nextInt(e.alert() ? 3 : 8) == 0) {                                               // les mains brulent quand il a une cible
            Vec3 hd = e.hand(1.0F, r.nextBoolean());
            flame(level, hd, 0.12, 0.02, r);
        }
    }

    static void djinnarDeath(DjinnarEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime < 26 && r.nextInt(2) == 0)               // le tourbillon s'eteint en fumee
            level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.3 + r.nextDouble() * 0.6,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0.04, 0);
        if (e.deathTime > 10 && r.nextInt(2) == 0)               // le corps tombe en cendres
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.4 + r.nextDouble() * 0.8,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.8, 0, 0.01, 0);
        if (r.nextInt(3) == 0) ember(level, e.heart(1.0F), 0.3, 0.05, r);
    }
}
