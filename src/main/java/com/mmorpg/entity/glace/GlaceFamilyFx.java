package com.mmorpg.entity.glace;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules de la famille des glaces calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class GlaceFamilyFx {
    private GlaceFamilyFx() {
    }

    /** Souffle froid par les naseaux (volute qui part vers l'avant et monte). */
    static void breath(FrostCreature e, Vec3 m, double strength) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        level.addParticle(GlaceFamilyRegistry.FROST_BREATH.get(), m.x + (r.nextDouble() - 0.5) * 0.08, m.y, m.z + (r.nextDouble() - 0.5) * 0.08,
                fx * 0.05 * strength, 0.01, fz * 0.05 * strength);
    }

    /** Mort : le givre gagne le corps (paillettes qui montent), puis il eclate (gere par le serveur). */
    static void deathFrost(net.minecraft.world.entity.LivingEntity e, double height) {
        RandomSource r = e.getRandom();
        if (r.nextInt(2) == 0) {
            double w = e.getBbWidth() * 0.6;
            e.level().addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), e.getX() + (r.nextDouble() - 0.5) * w * 2, e.getY() + 0.2 + r.nextDouble() * height,
                    e.getZ() + (r.nextDouble() - 0.5) * w * 2, 0, 0.02, 0);
        }
        if (e.deathTime > 10 && r.nextInt(3) == 0)
            e.level().addParticle(GlaceFamilyRegistry.FLAKE.get(), e.getX() + (r.nextDouble() - 0.5), e.getY() + height + 0.4, e.getZ() + (r.nextDouble() - 0.5),
                    0, -0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Cervigel

    static void cervigelTick(CervigelEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == CervigelAnims.CHARGE) {
            float ms = e.animMillis(a);
            if (ms < 720) {                                   // tete baissee, il souffle fort
                if (r.nextInt(2) == 0) breath(e, e.muzzle(1.0F).add(0, -0.35, 0), 1.5);
            } else if (e.running()) {                         // galop : la neige gicle, trainee de givre sur la ramure
                for (int i = 0; i < 2; i++)
                    level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.9, e.getY() + 0.05,
                            e.getZ() + (r.nextDouble() - 0.5) * 0.9, Mth.sin(yaw) * 0.12, 0.05 + r.nextDouble() * 0.05, -Mth.cos(yaw) * 0.12);
                Vec3 an = e.antlers(1.0F).add(-Mth.sin(yaw) * 0.4, -0.7, Mth.cos(yaw) * 0.4);
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), an.x + (r.nextDouble() - 0.5) * 0.6, an.y + (r.nextDouble() - 0.5) * 0.4,
                        an.z + (r.nextDouble() - 0.5) * 0.6, 0, 0, 0);
            }
        } else if (a == CervigelAnims.RUADE) {
            float ms = e.animMillis(a);
            Vec3 c = e.crystals(1.0F).add(0, 0.6, 0);
            if (ms < 930) {                                   // le givre afflue vers les cristaux du dos
                for (int i = 0; i < 2; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.0 + r.nextDouble() * 0.7;
                    Vec3 from = c.add(Math.cos(ang) * k, (r.nextDouble() - 0.3) * 0.9, Math.sin(ang) * k);
                    Vec3 v = c.subtract(from).scale(0.13);
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
                if (ms > 450 && r.nextInt(2) == 0) breath(e, e.muzzle(1.0F).add(-Mth.sin(yaw) * -0.4, 0.8, Mth.cos(yaw) * -0.4), 0.6);
            }
        } else if (a == CervigelAnims.COUP_BOIS) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 600) {                       // la ramure trace un arc de givre
                Vec3 an = e.antlers(1.0F);
                for (int i = 0; i < 3; i++)
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), an.x + (r.nextDouble() - 0.5) * 1.2, an.y - 0.5 + (r.nextDouble() - 0.5) * 0.5,
                            an.z + (r.nextDouble() - 0.5) * 1.2, 0, 0, 0);
            }
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.004 && e.onGround() && r.nextInt(3) == 0 && !e.running())
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.7, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.7, 0, 0.02, 0);
        if (a < 0 && e.tickCount % 50 < 6 && e.tickCount % 2 == 0) breath(e, e.muzzle(1.0F), 1.0);      // respiration visible
        if (r.nextInt(e.alert() ? 4 : 9) == 0) {                                                       // la ramure scintille
            Vec3 an = e.antlers(1.0F);
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), an.x + (r.nextDouble() - 0.5) * 1.0, an.y + (r.nextDouble() - 0.3) * 0.6,
                    an.z + (r.nextDouble() - 0.5) * 1.0, 0, 0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Yetigel

    static void yetigelTick(YetigelEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == YetigelAnims.LANCER) {
            float ms = e.animMillis(a);
            if (ms > 450 && ms < 1050) {                      // le bloc tenu perd de la neige et scintille
                Vec3 b = e.heldBlock(1.0F);
                level.addParticle(GlaceFamilyRegistry.FLAKE.get(), b.x + (r.nextDouble() - 0.5) * 0.8, b.y - 0.3, b.z + (r.nextDouble() - 0.5) * 0.8, 0, -0.03, 0);
                if (r.nextInt(2) == 0)
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), b.x + (r.nextDouble() - 0.5) * 0.9, b.y + (r.nextDouble() - 0.5) * 0.7,
                            b.z + (r.nextDouble() - 0.5) * 0.9, 0, 0.01, 0);
            }
            if (ms > 700 && ms < 1100 && r.nextInt(2) == 0) breath(e, e.mouth(1.0F).add(0, 0.3, 0), 1.6);
        } else if (a == YetigelAnims.BOND) {
            float ms = e.animMillis(a);
            if (ms < 700) {                                   // accroupi : le givre afflue vers les cristaux, souffle rageur
                Vec3 c = e.crystals(1.0F);
                double ang = r.nextDouble() * Math.PI * 2, k = 1.2 + r.nextDouble() * 0.6;
                Vec3 from = c.add(Math.cos(ang) * k, (r.nextDouble() - 0.5) * 1.0, Math.sin(ang) * k);
                Vec3 v = c.subtract(from).scale(0.12);
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                if (r.nextInt(2) == 0) breath(e, e.mouth(1.0F).add(0, -0.4, 0), 1.3);
            } else if (e.leaping()) {                         // en vol : trainee de neige et de givre
                for (int i = 0; i < 2; i++)
                    level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 1.0, e.getY() + 0.3 + r.nextDouble() * 1.6,
                            e.getZ() + (r.nextDouble() - 0.5) * 1.0, 0, -0.02, 0);
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 1.0 + r.nextDouble() * 1.5,
                        e.getZ() + (r.nextDouble() - 0.5) * 1.2, 0, 0, 0);
            }
        } else if (a == YetigelAnims.MARTELEMENT) {
            float ms = e.animMillis(a);
            if (ms > 250 && ms < 500) {                       // les poings joints se chargent de givre
                Vec3 f = e.ahead(1.0F, 0.3, 3.6 - (ms - 250) / 250.0 * 2.4);
                for (int i = 0; i < 2; i++)
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), f.x + (r.nextDouble() - 0.5) * 0.6, f.y + (r.nextDouble() - 0.5) * 0.4,
                            f.z + (r.nextDouble() - 0.5) * 0.6, 0, 0, 0);
            }
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.003 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 1.0, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.0, 0, 0.02, 0);
        if (a < 0 && e.tickCount % 60 < 8 && e.tickCount % 2 == 0) breath(e, e.mouth(1.0F), 1.0);       // respiration visible
        if (r.nextInt(e.alert() ? 4 : 10) == 0) {                                                       // les cristaux scintillent
            Vec3 c = e.crystals(1.0F);
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 1.2, c.y + r.nextDouble() * 0.5,
                    c.z + (r.nextDouble() - 0.5) * 1.2, 0, 0.01, 0);
        }
        if (r.nextInt(14) == 0)                                                                         // la fourrure perd de la neige
            level.addParticle(GlaceFamilyRegistry.FLAKE.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 1.5 + r.nextDouble(),
                    e.getZ() + (r.nextDouble() - 0.5) * 1.2, 0, -0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Oursigel

    static void oursigelTick(OursigelEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        if (a == OursigelAnims.SOUFFLE) {
            float ms = e.animMillis(a);
            Vec3 m = e.breathMouth(1.0F);
            if (ms > 200 && ms < 720) {                       // il inspire : l'air froid converge vers sa gueule
                for (int i = 0; i < 3; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.4 + r.nextDouble() * 1.0;
                    Vec3 from = m.add(fx * 1.6 + Math.cos(ang) * k, (r.nextDouble() - 0.4) * 1.2, fz * 1.6 + Math.sin(ang) * k);
                    Vec3 v = m.subtract(from).scale(0.12);
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
            } else if (e.breathing()) {                       // cone de blizzard
                for (int i = 0; i < 7; i++) {
                    double sp = (r.nextDouble() - 0.5) * 0.9, up = (r.nextDouble() - 0.6) * 0.35, v = 0.45 + r.nextDouble() * 0.35;
                    double dx = fx * Math.cos(sp) - fz * Math.sin(sp), dz = fz * Math.cos(sp) + fx * Math.sin(sp);
                    level.addParticle(i % 3 == 0 ? GlaceFamilyRegistry.SNOW_PUFF.get() : GlaceFamilyRegistry.FROST_BREATH.get(),
                            m.x + dx * 0.3, m.y - 0.1, m.z + dz * 0.3, dx * v, up * v - 0.02, dz * v);
                }
                for (int i = 0; i < 3; i++) {
                    double sp = (r.nextDouble() - 0.5) * 0.8, v = 0.5 + r.nextDouble() * 0.4;
                    double dx = fx * Math.cos(sp) - fz * Math.sin(sp), dz = fz * Math.cos(sp) + fx * Math.sin(sp);
                    level.addParticle(r.nextBoolean() ? GlaceFamilyRegistry.FLAKE.get() : GlaceFamilyRegistry.FROST_SPARK.get(),
                            m.x, m.y - 0.1, m.z, dx * v, (r.nextDouble() - 0.6) * 0.15, dz * v);
                }
            }
        } else if (a == OursigelAnims.GRIFFES) {
            float ms = e.animMillis(a);
            if (ms > 280 && ms < 420 || ms > 560 && ms < 720) {       // les griffes de givre tracent un arc
                boolean right = ms < 500;
                double t = right ? (ms - 280) / 140.0 : (ms - 560) / 160.0;
                double sx = (right ? 1 : -1) * (0.9 - 1.8 * t);
                Vec3 c = e.ahead(1.0F, 1.5, 1.0 - t * 0.4);
                for (int i = 0; i < 3; i++)
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + fz * sx + (r.nextDouble() - 0.5) * 0.15, c.y + (r.nextDouble() - 0.5) * 0.2,
                            c.z - fx * sx + (r.nextDouble() - 0.5) * 0.15, 0, 0, 0);
            }
        } else if (a == OursigelAnims.RAFALE) {
            float ms = e.animMillis(a);
            if (ms > 100 && ms < 450 && r.nextInt(2) == 0) {          // les griffes raclent la glace
                Vec3 f = e.ahead(1.0F, 1.3, 0.05);
                level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), f.x + (r.nextDouble() - 0.5) * 0.6, f.y + 0.1, f.z + (r.nextDouble() - 0.5) * 0.6,
                        (r.nextDouble() - 0.5) * 0.1, 0.12, (r.nextDouble() - 0.5) * 0.1);
            }
            if (ms > 450 && ms < 800) {                                // le givre afflue dans les pattes avant
                Vec3 c = e.ahead(1.0F, 1.4, 0.9);
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 1.2, c.y + (r.nextDouble() - 0.5) * 0.8,
                        c.z + (r.nextDouble() - 0.5) * 1.2, 0, 0, 0);
            }
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.003 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 1.0, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.0, 0, 0.02, 0);
        if (a < 0 && e.tickCount % 55 < 8 && e.tickCount % 2 == 0) breath(e, e.mouth(1.0F), 1.0);       // respiration visible
        if (r.nextInt(e.alert() ? 4 : 9) == 0) {                                                       // la carapace scintille
            Vec3 c = e.crystals(1.0F);
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 1.0, c.y + r.nextDouble() * 0.4,
                    c.z + (r.nextDouble() - 0.5) * 1.0, 0, 0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Hermigel

    static void hermigelTick(HermigelEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int at = e.ambushTick();
        if (e.hidden()) {
            if (at < HermigelEntity.LOCK) {                   // sillon de neige qui file sous la surface
                for (int i = 0; i < 2; i++)
                    level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.05,
                            e.getZ() + (r.nextDouble() - 0.5) * 0.5, (r.nextDouble() - 0.5) * 0.04, 0.06 + r.nextDouble() * 0.04, (r.nextDouble() - 0.5) * 0.04);
                if (r.nextInt(2) == 0)
                    level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX(), e.getY() + 0.1, e.getZ(), (r.nextDouble() - 0.5) * 0.1, 0.12, (r.nextDouble() - 0.5) * 0.1);
            } else {                                          // la neige frissonne en cercle : elle va surgir
                for (int i = 0; i < 4; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, d = 0.3 + r.nextDouble() * 1.2;
                    level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + Math.cos(ang) * d, e.getY() + 0.05, e.getZ() + Math.sin(ang) * d,
                            0, 0.05 + r.nextDouble() * 0.05, 0);
                }
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), e.getX() + Math.cos(ang) * 1.3, e.getY() + 0.1, e.getZ() + Math.sin(ang) * 1.3, 0, 0.03, 0);
            }
            return;
        }
        if (e.spinning()) {                                   // vrille : helice de givre autour du corps
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            double fx = -Mth.sin(yaw), fz = Mth.cos(yaw), t = e.tickCount * 1.6;
            for (int k = 0; k < 2; k++) {
                double a = t + k * Math.PI;
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), e.getX() + fz * Math.cos(a) * 0.45, e.getY() + 0.4 + Math.sin(a) * 0.45,
                        e.getZ() - fx * Math.cos(a) * 0.45, 0, 0, 0);
            }
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX(), e.getY() + 0.4, e.getZ(), 0, 0, 0);
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.004 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0.02, 0);
        if (r.nextInt(e.alert() ? 3 : 7) == 0) {                                                       // la queue de cristal scintille
            Vec3 c = e.tailTip(1.0F);
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 0.3, c.y + (r.nextDouble() - 0.5) * 0.3,
                    c.z + (r.nextDouble() - 0.5) * 0.3, 0, 0.01, 0);
        }
        if (e.clientAttack() < 0 && e.tickCount % 45 < 6 && e.tickCount % 2 == 0) breath(e, e.mouth(1.0F), 0.6);
    }

    // ---------------------------------------------------------------------------------------------- Harfangel

    static void harfangelTick(HarfangelEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        if (!e.isAlive()) return;
        int dive = e.attackTicks(HarfangelAnims.PLONGEON);
        if (dive >= HarfangelEntity.DIVE_TICK && dive <= e.strikeTick(HarfangelAnims.PLONGEON)) {      // trainee de givre du pique
            for (int i = 0; i < 3; i++)
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.5 + (r.nextDouble() - 0.5) * 0.6,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.8, 0, 0, 0);
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX(), e.getY() + 0.5, e.getZ(), 0, 0, 0);
            for (boolean right : new boolean[]{true, false}) {
                Vec3 w = e.wingTip(1.0F, right);
                level.addParticle(GlaceFamilyRegistry.FROST_BREATH.get(), w.x, w.y - 0.3, w.z, 0, 0, 0);
            }
        }
        int gust = e.attackTicks(HarfangelAnims.BOURRASQUE), gs = e.strikeTick(HarfangelAnims.BOURRASQUE);
        if (gust >= gs && gust < gs + 7) {                                                              // la rafale emporte la neige
            Vec3 f = e.forward(1.0F);
            for (int i = 0; i < 6; i++) {
                double sp = 0.5 + r.nextDouble() * 0.6, side = (r.nextDouble() - 0.5) * 2.0;
                level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + f.z * side, e.getY() + 0.6 + (r.nextDouble() - 0.5) * 0.8,
                        e.getZ() - f.x * side, f.x * sp + f.z * side * 0.1, -0.1 * sp, f.z * sp - f.x * side * 0.1);
                if (i % 2 == 0)
                    level.addParticle(GlaceFamilyRegistry.FLAKE.get(), e.getX() + f.z * side, e.getY() + 0.7, e.getZ() - f.x * side, f.x * sp, -0.05, f.z * sp);
            }
        }
        int gaze = e.attackTicks(HarfangelAnims.REGARD);
        if (gaze >= HarfangelEntity.GAZE_CHARGE - 6 && gaze < e.strikeTick(HarfangelAnims.REGARD) && r.nextInt(2) == 0) { // le givre converge vers les yeux
            Vec3 c = e.eyes(1.0F);
            double ang = r.nextDouble() * Math.PI * 2, d = 1.2 + r.nextDouble();
            double px = c.x + Math.cos(ang) * d, py = c.y + (r.nextDouble() - 0.3) * 1.2, pz = c.z + Math.sin(ang) * d;
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), px, py, pz, (c.x - px) * 0.12, (c.y - py) * 0.12, (c.z - pz) * 0.12);
        }
        if (r.nextInt(e.alert() ? 4 : 9) == 0) {                                                        // remiges de givre qui scintillent
            Vec3 w = e.wingTip(1.0F, r.nextBoolean());
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), w.x + (r.nextDouble() - 0.5) * 0.4, w.y + (r.nextDouble() - 0.5) * 0.4,
                    w.z + (r.nextDouble() - 0.5) * 0.4, 0, -0.01, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Borealis (boss)

    public static void borealisTick(BorealisEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        Vec3 c = e.crystals(1.0F);
        if (r.nextInt(a >= 0 ? 1 : 4) == 0)                                                            // les cristaux du dos scintillent
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 1.6, c.y + r.nextDouble() * 1.2,
                    c.z + (r.nextDouble() - 0.5) * 1.6, 0, 0.02, 0);
        if (r.nextInt(6) == 0) level.addParticle(GlaceFamilyRegistry.FLAKE.get(), c.x + (r.nextDouble() - 0.5) * 3, c.y + 1.5, c.z + (r.nextDouble() - 0.5) * 3, 0, -0.02, 0);
        if (a < 0 && e.tickCount % 60 < 10 && e.tickCount % 2 == 0) {                                   // souffle froid par la trompe
            Vec3 t = e.trunk(1.0F).add(0, -0.9, 0);
            level.addParticle(GlaceFamilyRegistry.FROST_BREATH.get(), t.x, t.y, t.z, (r.nextDouble() - 0.5) * 0.04, -0.02, (r.nextDouble() - 0.5) * 0.04);
        }
        if (a == BorealisAnims.HIVER || a == BorealisAnims.GRELE || a == BorealisAnims.EVEIL) {         // le givre converge vers les cristaux
            double ang = r.nextDouble() * Math.PI * 2, d = 2.0 + r.nextDouble() * 1.5;
            double px = c.x + Math.cos(ang) * d, py = c.y + (r.nextDouble() - 0.5) * 2.0, pz = c.z + Math.sin(ang) * d;
            level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), px, py, pz, (c.x - px) * 0.1, (c.y - py) * 0.1, (c.z - pz) * 0.1);
        }
        if (e.charging()) {                                                                             // la neige gicle sous les pattes
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            for (int i = 0; i < 4; i++)
                level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 2.4, e.getY() + 0.1, e.getZ() + (r.nextDouble() - 0.5) * 2.4,
                        Mth.sin(yaw) * 0.15, 0.08 + r.nextDouble() * 0.06, -Mth.cos(yaw) * 0.15);
            for (int side = -1; side <= 1; side += 2) {
                Vec3 t = e.tusk(1.0F, side);
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), t.x, t.y, t.z, 0, 0, 0);
            }
        }
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.002 && e.onGround() && r.nextInt(2) == 0)
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 2.2, e.getY() + 0.05, e.getZ() + (r.nextDouble() - 0.5) * 2.2, 0, 0.03, 0);
    }

    public static void borealisDeath(BorealisEntity e) {
        RandomSource r = e.getRandom();
        deathFrost(e, 3.0);
        if (e.deathTime > 40 && r.nextInt(2) == 0) {                                                    // le colosse se change en glace et s'effrite
            e.level().addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), e.getX() + (r.nextDouble() - 0.5) * 3, e.getY() + 0.5 + r.nextDouble() * 1.5,
                    e.getZ() + (r.nextDouble() - 0.5) * 3, (r.nextDouble() - 0.5) * 0.1, 0.08, (r.nextDouble() - 0.5) * 0.1);
        }
    }

    // ---------------------------------------------------------------------------------------------- projectiles

    static void shotTick(FrostShotEntity s) {
        Level level = s.level();
        RandomSource r = s.getRandom();
        if (s.kind() == FrostShotEntity.SHARD) {
            if (r.nextInt(2) == 0)
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
            return;
        }
        if (s.kind() == FrostShotEntity.BOULDER) {
            level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), s.getX() + (r.nextDouble() - 0.5) * 0.4, s.getY() + 0.3, s.getZ() + (r.nextDouble() - 0.5) * 0.4,
                    0, 0.0, 0);
            if (r.nextInt(2) == 0)
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), s.getX() + (r.nextDouble() - 0.5) * 0.6, s.getY() + 0.3 + (r.nextDouble() - 0.5) * 0.6,
                        s.getZ() + (r.nextDouble() - 0.5) * 0.6, 0, 0, 0);
            if (r.nextInt(4) == 0)
                level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), s.getX(), s.getY() + 0.3, s.getZ(), (r.nextDouble() - 0.5) * 0.1, -0.05, (r.nextDouble() - 0.5) * 0.1);
        }
    }

    // ---------------------------------------------------------------------------------------------- zones

    static void hazardTick(FrostHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        if (h.kind() == FrostHazardEntity.ICE_PRISON) {
            if (h.tickCount == h.life() - 3) {                                                   // la prison vole en eclats
                for (int k = 0; k < 18; k++)
                    level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), h.getX() + (r.nextDouble() - 0.5) * h.radius() * 2, h.getY() + 0.2 + r.nextDouble() * 1.8,
                            h.getZ() + (r.nextDouble() - 0.5) * h.radius() * 2, (r.nextDouble() - 0.5) * 0.3, 0.1 + r.nextDouble() * 0.15, (r.nextDouble() - 0.5) * 0.3);
            } else if (r.nextInt(3) == 0) {
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), h.getX() + (r.nextDouble() - 0.5) * h.radius() * 2, h.getY() + r.nextDouble() * 2.0,
                        h.getZ() + (r.nextDouble() - 0.5) * h.radius() * 2, 0, 0.01, 0);
            }
            return;
        }
        if (h.kind() == FrostHazardEntity.ICE_PATCH) {
            if (r.nextInt(3) == 0) {                                                             // le verglas scintille
                double ang = r.nextDouble() * Math.PI * 2, d = Math.sqrt(r.nextDouble()) * h.radius() * 0.9;
                level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), h.getX() + Math.cos(ang) * d, h.getY() + 0.08, h.getZ() + Math.sin(ang) * d, 0, 0.01, 0);
            }
            return;
        }
        if (h.kind() == FrostHazardEntity.FROST_RING) {
            if (h.tickCount > FrostHazardEntity.RING_TICKS) return;
            float rad = FrostHazardEntity.ringRadius(h.radius(), h.tickCount);
            int n = 6 + (int) (rad * 3);
            for (int i = 0; i < n; i++) {                                                        // le front de l'onde souleve la neige
                double ang = r.nextDouble() * Math.PI * 2, cx = Math.cos(ang), cz = Math.sin(ang);
                level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), h.getX() + cx * rad, h.getY() + 0.1, h.getZ() + cz * rad,
                        cx * 0.08, 0.05 + r.nextDouble() * 0.06, cz * 0.08);
                if (i % 3 == 0)
                    level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), h.getX() + cx * rad, h.getY() + 0.2, h.getZ() + cz * rad,
                            cx * 0.05, 0.12 + r.nextDouble() * 0.1, cz * 0.05);
            }
            return;
        }
        if (h.kind() == FrostHazardEntity.SPIKE_LINE) {
            int n = FrostHazardEntity.spikeCount(h.radius());
            for (int i = 0; i < n; i++) {
                int t0 = FrostHazardEntity.spikeTick(i), t = h.tickCount;
                Vec3 c = h.spikePos(i);
                if (t >= t0 - FrostHazardEntity.SPIKE_DELAY && t < t0 && r.nextInt(3) == 0)      // la fissure crache du givre
                    level.addParticle(GlaceFamilyRegistry.FROST_SPARK.get(), c.x + (r.nextDouble() - 0.5) * 0.4, c.y + 0.05, c.z + (r.nextDouble() - 0.5) * 0.4,
                            0, 0.03, 0);
                if (t == t0) {                                                                   // jaillissement
                    for (int k = 0; k < 6; k++)
                        level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), c.x, c.y + 0.3, c.z, (r.nextDouble() - 0.5) * 0.3, 0.1, (r.nextDouble() - 0.5) * 0.3);
                    for (int k = 0; k < 5; k++)
                        level.addParticle(GlaceFamilyRegistry.SNOW_PUFF.get(), c.x + (r.nextDouble() - 0.5) * 0.6, c.y + 0.1, c.z + (r.nextDouble() - 0.5) * 0.6,
                                (r.nextDouble() - 0.5) * 0.1, 0.06, (r.nextDouble() - 0.5) * 0.1);
                }
                if (t == t0 + FrostHazardEntity.SPIKE_STAND) {                                   // les pics se brisent
                    for (int k = 0; k < 5; k++)
                        level.addParticle(GlaceFamilyRegistry.ICE_SHARD.get(), c.x + (r.nextDouble() - 0.5) * 0.5, c.y + 0.5 + r.nextDouble() * 0.8,
                                c.z + (r.nextDouble() - 0.5) * 0.5, 0, 0.02, 0);
                }
            }
        }
    }
}
