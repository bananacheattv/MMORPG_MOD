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
}
