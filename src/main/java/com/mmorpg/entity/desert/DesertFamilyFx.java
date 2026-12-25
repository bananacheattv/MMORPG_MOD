package com.mmorpg.entity.desert;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules de la famille des squelettes du desert calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class DesertFamilyFx {
    private DesertFamilyFx() {
    }

    // ---------------------------------------------------------------------------------------------- Chacalos

    static void chacalosTick(ChacalosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == ChacalosAnims.HURLEMENT) {
            float ms = e.animMillis(a);
            Vec3 c = e.soulCore(1.0F);
            if (ms < 950) {                       // l'ame se rassemble : flammeches aspirees vers la cage thoracique
                for (int i = 0; i < 2; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.2 + r.nextDouble() * 0.6;
                    Vec3 from = c.add(Math.cos(ang) * k, (r.nextDouble() - 0.3) * 0.9, Math.sin(ang) * k);
                    Vec3 v = c.subtract(from).scale(0.12);
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
            } else if (ms < 1600) {               // le hurlement : souffle d'ame qui monte de la gueule levee
                double hx = e.getX() - Mth.sin(yaw) * 0.55, hz = e.getZ() + Mth.cos(yaw) * 0.55;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), hx + (r.nextDouble() - 0.5) * 0.2, e.getY() + 1.25, hz + (r.nextDouble() - 0.5) * 0.2,
                        (r.nextDouble() - 0.5) * 0.04, 0.12 + r.nextDouble() * 0.05, (r.nextDouble() - 0.5) * 0.04);
            }
        } else if (a == ChacalosAnims.BOND) {
            float ms = e.animMillis(a);
            if (ms < 560 && r.nextInt(2) == 0)    // aplati, il gratte le sable
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.05,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.8, 0, 0.02, 0);
            else if (ms > 600 && ms < 1000)       // trainee d'ame pendant le saut
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() + (r.nextDouble() - 0.5) * 0.3, e.getY() + 0.6,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.3, 0, 0.01, 0);
        } else if (a == ChacalosAnims.MORSURE && e.animMillis(a) < 330 && r.nextInt(2) == 0) {
            Vec3 m = e.muzzle(1.0F);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), m.x, m.y + 0.1, m.z, 0, 0.02, 0);
        }
        if (!e.isAlive()) return;
        double speed = e.getDeltaMovement().horizontalDistanceSqr();
        if (speed > 0.01 && e.onGround() && r.nextInt(2) == 0)           // il court : le sable gicle sous les pattes
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.6, -e.getDeltaMovement().x * 0.3, 0.03, -e.getDeltaMovement().z * 0.3);
        if (r.nextInt(e.alert() ? 4 : 10) == 0) {                       // les orbites fument une flamme d'ame
            Vec3 m = e.muzzle(1.0F);
            double ex = (m.x - e.getX()) * 0.78 + e.getX(), ez = (m.z - e.getZ()) * 0.78 + e.getZ();
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), ex + Mth.cos(yaw) * (r.nextBoolean() ? 0.1 : -0.1), e.getY() + 0.86, ez + Mth.sin(yaw) * 0.1,
                    0, 0.03, 0);
        }
    }

    static void chacalosDeath(ChacalosEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {                     // l'ame s'echappe de la cage thoracique
            Vec3 c = e.soulCore(1.0F);
            e.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x + (r.nextDouble() - 0.5) * 0.4, c.y - 0.2, c.z + (r.nextDouble() - 0.5) * 0.4,
                    0, 0.06, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- zones

    static void hazardTick(BoneHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        if (h.kind() == BoneHazardEntity.HOWL && h.tickCount <= BoneHazardEntity.HOWL_TICKS) {
            float front = BoneHazardEntity.howlFront(h.tickCount, h.radius());
            for (int i = 0; i < 5; i++) {                                   // le front souleve le sable
                double a = r.nextDouble() * Math.PI * 2;
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), h.getX() + Math.cos(a) * front, h.getY() + 0.1, h.getZ() + Math.sin(a) * front,
                        Math.cos(a) * 0.08, 0.05 + r.nextDouble() * 0.04, Math.sin(a) * 0.08);
            }
            if (r.nextInt(2) == 0) {
                double a = r.nextDouble() * Math.PI * 2;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(a) * front, h.getY() + 0.2, h.getZ() + Math.sin(a) * front, 0, 0.05, 0);
            }
        }
    }
}
