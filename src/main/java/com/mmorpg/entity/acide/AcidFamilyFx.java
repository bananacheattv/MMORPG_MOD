package com.mmorpg.entity.acide;

import com.mmorpg.entity.pallastre.PallastreRegistry;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules de la famille du Pallastre calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class AcidFamilyFx {
    private AcidFamilyFx() {
    }

    // ---------------------------------------------------------------------------------------------- Veneflore

    static void venefloreTick(VenefloreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        Vec3 m = e.mouth(1.0F);
        int a = e.clientAttack();
        if (a == VenefloreAnims.SPORES) {
            float ms = e.animMillis(a);
            if (ms < 1200) {               // le bouton fume : spores qui s'echappent, de plus en plus
                int n = 1 + (int) (ms / 400);
                for (int i = 0; i < n; i++)
                    level.addParticle(AcidFamilyRegistry.SPORE.get(), m.x + (r.nextDouble() - 0.5) * 0.4, m.y + (r.nextDouble() - 0.5) * 0.4,
                            m.z + (r.nextDouble() - 0.5) * 0.4, 0, 0.01, 0);
            }
        } else if (a == VenefloreAnims.GRAINES) {
            float ms = e.animMillis(a);
            if (ms < 480 && r.nextInt(2) == 0) {   // lueurs aspirees vers la gueule
                double ang = r.nextDouble() * Math.PI * 2;
                Vec3 from = m.add(Math.cos(ang) * 0.6, (r.nextDouble() - 0.5) * 0.6, Math.sin(ang) * 0.6);
                Vec3 v = m.subtract(from).scale(0.18);
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), from.x, from.y, from.z, v.x, v.y, v.z);
            }
        } else if (a == VenefloreAnims.RACINES) {
            float ms = e.animMillis(a);
            if (ms > 580 && ms < 700) {            // la frappe souleve de la poussiere d'acide autour du bulbe
                for (int i = 0; i < 4; i++) {
                    double ang = r.nextDouble() * Math.PI * 2;
                    level.addParticle(PallastreRegistry.ACID_DROP.get(), e.getX() + Math.cos(ang) * 0.7, e.getY() + 0.2, e.getZ() + Math.sin(ang) * 0.7,
                            Math.cos(ang) * 0.08, 0.15 + r.nextDouble() * 0.1, Math.sin(ang) * 0.08);
                }
            }
        }
        if (e.isAlive() && r.nextInt(10) == 0)     // pollen lumineux qui tombe de la corolle
            level.addParticle(AcidFamilyRegistry.SPORE.get(), m.x + (r.nextDouble() - 0.5) * 0.9, m.y + (r.nextDouble() - 0.3) * 0.6,
                    m.z + (r.nextDouble() - 0.5) * 0.9, 0, -0.01, 0);
    }

    static void venefloreDeath(VenefloreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        for (int i = 0; i < (e.deathTime > 20 ? 3 : 1); i++)
            level.addParticle(AcidFamilyRegistry.SPORE.get(), e.getX() + (r.nextDouble() - 0.5) * 1.4, e.getY() + 0.3 + r.nextDouble() * 1.2,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.4, 0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Ailestre

    static void ailestreTick(AilestreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == AilestreAnims.POUDRE && e.animMillis(a) < 620) {          // les ailes dressees se chargent d'ecailles lumineuses
            for (int i = 0; i < 2; i++) {
                double side = (r.nextBoolean() ? 1 : -1) * (0.3 + r.nextDouble() * 0.6);
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + Mth.cos(yaw) * side, e.getY() + 0.7 + r.nextDouble() * 0.6,
                        e.getZ() + Mth.sin(yaw) * side, 0, 0.01, 0);
            }
        } else if (a == AilestreAnims.PLONGEON) {
            float ms = e.animMillis(a);
            if (ms > 650 && ms < 1300)                                     // trainee du pique
                for (int i = 0; i < 2; i++)
                    level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.4,
                            e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0, 0);
        }
        if (e.isAlive() && r.nextInt(6) == 0) {                           // poussiere d'ailes qui tombe
            double side = (r.nextBoolean() ? 1 : -1) * (0.2 + r.nextDouble() * 0.7);
            level.addParticle(AcidFamilyRegistry.SCALE_DUST.get(), e.getX() + Mth.cos(yaw) * side, e.getY() + 0.45, e.getZ() + Mth.sin(yaw) * side,
                    0, -0.01, 0);
        }
    }

    static void ailestreDeath(AilestreEntity e) {
        RandomSource r = e.getRandom();
        if (r.nextInt(2) == 0)
            e.level().addParticle(AcidFamilyRegistry.SCALE_DUST.get(), e.getX() + (r.nextDouble() - 0.5), e.getY() + 0.3 + r.nextDouble() * 0.5,
                    e.getZ() + (r.nextDouble() - 0.5), 0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Bourdastre

    static void bourdastreTick(BourdastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == BourdastreAnims.DARD) {
            float ms = e.animMillis(a);
            if (ms < 450 && r.nextInt(2) == 0) {                          // le dard se charge
                Vec3 s = e.stinger(1.0F);
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), s.x, s.y, s.z, 0, -0.01, 0);
            } else if (ms > 450 && ms < 800) {                             // trainee de la charge
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX(), e.getY() + 0.4, e.getZ(), 0, 0, 0);
            }
        } else if (a == BourdastreAnims.BOMBE && e.animMillis(a) < 800 && r.nextInt(2) == 0) {
            level.addParticle(PallastreRegistry.ACID_DROP.get(), e.getX() + (r.nextDouble() - 0.5) * 0.3, e.getY() + 0.1,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.3, 0, -0.02, 0);                   // le miel suinte de l'abdomen
        }
        if (e.isAlive() && r.nextInt(14) == 0)
            level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.6, e.getZ() + (r.nextDouble() - 0.5) * 0.6,
                    0, 0.01, 0);
    }

    static void bourdastreDeath(BourdastreEntity e) {
        RandomSource r = e.getRandom();
        if (r.nextInt(3) == 0)
            e.level().addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.3, e.getZ() + (r.nextDouble() - 0.5) * 0.8,
                    0, 0.03, 0);
    }

    // ---------------------------------------------------------------------------------------------- Scolastre

    static void scolastreTick(ScolastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        if (a == ScolastreAnims.GERBE) {
            float ms = e.animMillis(a);
            if (ms < 740) {                                               // les epines du dos se chargent
                double k = (r.nextDouble() - 0.5) * 2.4;
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() - Mth.sin(yaw) * k, e.getY() + 0.55 + r.nextDouble() * 0.25,
                        e.getZ() + Mth.cos(yaw) * k, 0, 0.02, 0);
            }
        } else if (a == ScolastreAnims.MORSURE) {
            float ms = e.animMillis(a);
            if (ms < 450 && r.nextInt(2) == 0) {                          // bave d'acide aux pinces
                Vec3 h = e.head(1.0F);
                level.addParticle(PallastreRegistry.ACID_DROP.get(), h.x, h.y, h.z, 0, -0.02, 0);
            }
        } else if (a == ScolastreAnims.FOUIR) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 1000 || ms > 2050 && ms < 2400) {      // terre projetee en plongeant et en jaillissant
                Vec3 h = ms < 1000 ? e.head(1.0F) : e.position();
                for (int i = 0; i < 2; i++)
                    level.addParticle(PallastreRegistry.ACID_GLOW.get(), h.x + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.1, h.z + (r.nextDouble() - 0.5) * 0.6,
                            (r.nextDouble() - 0.5) * 0.1, 0.12 + r.nextDouble() * 0.1, (r.nextDouble() - 0.5) * 0.1);
            }
        }
        if (e.isAlive() && !e.isInvisible() && r.nextInt(12) == 0) {      // lueur des epines
            double k = (r.nextDouble() - 0.5) * 2.4;
            level.addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() - Mth.sin(yaw) * k, e.getY() + 0.6, e.getZ() + Mth.cos(yaw) * k, 0, 0.01, 0);
        }
    }

    static void scolastreDeath(ScolastreEntity e) {
        RandomSource r = e.getRandom();
        if (r.nextInt(2) == 0)
            e.level().addParticle(PallastreRegistry.ACID_GLOW.get(), e.getX() + (r.nextDouble() - 0.5) * 1.4, e.getY() + 0.2, e.getZ() + (r.nextDouble() - 0.5) * 1.4,
                    0, 0.03, 0);
    }

    // ---------------------------------------------------------------------------------------------- Matriastre (boss)

    static void matriastreTick(MatriastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        Vec3 c = e.crown(1.0F);
        if (a == MatriastreAnims.PLUIE || a == MatriastreAnims.EVEIL) {          // la couronne s'embrase
            float ms = e.animMillis(a);
            if (ms > (a == MatriastreAnims.EVEIL ? 1800 : 500) && ms < (a == MatriastreAnims.EVEIL ? 3200 : 2800))
                for (int i = 0; i < 3; i++)
                    level.addParticle(PallastreRegistry.ACID_GLOW.get(), c.x + (r.nextDouble() - 0.5) * 0.8, c.y + r.nextDouble() * 0.6,
                            c.z + (r.nextDouble() - 0.5) * 0.8, (r.nextDouble() - 0.5) * 0.06, 0.08 + r.nextDouble() * 0.08, (r.nextDouble() - 0.5) * 0.06);
        } else if (a == MatriastreAnims.SPORES && e.animMillis(a) < 1700) {
            for (int i = 0; i < 2; i++)
                level.addParticle(AcidFamilyRegistry.SPORE.get(), c.x + (r.nextDouble() - 0.5) * 2.5, c.y - r.nextDouble() * 0.8,
                        c.z + (r.nextDouble() - 0.5) * 2.5, 0, 0.02, 0);
        } else if (a == MatriastreAnims.CRACHAT && e.animMillis(a) < 600) {
            Vec3 m = e.mouth(1.0F);
            level.addParticle(PallastreRegistry.ACID_DROP.get(), m.x + (r.nextDouble() - 0.5) * 0.4, m.y, m.z + (r.nextDouble() - 0.5) * 0.4, 0, -0.03, 0);
        } else if (a == MatriastreAnims.PONTE && e.animMillis(a) < 1300 && r.nextInt(2) == 0) {
            Vec3 s = e.sac(1.0F);
            level.addParticle(PallastreRegistry.ACID_BUBBLE.get(), s.x + (r.nextDouble() - 0.5) * 0.9, s.y + (r.nextDouble() - 0.5) * 0.7,
                    s.z + (r.nextDouble() - 0.5) * 0.9, 0, 0.01, 0);
        }
        if (r.nextInt(5) == 0)                                                  // pollen lumineux de la couronne, gouttes du sac
            level.addParticle(AcidFamilyRegistry.SPORE.get(), c.x + (r.nextDouble() - 0.5) * 1.2, c.y + r.nextDouble() * 0.4, c.z + (r.nextDouble() - 0.5) * 1.2,
                    0, -0.01, 0);
        if (r.nextInt(8) == 0) {
            Vec3 s = e.sac(1.0F);
            level.addParticle(PallastreRegistry.ACID_DROP.get(), s.x + (r.nextDouble() - 0.5) * 0.6, s.y - 0.4, s.z + (r.nextDouble() - 0.5) * 0.6, 0, -0.02, 0);
        }
    }

    static void matriastreDeath(MatriastreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int n = e.deathTime > 40 ? 4 : 1;
        for (int i = 0; i < n; i++)
            level.addParticle(e.deathTime > 40 ? PallastreRegistry.ACID_GLOW.get() : AcidFamilyRegistry.SPORE.get(), e.getX() + (r.nextDouble() - 0.5) * 3.0,
                    e.getY() + 0.3 + r.nextDouble() * 1.5, e.getZ() + (r.nextDouble() - 0.5) * 3.0, 0, 0.04, 0);
    }

    // ---------------------------------------------------------------------------------------------- projectiles, zones

    static void shotTick(AcidShotEntity s) {
        RandomSource r = s.getRandom();
        if (s.kind() == AcidShotEntity.SEED && r.nextInt(2) == 0)
            s.level().addParticle(AcidFamilyRegistry.SPORE.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
        else if (s.kind() == AcidShotEntity.HONEY)
            s.level().addParticle(PallastreRegistry.ACID_DROP.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
        else if (s.kind() == AcidShotEntity.SPIT && r.nextInt(2) == 0)
            s.level().addParticle(PallastreRegistry.ACID_DROP.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
        else if (s.kind() == AcidShotEntity.SCALE)
            s.level().addParticle(AcidFamilyRegistry.SCALE_DUST.get(), s.getX(), s.getY() + 0.1, s.getZ(), 0, 0, 0);
    }

    static void hazardTick(AcidHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        float rad = h.radius();
        if (h.kind() == AcidHazardEntity.ROOTS) {
            if (h.tickCount < AcidHazardEntity.ROOT_DELAY) {       // le sol se fissure : etincelles sur le cercle
                double a = r.nextDouble() * Math.PI * 2, k = rad * (0.3 + 0.7 * r.nextDouble());
                level.addParticle(PallastreRegistry.ACID_GLOW.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.05, h.getZ() + Math.sin(a) * k, 0, 0.03, 0);
            }
        } else if (h.kind() == AcidHazardEntity.BURROW) {
            if (h.tickCount < AcidHazardEntity.BURROW_DELAY) {     // le sol tremble et crache de la poussiere d'acide
                for (int i = 0; i < 1 + h.tickCount / 7; i++) {
                    double a = r.nextDouble() * Math.PI * 2, k = rad * Math.sqrt(r.nextDouble());
                    level.addParticle(PallastreRegistry.ACID_GLOW.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.05, h.getZ() + Math.sin(a) * k,
                            0, 0.04 + r.nextDouble() * 0.05, 0);
                }
            }
        } else if (h.kind() == AcidHazardEntity.HONEY) {
            if (r.nextInt(5) == 0) {                                       // bulles visqueuses
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad * 0.8;
                level.addParticle(PallastreRegistry.ACID_BUBBLE.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.05, h.getZ() + Math.sin(a) * k, 0, 0, 0);
            }
        } else {
            float life = h.life(), t = h.tickCount;
            float fade = t > life - 20 ? Math.max(0, (life - t) / 20.0F) : 1.0F;
            int n = (int) (3 * fade + r.nextFloat());
            for (int i = 0; i < n; i++) {
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(AcidFamilyRegistry.SPORE.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.1 + r.nextDouble() * 1.6,
                        h.getZ() + Math.sin(a) * k, -Math.sin(a) * 0.02, 0.004, Math.cos(a) * 0.02);
            }
            if (r.nextInt(4) == 0) {
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(PallastreRegistry.ACID_BUBBLE.get(), h.getX() + Math.cos(a) * k, h.getY() + 0.05, h.getZ() + Math.sin(a) * k, 0, 0, 0);
            }
        }
    }

    static float clamp01(float v) {
        return Mth.clamp(v, 0.0F, 1.0F);
    }
}
