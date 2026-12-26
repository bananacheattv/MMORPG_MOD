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
        } else if (s.kind() == FireShotEntity.FEATHER) {
            if (r.nextInt(2) == 0) ember(level, s.position(), 0.15, 0.0, r);
        } else if (s.kind() == FireShotEntity.METEOR) {              // longue trainee de feu et de fumee noire
            Vec3 p = s.position();
            for (int i = 0; i < 3; i++) flame(level, p.add(0, 0.5 + r.nextDouble() * 2.0, 0), 0.6, 0.02, r);
            level.addParticle(FireFamilyRegistry.SMOKE.get(), p.x + (r.nextDouble() - 0.5), p.y + 2.5, p.z + (r.nextDouble() - 0.5), 0, 0.02, 0);
            ember(level, p, 0.8, 0.05, r);
        } else if (s.kind() == FireShotEntity.LAVA) {                // gouttes de lave qui tombent, fumee noire
            Vec3 p = s.position();
            level.addParticle(FireFamilyRegistry.FLAME.get(), p.x + (r.nextDouble() - 0.5) * 0.3, p.y - 0.1, p.z + (r.nextDouble() - 0.5) * 0.3, 0, -0.06, 0);
            if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), p.x, p.y + 0.1, p.z, 0, 0.03, 0);
            if (r.nextInt(2) == 0) ember(level, p, 0.4, 0.02, r);
        }
    }

    static void hazardTick(FireHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        int t = h.tickCount;
        float rad = h.radius();
        hazardMagma(h, level, r, t, rad);
        if (h.kind() == FireHazardEntity.PILLAR || h.kind() == FireHazardEntity.EMERGE) {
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

    private static void hazardMagma(FireHazardEntity h, Level level, RandomSource r, int t, float rad) {
        if (h.kind() == FireHazardEntity.LAVA_POOL) {
            if (t > h.life() - 20) {                                 // la flaque se fige : fumee
                if (r.nextInt(3) == 0)
                    level.addParticle(FireFamilyRegistry.SMOKE.get(), h.getX() + (r.nextDouble() - 0.5) * rad, h.getY() + 0.1, h.getZ() + (r.nextDouble() - 0.5) * rad, 0, 0.02, 0);
                return;
            }
            if (r.nextInt(3) == 0) {                                 // une bulle eclate : braises et petite flamme
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad * 0.8;
                double x = h.getX() + Math.cos(a) * k, z = h.getZ() + Math.sin(a) * k;
                for (int i = 0; i < 3; i++) level.addParticle(FireFamilyRegistry.EMBER.get(), x, h.getY() + 0.08, z, (r.nextDouble() - 0.5) * 0.08, 0.08 + r.nextDouble() * 0.06, (r.nextDouble() - 0.5) * 0.08);
                level.addParticle(FireFamilyRegistry.FLAME.get(), x, h.getY() + 0.15, z, 0, 0.03, 0);
            }
            if (r.nextInt(5) == 0)
                level.addParticle(FireFamilyRegistry.SMOKE.get(), h.getX() + (r.nextDouble() - 0.5) * rad, h.getY() + 0.3, h.getZ() + (r.nextDouble() - 0.5) * rad, 0, 0.03, 0);
        } else if (h.kind() == FireHazardEntity.QUAKE && t <= FireHazardEntity.QUAKE_TICKS) {
            float front = h.quakeRadius(t);                          // debris et braises projetes par le front de l'onde
            for (int i = 0; i < 8; i++) {
                double a = r.nextDouble() * Math.PI * 2;
                double x = h.getX() + Math.cos(a) * front, z = h.getZ() + Math.sin(a) * front;
                level.addParticle(i % 2 == 0 ? FireFamilyRegistry.ASH.get() : FireFamilyRegistry.EMBER.get(), x, h.getY() + 0.1, z,
                        Math.cos(a) * 0.08, 0.15 + r.nextDouble() * 0.15, Math.sin(a) * 0.08);
            }
            if (t % 2 == 0)
                level.addParticle(FireFamilyRegistry.SMOKE.get(), h.getX() + Math.cos(t) * front, h.getY() + 0.3, h.getZ() + Math.sin(t) * front, 0, 0.04, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Serpyre

    static void serpyreTick(SerpyreEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        Vec3 f = new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
        if (a == SerpyreAnims.SOUFFLE) {
            float ms = e.animMillis(a);
            Vec3 m = e.mouth(1.0F);
            if (ms > 250 && ms < 600) {                                                   // la gorge s'embrase
                ember(level, m.add(f.scale(-0.3)).add(0, -0.3, 0), 0.3, 0.02, r);
            } else if (ms >= 600 && ms < 1600) {                                          // le jet : flammes projetees en cone
                for (int i = 0; i < 6; i++) {
                    double sp = 0.35 + r.nextDouble() * 0.25;
                    Vec3 d = f.yRot((float) ((r.nextDouble() - 0.5) * 0.5)).add(0, -0.12 + (r.nextDouble() - 0.5) * 0.15, 0).normalize().scale(sp);
                    level.addParticle(FireFamilyRegistry.FLAME.get(), m.x, m.y, m.z, d.x, d.y, d.z);
                }
                Vec3 d = f.scale(0.5).add(0, 0.02, 0);
                level.addParticle(FireFamilyRegistry.EMBER.get(), m.x, m.y, m.z, d.x + (r.nextDouble() - 0.5) * 0.2, d.y, d.z + (r.nextDouble() - 0.5) * 0.2);
                if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), m.x + f.x * 3, m.y + 0.4, m.z + f.z * 3, 0, 0.04, 0);
            }
        } else if (a == SerpyreAnims.MORSURE) {
            float ms = e.animMillis(a);
            if (ms < 550 && r.nextInt(2) == 0) flame(level, e.mouth(1.0F), 0.1, 0.01, r);
        } else if (a == SerpyreAnims.FOUIR) {
            float ms = e.animMillis(a);
            if (ms > 400 && ms < 1000)                                                     // il s'enfonce : terre et cendres
                for (int i = 0; i < 3; i++) level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 0.1,
                        e.getZ() + (r.nextDouble() - 0.5) * 1.2, 0, 0.12, 0);
            if (ms > 2050 && ms < 2400) {                                                  // il jaillit : gerbe de feu
                flame(level, e.position().add(0, 0.3 + r.nextDouble() * 1.5, 0), 0.8, 0.15, r);
                ember(level, e.position().add(0, 0.5, 0), 1.0, 0.25, r);
            }
        }
        if (!e.isAlive() || e.burrowed()) return;
        if (r.nextInt(4) == 0) ember(level, e.position().add(0, 0.45, 0).add(f.scale(-0.4 - r.nextDouble() * 2.0)), 0.3, 0.04, r);   // crete de braises
        if (r.nextInt(5) == 0) ember(level, e.tailTip(1.0F), 0.15, 0.03, r);
        if (r.nextInt(8) == 0) {                                                           // langue de flamme
            Vec3 m = e.mouth(1.0F);
            level.addParticle(FireFamilyRegistry.FLAME.get(), m.x + f.x * 0.3, m.y - 0.05, m.z + f.z * 0.3, f.x * 0.02, 0, f.z * 0.02);
        }
    }

    static void serpyreDeath(SerpyreEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
        Vec3 f = new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
        if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() - f.x * r.nextDouble() * 2, e.getY() + 0.3, e.getZ() - f.z * r.nextDouble() * 2, 0, 0.04, 0);
        if (e.deathTime > 14 && r.nextInt(2) == 0)
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 1.5, e.getY() + 0.4, e.getZ() + (r.nextDouble() - 0.5) * 1.5, 0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Molossard

    static void molossardTick(MolossardEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        boolean blaze = e.blazing();
        for (int i = 0; i < 3; i++)                                                        // la criniere brule toujours, plus fort embrasee
            if (blaze || r.nextInt(3) == 0) flame(level, e.mane(1.0F, i), blaze ? 0.25 : 0.12, blaze ? 0.06 : 0.02, r);
        if (r.nextInt(blaze ? 1 : 4) == 0) flame(level, e.tail(1.0F), 0.1, 0.02, r);
        if (blaze) {
            ember(level, e.position().add(0, 0.6, 0), 0.6, 0.05, r);
            if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.FLAME.get(), e.getX() + (r.nextDouble() - 0.5) * 1.6, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.6, 0, 0.05, 0);                  // l'aura roussit le sol autour de lui
        }
        if (a == MolossardAnims.CROCS) {
            float ms = e.animMillis(a);
            if (ms < 700 && r.nextInt(2) == 0) ember(level, e.mouth(1.0F), 0.12, 0.02, r);
        } else if (a == MolossardAnims.RUEE) {
            float ms = e.animMillis(a);
            if (ms < 550 && r.nextInt(2) == 0)                                              // il gratte le sol : terre et cendres
                level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() - Mth.sin(e.yBodyRot * Mth.DEG_TO_RAD + Mth.PI) * 0.6, e.getY() + 0.1,
                        e.getZ() + Mth.cos(e.yBodyRot * Mth.DEG_TO_RAD + Mth.PI) * 0.6, 0, 0.1, 0);
            else if (ms >= 550 && ms < 1350) {                                              // charge : trainee de feu derriere lui
                for (int i = 0; i < 3; i++) flame(level, e.position().add(0, 0.3 + r.nextDouble() * 0.6, 0), 0.4, 0.01, r);
                level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX(), e.getY() + 0.5, e.getZ(), 0, 0.03, 0);
            }
        } else if (a == MolossardAnims.EMBRASEMENT) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 950) for (int i = 0; i < 3; i++) flame(level, e.mane(1.0F, i), 0.3, 0.08, r);
        }
    }

    static void molossardDeath(MolossardEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime < 20 && r.nextInt(2) == 0) flame(level, e.mane(1.0F, r.nextInt(3)), 0.1, 0.01, r);
        if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5), e.getY() + 0.5, e.getZ() + (r.nextDouble() - 0.5), 0, 0.04, 0);
        if (e.deathTime > 16 && r.nextInt(2) == 0)
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 1.3, e.getY() + 0.3, e.getZ() + (r.nextDouble() - 0.5) * 1.3, 0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Volcarion

    static void volcarionTick(VolcarionEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        boolean asleep = a == VolcarionAnims.EVEIL && ms < 1400;
        if (!asleep) {
            if (r.nextInt(2) == 0) flame(level, e.crown(1.0F), 0.25, 0.06, r);               // couronne de flammes
            for (int s = -1; s <= 1; s += 2) if (r.nextInt(3) == 0) flame(level, e.shoulder(1.0F, s), 0.15, 0.1, r);   // volcans des epaules
            if (r.nextInt(3) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.chimney(1.0F, r.nextInt(3)).x, e.chimney(1.0F, 0).y + 0.3,
                    e.chimney(1.0F, r.nextInt(3)).z, 0, 0.06, 0);                                // cheminees qui fument
            if (r.nextInt(4) == 0) ember(level, e.heart(1.0F), 0.2, 0.02, r);
        } else if (r.nextInt(3) == 0) {
            level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 2, e.getY() + 1.5, e.getZ() + (r.nextDouble() - 0.5) * 2, 0, 0.03, 0);
        }
        boolean charging = (a == VolcarionAnims.METEORES && ms > 400 && ms < 1100) || (a == VolcarionAnims.CATACLYSME && ms > 600 && ms < 1600)
                || (a == VolcarionAnims.EVEIL && ms > 1800 && ms < 2600) || (a == VolcarionAnims.APPEL && ms > 1300 && ms < 2000);
        if (charging) {                                                                         // le coeur et les volcans crachent
            Vec3 h = e.heart(1.0F);
            for (int i = 0; i < 2; i++) flame(level, h, 0.35, 0.05, r);
            ember(level, h, 0.5, 0.1, r);
            for (int s = -1; s <= 1; s += 2) {
                Vec3 v = e.shoulder(1.0F, s);
                level.addParticle(FireFamilyRegistry.FLAME.get(), v.x, v.y + 0.2, v.z, (r.nextDouble() - 0.5) * 0.1, 0.3 + r.nextDouble() * 0.2, (r.nextDouble() - 0.5) * 0.1);
                ember(level, v.add(0, 0.5, 0), 0.3, 0.25, r);
            }
            for (int i = 0; i < 3; i++) {
                Vec3 c = e.chimney(1.0F, i);
                if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.FLAME.get(), c.x, c.y + 0.2, c.z, 0, 0.25, 0);
            }
        }
    }

    static void volcarionDeath(VolcarionEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime < 30 && r.nextInt(2) == 0) flame(level, e.heart(1.0F), 0.4, 0.04, r);
        if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 2.5, e.getY() + 1.0 + r.nextDouble(),
                e.getZ() + (r.nextDouble() - 0.5) * 2.5, 0, 0.05, 0);
        if (e.deathTime > 25 && r.nextInt(2) == 0)
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 3, e.getY() + 0.5, e.getZ() + (r.nextDouble() - 0.5) * 3, 0, 0.02, 0);
    }

    // ---------------------------------------------------------------------------------------------- Corbrase

    static void corbraseTick(CorbraseEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (e.comet()) {                                                       // tout le corps flambe, longue queue de feu
            Vec3 p = e.chest(1.0F);
            for (int i = 0; i < 3; i++) flame(level, p, 0.5, 0.02, r);
            ember(level, p, 0.6, 0.03, r);
            Vec3 v = e.getDeltaMovement();
            if (v.lengthSqr() > 0.1) {
                for (int i = 1; i <= 3; i++) flame(level, p.subtract(v.scale(i * 0.35)), 0.3, 0.0, r);
                level.addParticle(FireFamilyRegistry.SMOKE.get(), p.x - v.x, p.y - v.y, p.z - v.z, 0, 0.02, 0);
            }
        } else if (a == CorbraseAnims.PLUMES) {
            float ms = e.animMillis(a);
            if (ms > 200 && ms < 560 && r.nextInt(2) == 0) ember(level, e.chest(1.0F), 0.3, 0.02, r);     // le coeur s'avive
        } else if (a == CorbraseAnims.PIQUE) {
            float ms = e.animMillis(a);
            if (ms > 500 && ms < 900) flame(level, e.beak(1.0F), 0.1, 0.0, r);                              // bec brulant en piquant
        }
        if (!e.isAlive()) return;
        if (r.nextInt(3) == 0) ember(level, e.wingTip(1.0F, r.nextBoolean()), 0.15, -0.01, r);              // les remiges perdent des braises
        if (r.nextInt(10) == 0) level.addParticle(FireFamilyRegistry.ASH.get(), e.getX(), e.getY() + 0.2, e.getZ(), 0, -0.02, 0);
    }

    static void corbraseDeath(CorbraseEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX(), e.getY() + 0.3, e.getZ(), 0, 0.03, 0);
        if (e.deathTime > 12 && r.nextInt(2) == 0)                                                            // il tombe en cendres
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 0.8, e.getY() + 0.3, e.getZ() + (r.nextDouble() - 0.5) * 0.8, 0, 0.02, 0);
        if (e.deathTime < 16 && r.nextInt(3) == 0) ember(level, e.chest(1.0F), 0.2, 0.04, r);
    }

    // ---------------------------------------------------------------------------------------------- Magmasaure

    static void magmasaureTick(MagmasaureEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == MagmasaureAnims.MORSURE) {
            float ms = e.animMillis(a);
            if (ms < 450 && r.nextInt(2) == 0) flame(level, e.muzzle(1.0F), 0.2, 0.02, r);                  // gueule ouverte, brasier
        } else if (a == MagmasaureAnims.QUEUE) {
            float ms = e.animMillis(a);
            if (ms > 450 && ms < 900) {                                                                        // la massue laisse un sillage de braises
                Vec3 c = e.club(1.0F);
                double ang = (ms - 450) / 450.0 * Math.PI * 2 + e.yBodyRot * Mth.DEG_TO_RAD;
                Vec3 p = e.position().add(Math.sin(ang) * 2.6, 0.8, -Math.cos(ang) * 2.6);
                ember(level, p, 0.4, 0.05, r);
                ember(level, c, 0.3, 0.05, r);
            }
        } else if (a == MagmasaureAnims.CRACHAT) {
            float ms = e.animMillis(a);
            if (ms > 250 && ms < 900) {                                                                        // la gorge bouillonne
                Vec3 t = e.throat(1.0F);
                if (r.nextInt(2) == 0) ember(level, t, 0.5, 0.04, r);
                if (ms > 600) flame(level, e.muzzle(1.0F), 0.15, 0.03, r);
                if (r.nextInt(4) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), t.x, t.y + 0.3, t.z, 0, 0.03, 0);
            }
        } else if (a == MagmasaureAnims.ERUPTION) {
            float ms = e.animMillis(a);
            if (ms > 200 && ms < 1250) {                                                                       // il se cabre : les cheminees crachent
                for (int i = 0; i < 4; i++) {
                    Vec3 v = e.vent(1.0F, i).add(0, 0.2 + ms / 1250.0 * 0.5, 0);
                    flame(level, v, 0.15, 0.12, r);
                    if (r.nextInt(2) == 0) ember(level, v, 0.2, 0.18, r);
                }
                if (r.nextInt(2) == 0) level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX(), e.getY() + 2.2, e.getZ(), 0, 0.06, 0);
            }
        }
        if (!e.isAlive()) return;
        if (r.nextInt(e.alert() ? 3 : 6) == 0) {                                                               // les cheminees fument et crachent des braises
            Vec3 v = e.vent(1.0F, r.nextInt(4));
            if (r.nextBoolean()) level.addParticle(FireFamilyRegistry.SMOKE.get(), v.x, v.y + 0.1, v.z, 0, 0.04, 0);
            else ember(level, v.add(0, 0.1, 0), 0.15, 0.06, r);
        }
        if (r.nextInt(10) == 0) level.addParticle(FireFamilyRegistry.FLAME.get(), e.muzzle(1.0F).x, e.muzzle(1.0F).y - 0.1, e.muzzle(1.0F).z, 0, -0.02, 0);  // la gueule bave du magma
        if (e.walkAnimation.speed() > 0.3F && r.nextInt(3) == 0)                                              // pas lourds : poussiere de cendre
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 2.0, e.getY() + 0.05, e.getZ() + (r.nextDouble() - 0.5) * 2.0, 0, 0.04, 0);
    }

    static void magmasaureDeath(MagmasaureEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime > 6 && r.nextInt(2) == 0)                // le magma refroidit : fumee des fissures et des cheminees
            level.addParticle(FireFamilyRegistry.SMOKE.get(), e.getX() + (r.nextDouble() - 0.5) * 1.6, e.getY() + 0.4 + r.nextDouble() * 0.8,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.6, 0, 0.04, 0);
        if (e.deathTime < 20 && r.nextInt(2) == 0) ember(level, e.vent(1.0F, r.nextInt(4)), 0.2, 0.06, r);
        if (e.deathTime > 14 && r.nextInt(3) == 0)
            level.addParticle(FireFamilyRegistry.ASH.get(), e.getX() + (r.nextDouble() - 0.5) * 2.0, e.getY() + 0.8 + r.nextDouble() * 0.5,
                    e.getZ() + (r.nextDouble() - 0.5) * 2.0, 0, 0.01, 0);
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
