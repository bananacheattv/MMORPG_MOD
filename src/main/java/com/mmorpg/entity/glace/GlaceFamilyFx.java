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
    static void deathFrost(FrostCreature e, double height) {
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

    // ---------------------------------------------------------------------------------------------- zones

    static void hazardTick(FrostHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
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
