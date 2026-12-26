package com.mmorpg.entity.gobelin;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules des gobelins calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class GoblinFx {
    private GoblinFx() {
    }

    // ---------------------------------------------------------------------------------------------- Gobelin cogneur

    static void cogneurTick(GobelinCogneurEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        Vec3 club = e.clubHead();
        if (a == GobelinCogneurAnims.COUP) {
            float ms = e.animMillis(a);
            if (ms < 520) {                                            // la massue levee rougeoie : braises qui s'envolent
                Vec3 top = e.position().add(0, 1.9, 0);
                for (int i = 0; i < 2; i++)
                    level.addParticle(GoblinRegistry.EMBER.get(), top.x + (r.nextDouble() - 0.5) * 0.4, top.y + r.nextDouble() * 0.3,
                            top.z + (r.nextDouble() - 0.5) * 0.4, 0, 0.03, 0);
            }
        } else if (a == GobelinCogneurAnims.TOURBILLON) {
            float ms = e.animMillis(a);
            if (ms > 550 && ms < 1250) {                              // traine de braises sur le cercle de la massue
                double ang = ms * 0.0185 + e.yBodyRot * Mth.DEG_TO_RAD;
                for (int i = 0; i < 3; i++) {
                    double k = ang - i * 0.35;
                    level.addParticle(GoblinRegistry.EMBER.get(), e.getX() + Math.cos(k) * 1.5, e.getY() + 0.7, e.getZ() + Math.sin(k) * 1.5,
                            0, 0.01, 0);
                }
                if (r.nextInt(2) == 0) level.addParticle(ParticleTypes.POOF, e.getX() + (r.nextDouble() - 0.5) * 2.4, e.getY() + 0.1,
                        e.getZ() + (r.nextDouble() - 0.5) * 2.4, 0, 0.02, 0);
            }
        } else if (a == GobelinCogneurAnims.BOND) {
            float ms = e.animMillis(a);
            if (ms > 350 && ms < 850)                                  // traine de braises pendant le saut
                level.addParticle(GoblinRegistry.EMBER.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.8 + r.nextDouble() * 0.6,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, -0.02, 0);
            else if (ms < 300 && r.nextInt(2) == 0)                   // il s'accroupit : poussiere aux pieds
                level.addParticle(ParticleTypes.POOF, e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.05, e.getZ() + (r.nextDouble() - 0.5) * 0.8,
                        0, 0.01, 0);
        }
        if (e.isAlive() && r.nextInt(12) == 0)                         // la massue fume doucement
            level.addParticle(GoblinRegistry.EMBER.get(), club.x + (r.nextDouble() - 0.5) * 0.2, club.y + 0.1, club.z + (r.nextDouble() - 0.5) * 0.2,
                    0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Gobelin surineur

    static void surineurTick(GobelinSurineurEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (e.isInvisible()) return;
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == GobelinSurineurAnims.LANCER && e.animMillis(a) < 480) {          // les lames se chargent de poison
            for (int i = 0; i < 2; i++) {
                double side = (i == 0 ? 1 : -1) * 0.35;
                level.addParticle(GoblinRegistry.SHADOW.get(), e.getX() + Mth.cos(yaw) * side, e.getY() + 0.8, e.getZ() + Mth.sin(yaw) * side,
                        0, 0.02, 0);
            }
        } else if (a == GobelinSurineurAnims.RUEE) {
            float ms = e.animMillis(a);
            if (ms < 330 && r.nextInt(2) == 0)                                       // il se tasse : ombre qui s'amasse aux pieds
                level.addParticle(GoblinRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.1, e.getZ() + (r.nextDouble() - 0.5) * 0.6,
                        0, 0.01, 0);
        } else if (a == GobelinSurineurAnims.FUMEE) {
            float ms = e.animMillis(a);
            if (ms < 440 && r.nextInt(2) == 0)                                       // la meche de la bombe crepite
                level.addParticle(GoblinRegistry.EMBER.get(), e.getX() + Mth.cos(yaw) * -0.35, e.getY() + 1.2, e.getZ() + Mth.sin(yaw) * -0.35, 0, 0.03, 0);
        }
        if (e.isAlive() && r.nextInt(8) == 0) {                                     // poison qui goutte des dagues
            double side = (r.nextBoolean() ? 1 : -1) * 0.38;
            level.addParticle(GoblinRegistry.SHADOW.get(), e.getX() + Mth.cos(yaw) * side, e.getY() + 0.45, e.getZ() + Mth.sin(yaw) * side, 0, -0.02, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- projectiles, zones

    static void shotTick(GoblinShotEntity s) {
        RandomSource r = s.getRandom();
        if (s.kind() == GoblinShotEntity.DAGGER && r.nextInt(2) == 0)
            s.level().addParticle(GoblinRegistry.SHADOW.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
        else if (s.isArrow() && r.nextInt(s.kind() == GoblinShotEntity.RAIN ? 4 : 2) == 0)
            s.level().addParticle(GoblinRegistry.SPARK.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
        else if (s.isBomb()) {
            if (s.kind() == GoblinShotEntity.FLASK) s.level().addParticle(GoblinRegistry.SPARK.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
            else {
                s.level().addParticle(GoblinRegistry.EMBER.get(), s.getX(), s.getY() + 0.3, s.getZ(), 0, 0.02, 0);
                if (r.nextInt(2) == 0) s.level().addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, s.getX(), s.getY() + 0.3, s.getZ(), 0, 0.01, 0);
            }
        }
    }

    static void hazardTick(GoblinHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        float rad = h.radius();
        if (h.kind() == GoblinHazardEntity.GAS) {
            float life = h.life(), t = h.tickCount;
            float fade = t > life - 25 ? Math.max(0, (life - t) / 25.0F) : 1.0F;
            int n = (int) (3 * fade + r.nextFloat());
            for (int i = 0; i < n; i++) {
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(GoblinRegistry.GAS.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.15 + r.nextDouble() * 1.2,
                        h.getZ() + Math.sin(ang) * k, -Math.sin(ang) * 0.012, 0.008, Math.cos(ang) * 0.012);
            }
            if (r.nextInt(3) == 0) {
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(GoblinRegistry.SPARK.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.1, h.getZ() + Math.sin(ang) * k, 0, 0.03, 0);
            }
            return;
        }
        if (h.kind() == GoblinHazardEntity.TOTEM) {
            if (r.nextInt(3) == 0)
                level.addParticle(GoblinRegistry.ZAP.get(), h.getX() + (r.nextDouble() - 0.5) * 0.5, h.getY() + 1.4 + r.nextDouble() * 0.5,
                        h.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0.01, 0);
            if (r.nextInt(2) == 0) {
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(GoblinRegistry.ZAP.get(), h.getX() + Math.cos(ang) * rad, h.getY() + 0.1, h.getZ() + Math.sin(ang) * rad, 0, 0.02, 0);
            }
            return;
        }
        if (h.kind() == GoblinHazardEntity.SMOKE) {
            float life = h.life(), t = h.tickCount;
            float fade = t > life - 25 ? Math.max(0, (life - t) / 25.0F) : 1.0F;
            int n = (int) (3 * fade + r.nextFloat());
            for (int i = 0; i < n; i++) {
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(GoblinRegistry.SMOKE.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.2 + r.nextDouble() * 1.6,
                        h.getZ() + Math.sin(a) * k, -Math.sin(a) * 0.015, 0.006, Math.cos(a) * 0.015);
            }
            if (r.nextInt(3) == 0) {
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(GoblinRegistry.SHADOW.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.1, h.getZ() + Math.sin(a) * k, 0, 0.02, 0);
            }
        }
    }

    // ---------------------------------------------------------------------------------------------- Gobelin archer

    static void archerTick(GobelinArcherEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : -1;
        boolean drawing = (a == GobelinArcherAnims.TIR && ms > 300 && ms < 690) || (a == GobelinArcherAnims.PLUIE && ms > 350 && ms < 740)
                || (a == GobelinArcherAnims.PIEGE && ms > 200 && ms < 490);
        if (drawing) {                                                         // la pointe de cristal se charge
            Vec3 tip = a == GobelinArcherAnims.PLUIE ? e.bow().add(0, 0.7, 0) : e.bow();
            for (int i = 0; i < 2; i++) {
                double ang = r.nextDouble() * Math.PI * 2, d = 0.5 + r.nextDouble() * 0.3;
                level.addParticle(GoblinRegistry.SPARK.get(), tip.x + Math.cos(ang) * d, tip.y + (r.nextDouble() - 0.5) * 0.6, tip.z + Math.sin(ang) * d,
                        -Math.cos(ang) * d * 0.12, 0, -Math.sin(ang) * d * 0.12);
            }
        } else if (a == GobelinArcherAnims.PIEGE && ms > 100 && ms < 600 && r.nextInt(2) == 0) {
            level.addParticle(GoblinRegistry.SPARK.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.3 + r.nextDouble() * 0.8,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, -0.02, 0);
        }
        if (e.isAlive() && r.nextInt(14) == 0) {                               // le carquois scintille
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            level.addParticle(GoblinRegistry.SPARK.get(), e.getX() + Mth.sin(yaw) * 0.3, e.getY() + 1.45, e.getZ() - Mth.cos(yaw) * 0.3, 0, 0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Gobelin chaman

    static void chamanTick(GobelinChamanEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : -1;
        if (a == GobelinChamanAnims.ECLAIR && ms > 150 && ms < 750) {          // la foudre s'accumule au-dessus du baton
            Vec3 tip = e.position().add(0, 3.0, 0);
            for (int i = 0; i < 3; i++)
                level.addParticle(GoblinRegistry.ZAP.get(), tip.x + (r.nextDouble() - 0.5) * 1.2, tip.y + (r.nextDouble() - 0.5) * 0.8,
                        tip.z + (r.nextDouble() - 0.5) * 1.2, 0, 0, 0);
        } else if (a == GobelinChamanAnims.TOTEM && ms > 200 && ms < 700 && r.nextInt(2) == 0) {
            Vec3 tip = e.staffTip();
            level.addParticle(GoblinRegistry.ZAP.get(), tip.x + (r.nextDouble() - 0.5) * 0.5, tip.y, tip.z + (r.nextDouble() - 0.5) * 0.5, 0, 0.02, 0);
        } else if (a == GobelinChamanAnims.ORBES && ms > 100 && ms < 1200) {   // l'energie tourne autour de la main levee
            Vec3 c = ms < 700 ? e.position().add(0, 2.3, 0) : e.palm();
            double ang = ms * 0.02;
            for (int i = 0; i < 3; i++) {
                double k = ang + i * Math.PI * 2 / 3;
                level.addParticle(GoblinRegistry.ZAP.get(), c.x + Math.cos(k) * 0.5, c.y + Math.sin(k * 2) * 0.1, c.z + Math.sin(k) * 0.5, 0, 0, 0);
            }
        }
        if (e.isAlive() && r.nextInt(10) == 0) {                                // le crane du baton crepite
            Vec3 tip = e.position().add(0, 1.9, 0);
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            level.addParticle(GoblinRegistry.ZAP.get(), tip.x - Mth.cos(yaw) * 0.45 - Mth.sin(yaw) * 0.25, tip.y, tip.z - Mth.sin(yaw) * 0.45 + Mth.cos(yaw) * 0.25,
                    0, 0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Gobelin artificier

    static void artificierTick(GobelinArtificierEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : -1;
        boolean lit = (a == GobelinArtificierAnims.BOMBE && ms < 600) || (a == GobelinArtificierAnims.GRAPPE && ms < 800);
        if (lit || (e.isAlive() && a < 0 && r.nextInt(6) == 0)) {             // la meche de la bombe tenue crepite
            Vec3 h = a == GobelinArtificierAnims.GRAPPE ? e.position().add(0, 2.4, 0) : e.bombHand().add(0, 0.25, 0);
            level.addParticle(GoblinRegistry.EMBER.get(), h.x, h.y, h.z, (r.nextDouble() - 0.5) * 0.04, 0.04, (r.nextDouble() - 0.5) * 0.04);
            if (lit && r.nextInt(3) == 0) level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, h.x, h.y + 0.1, h.z, 0, 0.02, 0);
        }
        if (a == GobelinArtificierAnims.FIOLE && ms < 450 && r.nextInt(2) == 0) {   // la fiole bouillonne
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            level.addParticle(GoblinRegistry.SPARK.get(), e.getX() + Mth.cos(yaw) * 0.35, e.getY() + 1.0, e.getZ() + Mth.sin(yaw) * 0.35, 0, 0.03, 0);
        }
        if (e.isAlive() && r.nextInt(20) == 0) {                                // le tonnelet fume
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            level.addParticle(net.minecraft.core.particles.ParticleTypes.SMOKE, e.getX() + Mth.sin(yaw) * 0.35, e.getY() + 1.3, e.getZ() - Mth.cos(yaw) * 0.35,
                    0, 0.02, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Chef de guerre (boss)

    static void chefTick(GobelinChefDeGuerreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : -1;
        Vec3 axe = e.axe(1.0F);
        if (e.isAlive() && r.nextInt(a >= 0 ? 2 : 8) == 0)                     // les runes de la hache rougeoient
            level.addParticle(GoblinRegistry.EMBER.get(), axe.x + (r.nextDouble() - 0.5) * 0.4, axe.y + (r.nextDouble() - 0.5) * 0.4,
                    axe.z + (r.nextDouble() - 0.5) * 0.4, 0, 0.03, 0);
        if ((a == GobelinChefDeGuerreAnims.FRACAS && ms < 850) || (a == GobelinChefDeGuerreAnims.EVEIL && ms > 500 && ms < 1600)
                || (a == GobelinChefDeGuerreAnims.BOMBARDEMENT && ms < 950)) {          // hache levee : flammes au-dessus de la tete
            Vec3 top = e.position().add(0, 3.0, 0);
            for (int i = 0; i < 2; i++)
                level.addParticle(ParticleTypes.FLAME, top.x + (r.nextDouble() - 0.5) * 0.8, top.y + r.nextDouble() * 0.6,
                        top.z + (r.nextDouble() - 0.5) * 0.8, 0, 0.02, 0);
        } else if (a == GobelinChefDeGuerreAnims.HACHE && ms > 450 && ms < 800) {   // arc de braises du balayage
            double ang = e.yBodyRot * Mth.DEG_TO_RAD + Math.PI / 2 + (ms - 450) / 350.0 * 2.4 - 1.2;
            for (int i = 0; i < 4; i++) {
                double k = ang - i * 0.12;
                level.addParticle(GoblinRegistry.EMBER.get(), e.getX() + Math.cos(k) * 2.4, e.getY() + 1.1, e.getZ() + Math.sin(k) * 2.4, 0, 0.01, 0);
            }
        } else if (a == GobelinChefDeGuerreAnims.COR && ms > 900 && ms < 1650) {   // souffle du cor : anneaux de fumee devant lui
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            double d = 0.9 + r.nextDouble() * 1.2;
            level.addParticle(ParticleTypes.POOF, e.getX() - Mth.sin(yaw) * d, e.getY() + 2.1, e.getZ() + Mth.cos(yaw) * d,
                    -Mth.sin(yaw) * 0.15, 0.02, Mth.cos(yaw) * 0.15);
        } else if (a == GobelinChefDeGuerreAnims.BOND && ms > 400 && ms < 950) {    // traine de feu pendant le saut
            level.addParticle(ParticleTypes.FLAME, e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 1.0 + r.nextDouble(), e.getZ() + (r.nextDouble() - 0.5) * 0.8,
                    0, -0.03, 0);
        }
        if (e.isAlive() && r.nextInt(6) == 0)                                  // souffle chaud : braises au ras des pieds
            level.addParticle(GoblinRegistry.EMBER.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 0.1, e.getZ() + (r.nextDouble() - 0.5) * 1.2,
                    0, 0.02, 0);
    }

    static void chefDeath(GobelinChefDeGuerreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int n = e.deathTime > 30 ? 3 : 1;
        for (int i = 0; i < n; i++)
            level.addParticle(e.deathTime > 30 ? ParticleTypes.LARGE_SMOKE : GoblinRegistry.EMBER.get(), e.getX() + (r.nextDouble() - 0.5) * 2.0,
                    e.getY() + 0.2 + r.nextDouble() * 1.0, e.getZ() + (r.nextDouble() - 0.5) * 2.0, 0, 0.04, 0);
    }
}
