package com.mmorpg.entity.pallastre;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules du Pallastre calcules chez le client (aucun trafic reseau) : lueurs qui convergent vers la gueule
 * pendant la charge, bave d'acide, trainee des projectiles, bulles et remous des flaques, dissolution a la mort.
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class PallastreFx {
    private PallastreFx() {
    }

    static void clientTick(PallastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        Vec3 mouth = e.mouth(1.0F);
        if (e.anims[PallastreAnims.CRACHAT_CHARGE].isStarted()) {
            float ms = e.anims[PallastreAnims.CRACHAT_CHARGE].getTimeInMillis(e.tickCount);
            if (ms < 1050) {
                // lueurs aspirees des cristaux vers la gueule (de plus en plus nombreuses)
                int n = 1 + (int) (ms / 300);
                for (int i = 0; i < n; i++) {
                    double a = r.nextDouble() * Math.PI * 2, rad = 0.7 + r.nextDouble() * 0.7;
                    Vec3 from = e.position().add(Math.cos(a) * rad, 0.9 + r.nextDouble() * 0.9, Math.sin(a) * rad);
                    Vec3 v = mouth.subtract(from).scale(0.16);
                    level.addParticle(PallastreRegistry.ACID_GLOW.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
                if (r.nextInt(3) == 0) drip(level, r, mouth);
            } else if (ms > 1500) {
                e.anims[PallastreAnims.CRACHAT_CHARGE].stop();
            }
        } else if (e.anims[PallastreAnims.CRACHAT].isStarted()) {
            float ms = e.anims[PallastreAnims.CRACHAT].getTimeInMillis(e.tickCount);
            if (ms < 380 && r.nextInt(2) == 0) drip(level, r, mouth);
            if (ms > 1100) e.anims[PallastreAnims.CRACHAT].stop();
        } else if (e.isAlive() && r.nextInt(50) == 0) {
            drip(level, r, mouth);                               // bave au repos
        }
        if (e.isAlive() && r.nextInt(12) == 0) {                 // etincelles au sommet des cristaux
            level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 1.3 + r.nextDouble() * 0.3,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.6, 0, 0.02, 0);
        }
    }

    private static void drip(Level level, RandomSource r, Vec3 mouth) {
        level.addParticle(PallastreRegistry.ACID_DROP.get(), mouth.x + (r.nextDouble() - 0.5) * 0.15, mouth.y - 0.08, mouth.z + (r.nextDouble() - 0.5) * 0.15,
                0, -0.02, 0);
    }

    static void deathTick(PallastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int n = e.deathTime > 16 ? 3 : 1;
        for (int i = 0; i < n; i++) {
            level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 0.3 + r.nextDouble() * 0.8,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.2, 0, 0.03 + r.nextDouble() * 0.03, 0);
        }
        if (e.deathTime > 18 && r.nextInt(2) == 0) {
            level.addParticle(PallastreRegistry.ACID_BUBBLE.get(), e.getX() + (r.nextDouble() - 0.5) * 1.4, e.getY() + 0.05, e.getZ() + (r.nextDouble() - 0.5) * 1.4, 0, 0, 0);
        }
    }

    static void ballTick(AcidBallEntity b) {
        Level level = b.level();
        RandomSource r = b.getRandom();
        boolean big = b.big();
        double s = big ? 0.22 : 0.1;
        for (int i = 0; i < (big ? 3 : 1); i++) {
            level.addParticle(PallastreRegistry.ACID_GLOW.get(), b.getX() + (r.nextDouble() - 0.5) * s, b.getY() + (r.nextDouble() - 0.5) * s,
                    b.getZ() + (r.nextDouble() - 0.5) * s, 0, 0, 0);
        }
        if (r.nextInt(big ? 2 : 4) == 0) {
            Vec3 v = b.getDeltaMovement().scale(0.2);
            level.addParticle(PallastreRegistry.ACID_DROP.get(), b.getX(), b.getY(), b.getZ(), v.x, v.y, v.z);
        }
    }

    static void poolTick(AcidPoolEntity p) {
        Level level = p.level();
        RandomSource r = p.getRandom();
        float rad = p.radius(0);
        if (rad < 0.3F) return;
        float area = Mth.PI * rad * rad;
        int n = (int) (area * 0.22F) + (r.nextFloat() < area * 0.22F % 1 ? 1 : 0);
        for (int i = 0; i < n; i++) {
            double a = r.nextDouble() * Math.PI * 2, d = Math.sqrt(r.nextDouble()) * rad * 0.85;
            level.addParticle(PallastreRegistry.ACID_BUBBLE.get(), p.getX() + Math.cos(a) * d, p.getY() + 0.04, p.getZ() + Math.sin(a) * d, 0, 0, 0);
        }
        if (r.nextInt(6) == 0) {                                 // petite projection
            double a = r.nextDouble() * Math.PI * 2, d = Math.sqrt(r.nextDouble()) * rad * 0.7;
            level.addParticle(PallastreRegistry.ACID_DROP.get(), p.getX() + Math.cos(a) * d, p.getY() + 0.05, p.getZ() + Math.sin(a) * d,
                    (r.nextDouble() - 0.5) * 0.05, 0.12 + r.nextDouble() * 0.1, (r.nextDouble() - 0.5) * 0.05);
        }
        if (p.tickCount < 3) {                                   // eclaboussures a l'etalement
            for (int i = 0; i < 10; i++) {
                double a = r.nextDouble() * Math.PI * 2;
                level.addParticle(PallastreRegistry.ACID_DROP.get(), p.getX() + Math.cos(a) * rad * 0.8, p.getY() + 0.05, p.getZ() + Math.sin(a) * rad * 0.8,
                        Math.cos(a) * 0.12, 0.2 + r.nextDouble() * 0.15, Math.sin(a) * 0.12);
            }
        }
    }
}
