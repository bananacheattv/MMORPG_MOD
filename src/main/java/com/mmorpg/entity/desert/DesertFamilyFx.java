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

    // ---------------------------------------------------------------------------------------------- Sablarcos

    static void sablarcosTick(SablarcosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == SablarcosAnims.PERCANTE) {
            float ms = e.animMillis(a);
            Vec3 tip = e.bowPoint(1.0F, true);
            if (ms > 400 && ms < 1280) {          // l'ame afflue vers la pointe : flammeches aspirees, de plus en plus
                int n = 1 + (int) ((ms - 400) / 300);
                for (int i = 0; i < n; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 0.9 + r.nextDouble() * 0.5;
                    Vec3 from = tip.add(Math.cos(ang) * k, (r.nextDouble() - 0.5) * k, Math.sin(ang) * k);
                    Vec3 v = tip.subtract(from).scale(0.16);
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
            }
        } else if (a == SablarcosAnims.VOLEE) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 1050 && r.nextInt(2) == 0) {   // la fleche pointee au ciel s'embrase
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() + (r.nextDouble() - 0.5) * 0.3, e.getY() + 2.3 + r.nextDouble() * 0.3,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.3, 0, 0.04, 0);
            }
        } else if (a == SablarcosAnims.TIR && e.animMillis(a) < 550 && r.nextInt(3) == 0) {
            Vec3 tip = e.bowPoint(1.0F, false);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), tip.x, tip.y, tip.z, 0, 0.02, 0);
        } else if (a == SablarcosAnims.SABLE && e.animMillis(a) > 400 && e.animMillis(a) < 700) {
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX(), e.getY() + 0.1, e.getZ(), 0, 0.02, 0);
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.004 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.4, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.4, 0, 0.02, 0);
        if (r.nextInt(e.alert() ? 5 : 12) == 0) {                      // orbites
            float yaw = e.yBodyRot * Mth.DEG_TO_RAD;
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() - Mth.sin(yaw) * 0.2, e.getY() + 1.82, e.getZ() + Mth.cos(yaw) * 0.2, 0, 0.03, 0);
        }
    }

    static void sablarcosDeath(SablarcosEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 8 && r.nextInt(2) == 0)
            e.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.5 + r.nextDouble() * 0.4,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0.05, 0);
    }

    // ---------------------------------------------------------------------------------------------- Scorpios

    static void scorpiosTick(ScorpiosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == ScorpiosAnims.VENIN) {
            float ms = e.animMillis(a);
            Vec3 g = e.tailTip(1.0F, false);
            if (ms > 250 && ms < 800) {           // la glande deborde : gouttes de venin et bulles
                if (r.nextInt(2) == 0)
                    level.addParticle(DesertFamilyRegistry.VENOM_DROP.get(), g.x + (r.nextDouble() - 0.5) * 0.2, g.y, g.z + (r.nextDouble() - 0.5) * 0.2, 0, -0.02, 0);
                if (r.nextInt(3) == 0)
                    level.addParticle(DesertFamilyRegistry.VENOM_BUBBLE.get(), g.x + (r.nextDouble() - 0.5) * 0.25, g.y + 0.1, g.z + (r.nextDouble() - 0.5) * 0.25, 0, 0.01, 0);
            }
        } else if (a == ScorpiosAnims.DARD) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 640 && r.nextInt(2) == 0) {   // l'aiguillon suinte
                Vec3 g = e.tailTip(1.0F, false).add(0, 0.1, 0);
                level.addParticle(DesertFamilyRegistry.VENOM_DROP.get(), g.x, g.y, g.z, 0, 0.0, 0);
            }
        } else if (a == ScorpiosAnims.TOURBILLON) {
            float ms = e.animMillis(a);
            if (ms > 400 && ms < 1000)
                for (int i = 0; i < 2; i++) {
                    double ang = r.nextDouble() * Math.PI * 2;
                    level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + Math.cos(ang) * 1.2, e.getY() + 0.1, e.getZ() + Math.sin(ang) * 1.2,
                            Math.cos(ang) * 0.12, 0.04, Math.sin(ang) * 0.12);
                }
        } else if (a == ScorpiosAnims.PINCES && e.animMillis(a) < 380 && r.nextInt(3) == 0) {
            Vec3 c = e.clawPoint(1.0F);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y + 0.1, c.z, 0, 0.02, 0);
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.003 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 1.2, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.2, 0, 0.02, 0);
        if (r.nextInt(e.alert() ? 10 : 25) == 0) {                     // la glande perle
            Vec3 g = e.tailTip(1.0F, false);
            level.addParticle(DesertFamilyRegistry.VENOM_DROP.get(), g.x, g.y - 0.05, g.z, 0, 0, 0);
        }
        if (r.nextInt(e.alert() ? 6 : 14) == 0) {                      // yeux
            Vec3 c = e.clawPoint(1.0F), p = e.position();
            Vec3 eye = p.add(c.subtract(p).scale(0.42));
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), eye.x, e.getY() + 0.5, eye.z, 0, 0.03, 0);
        }
    }

    static void scorpiosDeath(ScorpiosEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {
            Vec3 c = e.soulCore(1.0F);
            e.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x + (r.nextDouble() - 0.5) * 0.5, c.y, c.z + (r.nextDouble() - 0.5) * 0.5, 0, 0.05, 0);
        }
        if (e.deathTime > 10 && r.nextInt(3) == 0)
            e.level().addParticle(DesertFamilyRegistry.VENOM_BUBBLE.get(), e.getX() + (r.nextDouble() - 0.5) * 1.0, e.getY() + 0.1,
                    e.getZ() + (r.nextDouble() - 0.5) * 1.0, 0, 0.0, 0);
    }

    // ---------------------------------------------------------------------------------------------- Vautros

    static void vautrosTick(VautrosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == VautrosAnims.PLONGEON) {
            float ms = e.animMillis(a);
            if (ms > 550 && ms < 900)                                       // trainee d'ame pendant le pique
                for (int i = 0; i < 3; i++)
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.5 + (r.nextDouble() - 0.5) * 0.4,
                            e.getZ() + (r.nextDouble() - 0.5) * 0.6, 0, 0.01, 0);
        } else if (a == VautrosAnims.TEMPETE) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 1500) {                                    // le souffle des ailes souleve le sable au sol
                int ground = level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, e.getBlockX(), e.getBlockZ());
                if (e.getY() - ground < 8)
                    for (int i = 0; i < 2; i++) {
                        double ang = r.nextDouble() * Math.PI * 2;
                        level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + Math.cos(ang) * 0.8, ground + 0.1, e.getZ() + Math.sin(ang) * 0.8,
                                Math.cos(ang) * 0.2, 0.03, Math.sin(ang) * 0.2);
                    }
                if (ms > 850 && ms < 1100) {
                    Vec3 c = e.soulCore(1.0F);
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y + 0.6, c.z, (r.nextDouble() - 0.5) * 0.1, 0.08, (r.nextDouble() - 0.5) * 0.1);
                }
            }
        } else if (a == VautrosAnims.PLUMES && e.animMillis(a) > 250 && e.animMillis(a) < 580 && r.nextInt(2) == 0) {
            Vec3 w = e.wingTip(1.0F, r.nextBoolean());
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), w.x, w.y, w.z, 0, 0.02, 0);
        }
        if (!e.isAlive()) return;
        if (r.nextInt(4) == 0) {                                            // les remiges flambent d'ame
            Vec3 w = e.wingTip(1.0F, r.nextBoolean());
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), w.x + (r.nextDouble() - 0.5) * 0.3, w.y + (r.nextDouble() - 0.5) * 0.4,
                    w.z + (r.nextDouble() - 0.5) * 0.3, 0, 0.0, 0);
        }
    }

    static void vautrosDeath(VautrosEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {
            Vec3 c = e.soulCore(1.0F);
            e.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x + (r.nextDouble() - 0.5) * 0.6, c.y, c.z + (r.nextDouble() - 0.5) * 0.6, 0, 0.05, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Embaumos

    static void embaumosTick(EmbaumosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == EmbaumosAnims.RITUEL) {
            float ms = e.animMillis(a);
            if (ms < 1600) {                                                 // l'ame monte du cercle vers la gemme
                for (int i = 0; i < 2; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.5 + r.nextDouble() * 2.5;
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), e.getX() + Math.cos(ang) * k, e.getY() + 0.1, e.getZ() + Math.sin(ang) * k,
                            0, 0.06 + r.nextDouble() * 0.04, 0);
                }
                Vec3 g = e.gem(1.0F);
                if (r.nextInt(2) == 0) level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), g.x, g.y, g.z, 0, 0.03, 0);
            }
        } else if (a == EmbaumosAnims.JARRE) {
            float ms = e.animMillis(a);
            if (ms > 300 && ms < 760) {                                      // le vase fume la poussiere maudite
                Vec3 h = e.hand(1.0F, true);
                level.addParticle(DesertFamilyRegistry.CURSE_DUST.get(), h.x + (r.nextDouble() - 0.5) * 0.2, h.y + 0.2, h.z + (r.nextDouble() - 0.5) * 0.2, 0, 0.02, 0);
            }
        } else if (a == EmbaumosAnims.BANDELETTES && e.animMillis(a) < 600 && r.nextInt(2) == 0) {
            Vec3 h = e.hand(1.0F, false);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.x, h.y, h.z, 0, 0.02, 0);
        }
        if (!e.isAlive()) return;
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.003 && e.onGround() && r.nextInt(3) == 0)   // la robe traine dans le sable
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 0.5, e.getY() + 0.05,
                    e.getZ() + (r.nextDouble() - 0.5) * 0.5, 0, 0.01, 0);
        if (r.nextInt(e.alert() ? 5 : 12) == 0) {                          // la gemme de la crosse
            Vec3 g = e.gem(1.0F);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), g.x, g.y, g.z, 0, 0.02, 0);
        }
    }

    static void embaumosDeath(EmbaumosEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {
            Vec3 c = e.soulCore(1.0F);
            e.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x + (r.nextDouble() - 0.5) * 0.4, c.y - 0.4, c.z + (r.nextDouble() - 0.5) * 0.4, 0, 0.05, 0);
        }
        if (e.deathTime == 5)
            for (int i = 0; i < 8; i++)                                     // le vase lache se brise
                e.level().addParticle(DesertFamilyRegistry.CURSE_DUST.get(), e.getX() + (r.nextDouble() - 0.5) * 0.6, e.getY() + 0.3,
                        e.getZ() + (r.nextDouble() - 0.5) * 0.6, 0, 0.03, 0);
    }

    // ---------------------------------------------------------------------------------------------- Pharaos

    static void pharaosTick(PharaosEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animMillis(a);
            if (a == PharaosAnims.CRANES && ms < 900) {                     // l'ankh rougeoie d'ame
                Vec3 k = e.ankh(1.0F);
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), k.x + (r.nextDouble() - 0.5) * 0.3, k.y, k.z + (r.nextDouble() - 0.5) * 0.3, 0, 0.03, 0);
            } else if ((a == PharaosAnims.JUGEMENT || a == PharaosAnims.REVEIL || a == PharaosAnims.EVEIL) && ms < 1800) {
                Vec3 d = e.sunDisc(1.0F);                                     // le soleil d'ame aspire des flammeches
                for (int i = 0; i < 2; i++) {
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.2 + r.nextDouble();
                    double x = d.x + Math.cos(ang) * k, y = d.y + (r.nextDouble() - 0.5) * 1.2, z = d.z + Math.sin(ang) * k;
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), x, y, z, (d.x - x) * 0.08, (d.y - y) * 0.08, (d.z - z) * 0.08);
                }
                if (a == PharaosAnims.REVEIL)                                 // le sable se souleve autour de lui
                    for (int i = 0; i < 2; i++) {
                        double ang = r.nextDouble() * Math.PI * 2, k = 2 + r.nextDouble() * 4;
                        level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + Math.cos(ang) * k, e.getY() + 0.1, e.getZ() + Math.sin(ang) * k,
                                0, 0.08, 0);
                    }
            } else if (a == PharaosAnims.TOURBILLON && ms > 400 && ms < 1250) {
                for (int i = 0; i < 3; i++) {                                 // sable arrache par la toupie
                    double ang = r.nextDouble() * Math.PI * 2, k = 1.0 + r.nextDouble() * 2.5;
                    level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + Math.cos(ang) * k, e.getY() + 0.2 + r.nextDouble(), e.getZ() + Math.sin(ang) * k,
                            -Math.sin(ang) * 0.25, 0.04, Math.cos(ang) * 0.25);
                }
            }
        }
        if (!e.isAlive()) return;
        if (r.nextInt(6) == 0) {                                            // braises d'ame du disque et du coeur
            Vec3 d = r.nextBoolean() ? e.sunDisc(1.0F) : e.heart(1.0F);
            level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), d.x + (r.nextDouble() - 0.5) * 0.6, d.y + (r.nextDouble() - 0.5) * 0.6,
                    d.z + (r.nextDouble() - 0.5) * 0.6, 0, 0.02, 0);
        }
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.003 && e.onGround() && r.nextInt(3) == 0)
            level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5), e.getY() + 0.05, e.getZ() + (r.nextDouble() - 0.5), 0, 0.01, 0);
    }

    static void pharaosDeath(PharaosEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime > 10) {                                             // le roi retombe en poussiere, l'ame s'echappe
            for (int i = 0; i < 2; i++)
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), e.getX() + (r.nextDouble() - 0.5) * 1.6, e.getY() + r.nextDouble() * 1.5,
                        e.getZ() + (r.nextDouble() - 0.5) * 1.6, 0, 0.02, 0);
            if (r.nextInt(2) == 0) {
                Vec3 c = e.heart(1.0F);
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), c.x + (r.nextDouble() - 0.5), c.y - 0.8, c.z + (r.nextDouble() - 0.5), 0, 0.08, 0);
            }
        }
        if (e.deathTime == 30)
            for (int i = 0; i < 16; i++)
                level.addParticle(DesertFamilyRegistry.BONE_CHIP.get(), e.getX() + (r.nextDouble() - 0.5) * 1.5, e.getY() + 0.5, e.getZ() + (r.nextDouble() - 0.5) * 1.5,
                        (r.nextDouble() - 0.5) * 0.2, 0.15, (r.nextDouble() - 0.5) * 0.2);
    }

    // ---------------------------------------------------------------------------------------------- projectiles

    static void shotTick(BoneShotEntity s) {
        RandomSource r = s.getRandom();
        if (s.kind() == BoneShotEntity.SKULL) {
            for (int i = 0; i < 2; i++)
                s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX() + (r.nextDouble() - 0.5) * 0.3, s.getY() + (r.nextDouble() - 0.5) * 0.3,
                        s.getZ() + (r.nextDouble() - 0.5) * 0.3, 0, 0.02, 0);
        } else if (s.kind() == BoneShotEntity.JAR) {
            s.level().addParticle(DesertFamilyRegistry.CURSE_DUST.get(), s.getX(), s.getY(), s.getZ(), 0, 0.0, 0);
        } else if (s.kind() == BoneShotEntity.BANDAGE) {
            if (r.nextInt(2) == 0) s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
        } else if (s.kind() == BoneShotEntity.FEATHER) {
            if (r.nextInt(2) == 0) s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
        } else if (s.kind() == BoneShotEntity.VENOM) {
            s.level().addParticle(DesertFamilyRegistry.VENOM_DROP.get(), s.getX() + (r.nextDouble() - 0.5) * 0.2, s.getY() - 0.1, s.getZ() + (r.nextDouble() - 0.5) * 0.2,
                    0, -0.02, 0);
            if (r.nextInt(2) == 0)
                s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX(), s.getY(), s.getZ(), 0, 0.01, 0);
        } else if (s.kind() == BoneShotEntity.SOUL_ARROW) {
            for (int i = 0; i < 2; i++)
                s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX() + (r.nextDouble() - 0.5) * 0.2, s.getY() + (r.nextDouble() - 0.5) * 0.2,
                        s.getZ() + (r.nextDouble() - 0.5) * 0.2, 0, 0.01, 0);
        } else if (r.nextInt(3) == 0) {
            s.level().addParticle(DesertFamilyRegistry.SOUL_WISP.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- zones

    static void hazardTick(BoneHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        if (h.kind() == BoneHazardEntity.QUICKSAND) {
            if (h.tickCount > h.life() - 10) return;
            float rad = h.radius() * Math.min(1.0F, h.tickCount / 6.0F);
            for (int i = 0; i < 2; i++) {                                    // grains qui glissent vers le centre en tournant
                double ang = r.nextDouble() * Math.PI * 2, k = (0.4 + 0.6 * r.nextDouble()) * rad;
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.05, h.getZ() + Math.sin(ang) * k,
                        -Math.cos(ang) * 0.06 - Math.sin(ang) * 0.08, 0.0, -Math.sin(ang) * 0.06 + Math.cos(ang) * 0.08);
            }
            return;
        }
        if (h.kind() == BoneHazardEntity.SPIKE) {
            if (h.tickCount < BoneHazardEntity.SPIKE_DELAY && r.nextInt(2) == 0)   // le sol tremble et fume
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), h.getX() + (r.nextDouble() - 0.5) * h.radius(), h.getY() + 0.05,
                        h.getZ() + (r.nextDouble() - 0.5) * h.radius(), 0, 0.04, 0);
            return;
        }
        if (h.kind() == BoneHazardEntity.SUNRAY) {
            float rad = h.radius();
            if (h.tickCount < BoneHazardEntity.SUN_DELAY && r.nextInt(2) == 0) {   // l'ame tombe deja en pluie fine
                double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(a) * k, h.getY() + 4 + r.nextDouble() * 3, h.getZ() + Math.sin(a) * k,
                        0, -0.25, 0);
            } else if (h.tickCount >= BoneHazardEntity.SUN_DELAY && h.tickCount < BoneHazardEntity.SUN_DELAY + 8) {
                for (int i = 0; i < 3; i++) {
                    double a = r.nextDouble() * Math.PI * 2;
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(a) * rad, h.getY() + 0.1, h.getZ() + Math.sin(a) * rad,
                            Math.cos(a) * 0.1, 0.12, Math.sin(a) * 0.1);
                }
            }
            return;
        }
        if (h.kind() == BoneHazardEntity.CURSE) {
            if (h.tickCount > h.life() - 12) return;
            float rad = h.radius() * Math.min(1.0F, h.tickCount / 6.0F);
            if (r.nextInt(2) == 0) {
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(DesertFamilyRegistry.CURSE_DUST.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.2, h.getZ() + Math.sin(ang) * k, 0, 0.015, 0);
            }
            if (r.nextInt(6) == 0) {
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.3, h.getZ() + Math.sin(ang) * k, 0, 0.02, 0);
            }
            return;
        }
        if (h.kind() == BoneHazardEntity.RITUAL) {
            float rad = h.radius() * Math.min(1.0F, h.tickCount / 10.0F);
            int n = Math.abs(h.tickCount - BoneHazardEntity.RITUAL_FLARE) < 3 ? 6 : 1;
            for (int i = 0; i < n; i++) {
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(ang) * rad, h.getY() + 0.1, h.getZ() + Math.sin(ang) * rad,
                        0, n > 1 ? 0.15 : 0.04, 0);
            }
            return;
        }
        if (h.kind() == BoneHazardEntity.SANDSTORM) {
            if (h.tickCount > h.life() - 8) return;
            float rad = h.radius() * Math.min(1.0F, h.tickCount / (float) BoneHazardEntity.STORM_GROW);
            for (int i = 0; i < 4; i++) {                                    // sable qui tourbillonne en montant
                double ang = r.nextDouble() * Math.PI * 2, k = (0.3 + 0.7 * r.nextDouble()) * rad, y = r.nextDouble() * 2.5;
                double tx = -Math.sin(ang), tz = Math.cos(ang);
                level.addParticle(DesertFamilyRegistry.SAND_PUFF.get(), h.getX() + Math.cos(ang) * k, h.getY() + y, h.getZ() + Math.sin(ang) * k,
                        tx * 0.3 - Math.cos(ang) * 0.05, 0.05, tz * 0.3 - Math.sin(ang) * 0.05);
            }
            if (r.nextInt(3) == 0)
                level.addParticle(DesertFamilyRegistry.BONE_CHIP.get(), h.getX() + (r.nextDouble() - 0.5) * rad, h.getY() + 0.2, h.getZ() + (r.nextDouble() - 0.5) * rad,
                        0, 0.1, 0);
            return;
        }
        if (h.kind() == BoneHazardEntity.VENOM_POOL) {
            if (h.tickCount > h.life() - 12) return;
            float rad = h.radius() * Math.min(1.0F, h.tickCount / 4.0F);
            if (r.nextInt(2) == 0) {                                         // bulles qui gonflent et eclatent
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad * 0.85;
                level.addParticle(DesertFamilyRegistry.VENOM_BUBBLE.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.06, h.getZ() + Math.sin(ang) * k, 0, 0.0, 0);
            }
            if (r.nextInt(5) == 0) {                                         // vapeurs d'ame
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.1, h.getZ() + Math.sin(ang) * k, 0, 0.02, 0);
            }
            return;
        }
        if (h.kind() == BoneHazardEntity.ARROW_RAIN) {
            float rad = h.radius();
            if (h.tickCount < BoneHazardEntity.RAIN_DELAY && r.nextInt(2) == 0) {   // etincelles d'ame sur le cercle annonce
                double a = r.nextDouble() * Math.PI * 2;
                level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(a) * rad, h.getY() + 0.05, h.getZ() + Math.sin(a) * rad, 0, 0.03, 0);
            } else if (h.tickCount >= BoneHazardEntity.RAIN_DELAY && h.tickCount < BoneHazardEntity.RAIN_HIT + 3) {
                for (int i = 0; i < 2; i++) {                                        // traits d'ame qui tombent
                    double a = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                    level.addParticle(DesertFamilyRegistry.SOUL_WISP.get(), h.getX() + Math.cos(a) * k, h.getY() + 3 + r.nextDouble() * 3,
                            h.getZ() + Math.sin(a) * k, 0, -0.6, 0);
                }
            }
            return;
        }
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
