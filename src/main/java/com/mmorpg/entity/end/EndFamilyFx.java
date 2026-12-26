package com.mmorpg.entity.end;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Effets de particules de la famille de l'End calcules chez le client (aucun trafic reseau).
 * N'utilise que {@link Level#addParticle}, disponible des deux cotes.
 */
public final class EndFamilyFx {
    private EndFamilyFx() {
    }

    private static double s(RandomSource r, double k) {
        return (r.nextDouble() - 0.5) * k;
    }

    // ---------------------------------------------------------------------------------------------- Dracith

    static void dracithTick(DracithEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        if (a == DracithAnims.SOUFFLE) {
            float ms = e.animMillis(a);
            Vec3 m = e.mouth(1.0F);
            if (ms < 720) {                                   // le neant monte dans la gorge : flammeches aspirees vers la gueule
                for (int i = 0; i < 2; i++) {
                    Vec3 from = m.add(s(r, 2.4), s(r, 1.6), s(r, 2.4));
                    Vec3 v = m.subtract(from).scale(0.14);
                    level.addParticle(EndFamilyRegistry.VOID_WISP.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                }
                if (ms > 350 && r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), m.x + s(r, 0.3), m.y + s(r, 0.3), m.z + s(r, 0.3), 0, 0, 0);
            } else if (ms < 1420) {                           // le jet : flammes de neant qui roulent le long du cone
                Vec3 dir = e.breathDir(1.0F);
                for (int i = 0; i < 9; i++) {
                    double sp = 0.35 + r.nextDouble() * 0.38;
                    Vec3 v = dir.add(s(r, 0.35), s(r, 0.25), s(r, 0.35)).normalize().scale(sp);
                    level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), m.x, m.y, m.z, v.x, v.y, v.z);
                }
                if (r.nextInt(2) == 0) {
                    Vec3 v = dir.scale(0.5);
                    level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), m.x, m.y, m.z, v.x + s(r, 0.2), v.y + s(r, 0.2), v.z + s(r, 0.2));
                }
            }
        } else if (a == DracithAnims.BOULE) {
            float ms = e.animMillis(a);
            Vec3 m = e.mouth(1.0F);
            if (ms > 150 && ms < 680) {                       // la boule se forme dans la gueule
                Vec3 from = m.add(s(r, 1.4), s(r, 1.0), s(r, 1.4));
                Vec3 v = m.subtract(from).scale(0.18);
                level.addParticle(EndFamilyRegistry.VOID_WISP.get(), from.x, from.y, from.z, v.x, v.y, v.z);
                if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), m.x, m.y, m.z, s(r, 0.02), 0.01, s(r, 0.02));
            }
        } else if (a == DracithAnims.RUEE) {
            float ms = e.animMillis(a);
            if (ms > 430 && ms < 980) {                       // vrille : sillage de neant et d'etoiles
                for (int i = 0; i < 3; i++)
                    level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 0.7), e.getY() + 0.45 + s(r, 0.5), e.getZ() + s(r, 0.7), 0, 0.01, 0);
                level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + s(r, 1.4), e.getY() + 0.5 + s(r, 0.6), e.getZ() + s(r, 1.4), 0, 0, 0);
            }
        }
        if (!e.isAlive()) return;
        if (r.nextInt(e.alert() ? 4 : 9) == 0) {              // fumerolles de neant aux naseaux
            Vec3 m = e.mouth(1.0F);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), m.x + s(r, 0.15), m.y + 0.05, m.z + s(r, 0.15), 0, 0.02, 0);
        }
        if (r.nextInt(6) == 0)                                // poussiere d'etoiles qui tombe des ailes
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + s(r, 2.0), e.getY() + 0.55, e.getZ() + s(r, 1.0), 0, -0.02, 0);
    }

    static void dracithDeath(DracithEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {           // le neant s'echappe du coeur
            Vec3 c = e.core(1.0F);
            e.level().addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.5), c.y - 0.3, c.z + s(r, 0.5), 0, 0.06, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Necrith

    static void necrithTick(NecrithEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        if (a == NecrithAnims.RAFALE && ms > 200 && ms < 1400) {          // le cristal se charge, puis crache les orbes
            Vec3 t = e.staffTip(1.0F, ms > 700);
            Vec3 from = t.add(s(r, 1.2), s(r, 1.2), s(r, 1.2));
            Vec3 v = t.subtract(from).scale(0.16);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), from.x, from.y, from.z, v.x, v.y, v.z);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), t.x + s(r, 0.25), t.y + s(r, 0.25), t.z + s(r, 0.25), 0, 0, 0);
        } else if (a == NecrithAnims.FAILLE && ms < 1000) {               // baton leve : le neant tourne autour du cristal
            Vec3 t = e.staffTip(1.0F, false).add(0, 0.5, 0);
            double ang = ms * 0.012 + r.nextDouble() * 0.6;
            for (int i = 0; i < 2; i++) {
                double k = ang + i * Math.PI;
                level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), t.x + Math.cos(k) * 0.55, t.y + s(r, 0.2), t.z + Math.sin(k) * 0.55, 0, 0.01, 0);
            }
        } else if (a == NecrithAnims.CLIGNEMENT && ms > 150 && ms < 600) { // le corps s'effiloche en flammeches
            for (int i = 0; i < 3; i++)
                level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 0.8), e.getY() + r.nextDouble() * 2.0, e.getZ() + s(r, 0.8), s(r, 0.08), 0.05, s(r, 0.08));
        }
        if (!e.isAlive()) return;
        if (r.nextInt(3) == 0)                                              // robe : le neant traine sous elle (il flotte)
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 0.7), e.getY() + 0.1, e.getZ() + s(r, 0.7), 0, 0.012, 0);
        if (r.nextInt(5) == 0) {                                            // lueur du cristal et du coeur
            Vec3 t = e.staffTip(1.0F, false);
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), t.x + s(r, 0.2), t.y + s(r, 0.2), t.z + s(r, 0.2), 0, 0.01, 0);
        }
        if (r.nextInt(8) == 0) {
            Vec3 c = e.core(1.0F);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.2), c.y, c.z + s(r, 0.2), 0, 0.02, 0);
        }
    }

    static void necrithDeath(NecrithEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 4) {                                              // la robe retombe vide, le neant s'echappe
            Vec3 c = e.core(1.0F);
            e.level().addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.6), e.getY() + 0.2 + r.nextDouble() * 0.8, c.z + s(r, 0.6), 0, 0.07, 0);
            if (r.nextInt(2) == 0) e.level().addParticle(EndFamilyRegistry.STAR_SPARK.get(), c.x + s(r, 0.8), c.y + s(r, 0.8), c.z + s(r, 0.8), 0, 0.03, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Golith

    static void golithTick(GolithEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        if (a == GolithAnims.POINGS && ms > 250 && ms < 700) {             // poings leves : le coeur se charge, gravier qui tombe
            Vec3 c = e.core(1.0F);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.6), c.y + s(r, 0.6), c.z + s(r, 0.6), 0, 0.02, 0);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.END_DUST.get(), e.getX() + s(r, 1.2), e.getY() + 3.0, e.getZ() + s(r, 1.2), 0, -0.04, 0);
        } else if (a == GolithAnims.PICS && ms > 300 && ms < 950) {        // poing arme : neant qui monte le long du bras
            Vec3 p = e.punch(1.0F).add(0, 1.4 - (ms - 300) / 650.0 * 1.2, 0);
            level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), p.x + s(r, 0.4), p.y + s(r, 0.4), p.z + s(r, 0.4), 0, 0.01, 0);
        } else if (a == GolithAnims.ROCHER && ms > 450 && ms < 1150) {     // le rocher arrache perd de la terre
            Vec3 h = ms < 900 ? e.position().add(e.forward(1.0F).scale(1.1)).add(0, 0.4 + (ms - 450) / 450.0 * 2.6, 0) : e.rockHold(1.0F);
            level.addParticle(EndFamilyRegistry.END_DUST.get(), h.x + s(r, 0.7), h.y - 0.4, h.z + s(r, 0.7), 0, -0.05, 0);
            if (r.nextInt(3) == 0) level.addParticle(EndFamilyRegistry.OBSIDIAN_CHIP.get(), h.x + s(r, 0.5), h.y - 0.5, h.z + s(r, 0.5), 0, -0.05, 0);
        }
        if (!e.isAlive()) return;
        if (r.nextInt(6) == 0) {                                            // lueur du coeur a travers la grille
            Vec3 c = e.core(1.0F).add(e.forward(1.0F).scale(0.3));
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.3), c.y + s(r, 0.3), c.z + s(r, 0.3), 0, 0.02, 0);
        }
        if (r.nextInt(10) == 0)                                             // cristaux du dos
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + s(r, 1.4), e.getY() + 2.4 + r.nextDouble() * 0.6, e.getZ() + s(r, 1.4), 0, 0.01, 0);
        if (e.getDeltaMovement().horizontalDistanceSqr() > 0.001 && r.nextInt(3) == 0)
            level.addParticle(EndFamilyRegistry.END_DUST.get(), e.getX() + s(r, 1.2), e.getY() + 0.1, e.getZ() + s(r, 1.2), 0, 0.01, 0);
    }

    static void golithDeath(GolithEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0) {
            Vec3 c = e.core(1.0F);
            e.level().addParticle(EndFamilyRegistry.END_DUST.get(), e.getX() + s(r, 1.6), e.getY() + r.nextDouble() * 1.4, e.getZ() + s(r, 1.6), 0, 0.02, 0);
            e.level().addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.6), e.getY() + 0.4, c.z + s(r, 0.6), 0, 0.06, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- Javelith

    static void javelithTick(JavelithEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        if (a == JavelithAnims.JAVELOT && ms > 300 && ms < 800) {          // le javelot se charge au-dessus de l'epaule
            Vec3 h = e.throwHand(1.0F).add(0, 0.3, 0);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), h.x + s(r, 0.5), h.y + s(r, 0.5), h.z + s(r, 0.5), 0, 0.02, 0);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.x + s(r, 0.3), h.y + s(r, 0.3), h.z + s(r, 0.3), 0, 0, 0);
        } else if (a == JavelithAnims.EVENTAIL && ms > 250 && ms < 900) {   // les eclats se forment entre les bras croises
            Vec3 c = e.chest(1.0F);
            Vec3 from = c.add(s(r, 1.4), s(r, 1.0), s(r, 1.4));
            Vec3 v = c.subtract(from).scale(0.18);
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), from.x, from.y, from.z, v.x, v.y, v.z);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.3), c.y + s(r, 0.3), c.z + s(r, 0.3), 0, 0.01, 0);
        } else if (a == JavelithAnims.BALISE && ms > 1100 && ms < 1400) {   // il s'evapore
            for (int i = 0; i < 3; i++)
                level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 0.7), e.getY() + r.nextDouble() * 2.0, e.getZ() + s(r, 0.7), 0, 0.06, 0);
        }
        if (!e.isAlive()) return;
        if (r.nextInt(7) == 0) {                                            // fente du heaume et gemme de poitrine
            Vec3 c = e.chest(1.0F);
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), c.x + s(r, 0.2), c.y + 0.6, c.z + s(r, 0.2), 0, 0.02, 0);
        }
    }

    static void javelithDeath(JavelithEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0)
            e.level().addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 1.0), e.getY() + 0.3 + r.nextDouble() * 0.5, e.getZ() + s(r, 1.0), 0, 0.05, 0);
    }

    // ---------------------------------------------------------------------------------------------- Fendith

    static void fendithTick(FendithEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        if (a == FendithAnims.ESTOC && ms > 350 && ms < 560) {               // il s'evanouit en flammeches
            for (int i = 0; i < 3; i++)
                level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 0.7), e.getY() + r.nextDouble() * 1.8, e.getZ() + s(r, 0.7), 0, 0.05, 0);
        } else if (a == FendithAnims.ESTOC && ms > 600 && ms < 900) {        // la lame se charge le long du flanc
            Vec3 t = e.position().add(e.forward(1.0F).scale(-0.4)).add(0, 1.0, 0);
            level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), t.x + s(r, 0.3), t.y + s(r, 0.3), t.z + s(r, 0.3), 0, 0.01, 0);
        } else if (a == FendithAnims.TOURBILLON && ms > 800 && ms < 1400) {  // etincelles arrachees au bout des lames
            double ang = r.nextDouble() * Math.PI * 2;
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + Math.cos(ang) * 1.6, e.getY() + 1.1, e.getZ() + Math.sin(ang) * 1.6,
                    -Math.sin(ang) * 0.2, 0.02, Math.cos(ang) * 0.2);
        }
        if (!e.isAlive()) return;
        if (r.nextInt(6) == 0)                                              // fil des lames
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 1.2), e.getY() + 0.7 + s(r, 0.4), e.getZ() + s(r, 1.2), 0, 0.015, 0);
    }

    static void fendithDeath(FendithEntity e) {
        RandomSource r = e.getRandom();
        if (e.deathTime > 6 && r.nextInt(2) == 0)
            e.level().addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 1.0), e.getY() + 0.3 + r.nextDouble() * 0.5, e.getZ() + s(r, 1.0), 0, 0.05, 0);
    }

    // ---------------------------------------------------------------------------------------------- Nihilarque (boss)

    static void nihilarqueTick(NihilarqueEntity e) {
        Level level = e.level();
        RandomSource r = e.getRandom();
        int a = e.clientAttack();
        float ms = a >= 0 ? e.animMillis(a) : 0;
        Vec3 h = e.heart(1.0F);
        int mode = e.mode();
        for (int i = 0; i < 2; i++) {                                       // le tourbillon de neant aspire la brume
            double ang = r.nextDouble() * Math.PI * 2, d = 1.0 + r.nextDouble() * 1.5;
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + Math.cos(ang) * d, e.getY() + 0.2 + r.nextDouble() * 1.5, e.getZ() + Math.sin(ang) * d,
                    -Math.sin(ang) * 0.08 - Math.cos(ang) * 0.03, 0.03, Math.cos(ang) * 0.08 - Math.sin(ang) * 0.03);
        }
        if (r.nextInt(3) == 0) {                                            // couronne et halo qui fument d'etoiles
            Vec3 c = e.crown(1.0F);
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), c.x + s(r, 1.2), c.y, c.z + s(r, 1.2), 0, 0.05, 0);
            Vec3 o = e.halo(1.0F);
            double ang = r.nextDouble() * Math.PI * 2;
            level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), o.x + Math.cos(ang) * 2.9, o.y + Math.sin(ang) * 2.9, o.z, 0, 0.01, 0);
        }
        if (e.finalForm() && r.nextInt(2) == 0)                            // derniere forme : poussiere d'etoiles qui tombe des ailes
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + s(r, 6.0), e.getY() + 5 + r.nextDouble() * 4, e.getZ() + s(r, 6.0), 0, -0.04, 0);
        if (mode == NihilarqueEntity.AEGIS) {                               // l'egide : sphere de neant qui tourne autour de lui
            for (int i = 0; i < 4; i++) {
                double th = r.nextDouble() * Math.PI * 2, ph = Math.acos(2 * r.nextDouble() - 1), R = 6.2;
                double px = e.getX() + R * Math.sin(ph) * Math.cos(th), py = e.getY() + 4.5 + R * Math.cos(ph), pz = e.getZ() + R * Math.sin(ph) * Math.sin(th);
                level.addParticle(i == 0 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.VOID_WISP.get(), px, py, pz,
                        -Math.sin(th) * 0.05, 0, Math.cos(th) * 0.05);
            }
        } else if (mode == NihilarqueEntity.COLLAPSE) {                     // le coeur a nu : il bat, aspire la lumiere, appelle les coups
            double pulse = (e.tickCount % 20) / 20.0;
            for (int i = 0; i < 3; i++) {
                double ang = r.nextDouble() * Math.PI * 2, d = 0.8 + r.nextDouble() * 1.6;
                double px = h.x + Math.cos(ang) * d, py = h.y + s(r, 1.6), pz = h.z + Math.sin(ang) * d;
                level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), px, py, pz, (h.x - px) * 0.15, (h.y - py) * 0.15, (h.z - pz) * 0.15);
            }
            if (pulse < 0.1) for (int i = 0; i < 10; i++)
                level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.x, h.y, h.z, s(r, 0.5), s(r, 0.5), s(r, 0.5));
            for (int k = 0; k < 2; k++) {                                   // anneau de visee autour du coeur
                double ang = (e.tickCount * 0.25 + k * Math.PI);
                level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.x + Math.cos(ang) * 1.1, h.y + Math.sin(ang) * 1.1, h.z, 0, 0, 0);
            }
        }
        if (a == NihilarqueAnims.ORBES && ms < 900) {                       // deux orbes se forment dans les mains basses
            for (int side = -1; side <= 1; side += 2) {
                Vec3 o = e.lowHand(1.0F, side);
                double dx = s(r, 1.6), dy = s(r, 1.6), dz = s(r, 1.6);
                level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), o.x + dx, o.y + dy, o.z + dz, -dx * 0.12, -dy * 0.12, -dz * 0.12);
            }
        } else if (a == NihilarqueAnims.FAILLES && ms > 300 && ms < 1000) { // fils de neant entre les mains levees
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), h.x + s(r, 2.4), h.y + 2.0 + r.nextDouble() * 2, h.z + s(r, 2.4), 0, 0.08, 0);
        } else if (a == NihilarqueAnims.SINGULARITE && ms > 400 && ms < 2200) { // tout converge vers le coeur
            for (int i = 0; i < 6; i++) {
                double ang = r.nextDouble() * Math.PI * 2, d = 4 + r.nextDouble() * 8;
                double px = h.x + Math.cos(ang) * d, py = e.getY() + 0.3 + r.nextDouble() * 6, pz = h.z + Math.sin(ang) * d;
                level.addParticle(i == 0 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.VOID_FLAME.get(), px, py, pz,
                        (h.x - px) * 0.12, (h.y - py) * 0.12, (h.z - pz) * 0.12);
            }
        } else if (a == NihilarqueAnims.RAYON && ms < 1000) {               // le troisieme oeil se charge
            Vec3 o = e.eye(1.0F);
            for (int i = 0; i < 2; i++) {
                double dx = s(r, 2.0), dy = s(r, 2.0), dz = s(r, 2.0);
                level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), o.x + dx, o.y + dy, o.z + dz, -dx * 0.15, -dy * 0.15, -dz * 0.15);
            }
        } else if (a == NihilarqueAnims.METEORES && ms > 600 && ms < 1500) { // le halo s'embrase, des etoiles montent au ciel
            Vec3 o = e.halo(1.0F);
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), o.x + s(r, 6), o.y + s(r, 6), o.z + s(r, 2), 0, 0.5, 0);
        } else if ((a == NihilarqueAnims.ULTIME && ms < 2600) || (a == NihilarqueAnims.TRANSFORMATION && ms < 2400)) {
            for (int i = 0; i < 5; i++) {                                   // l'arene entiere se vide vers lui
                double ang = r.nextDouble() * Math.PI * 2, d = 6 + r.nextDouble() * 12;
                double px = e.getX() + Math.cos(ang) * d, py = e.getY() + 0.3 + r.nextDouble() * 2, pz = e.getZ() + Math.sin(ang) * d;
                Vec3 to = a == NihilarqueAnims.ULTIME ? e.crown(1.0F).add(0, 2, 0) : h;
                level.addParticle(i < 2 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.VOID_FLAME.get(), px, py, pz,
                        (to.x - px) * 0.06, (to.y - py) * 0.06, (to.z - pz) * 0.06);
            }
        } else if (a == NihilarqueAnims.APPEL && ms > 1300 && ms < 1800) {
            Vec3 c = e.crown(1.0F);
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), c.x + s(r, 1.0), c.y + 0.5, c.z + s(r, 1.0), s(r, 0.1), 0.4, s(r, 0.1));
        }
    }

    static void nihilarqueDeath(NihilarqueEntity e) {
        RandomSource r = e.getRandom();
        Level level = e.level();
        if (e.deathTime == 10) {                                            // la couronne vole en eclats
            Vec3 c = e.crown(1.0F);
            for (int i = 0; i < 40; i++)
                level.addParticle(EndFamilyRegistry.OBSIDIAN_CHIP.get(), c.x, c.y, c.z, s(r, 0.8), 0.2 + r.nextDouble() * 0.4, s(r, 0.8));
        }
        if (e.deathTime > 20 && e.deathTime < 45) {                         // le coeur se vide
            Vec3 h = e.heart(1.0F);
            for (int i = 0; i < 3; i++) level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), h.x, h.y, h.z, s(r, 0.6), s(r, 0.6), s(r, 0.6));
        }
        for (int i = 0; i < 2; i++)
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), e.getX() + s(r, 4.0), e.getY() + 0.3 + r.nextDouble() * 4, e.getZ() + s(r, 4.0), 0, 0.08, 0);
        if (e.deathTime > 30)
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), e.getX() + s(r, 4.0), e.getY() + 0.2, e.getZ() + s(r, 4.0), 0, 0.2, 0);
    }

    static void weakPointTick(NihilarqueWeakPoint w) {
        Level level = w.level();
        RandomSource r = w.getRandom();
        if (w.kind() == NihilarqueWeakPoint.HEART) return;                   // le coeur : effets portes par le boss
        if (w.broken()) return;
        float f = w.damageFraction();
        if (r.nextInt(2) == 0)
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), w.getX() + s(r, 1.2), w.getY() + 0.4, w.getZ() + s(r, 1.2), 0, 0.05, 0);
        if (r.nextFloat() < 0.2F + f)
            level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), w.getX() + s(r, 0.8), w.getY() + 1.4 + r.nextDouble() * 2.2, w.getZ() + s(r, 0.8), 0, 0.02, 0);
        if (f > 0.5F && r.nextInt(3) == 0)                                  // fissure : il crache des eclats
            level.addParticle(EndFamilyRegistry.OBSIDIAN_CHIP.get(), w.getX(), w.getY() + 2.0, w.getZ(), s(r, 0.2), 0.1, s(r, 0.2));
    }

    // ---------------------------------------------------------------------------------------------- tirs

    static void shotTick(EndShotEntity s) {
        RandomSource r = s.getRandom();
        Level level = s.level();
        if (s.kind() == EndShotEntity.ORB) {
            level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), s.getX() + s(r, 0.15), s.getY() + s(r, 0.15), s.getZ() + s(r, 0.15), 0, 0.005, 0);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), s.getX() + s(r, 0.5), s.getY() + s(r, 0.5), s.getZ() + s(r, 0.5), 0, 0, 0);
        } else if (s.kind() == EndShotEntity.BOULDER) {
            level.addParticle(EndFamilyRegistry.END_DUST.get(), s.getX() + s(r, 0.5), s.getY() + s(r, 0.5), s.getZ() + s(r, 0.5), 0, -0.02, 0);
            if (r.nextInt(3) == 0) level.addParticle(EndFamilyRegistry.OBSIDIAN_CHIP.get(), s.getX(), s.getY() - 0.3, s.getZ(), s(r, 0.05), -0.05, s(r, 0.05));
        } else if (s.kind() == EndShotEntity.JAVELIN || s.kind() == EndShotEntity.BEACON) {
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), s.getX() + s(r, 0.1), s.getY() + s(r, 0.1), s.getZ() + s(r, 0.1), 0, 0.005, 0);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), s.getX() + s(r, 0.2), s.getY() + s(r, 0.2), s.getZ() + s(r, 0.2), 0, 0, 0);
        } else if (s.kind() == EndShotEntity.SHARD) {
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), s.getX(), s.getY(), s.getZ(), 0, 0, 0);
        } else if (s.kind() == EndShotEntity.SEEKER) {
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), s.getX() + s(r, 0.1), s.getY() + s(r, 0.1), s.getZ() + s(r, 0.1), 0, 0.01, 0);
            if (r.nextInt(3) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), s.getX() + s(r, 0.3), s.getY() + s(r, 0.3), s.getZ() + s(r, 0.3), 0, 0, 0);
        }
    }

    // ---------------------------------------------------------------------------------------------- zones

    static void hazardTick(EndHazardEntity h) {
        Level level = h.level();
        RandomSource r = h.getRandom();
        if (h.kind() == EndHazardEntity.VOID_POOL) {
            if (h.tickCount > h.life() - 12) return;
            float rad = h.radius() * Math.min(1.0F, h.tickCount / 5.0F);
            double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.1, h.getZ() + Math.sin(ang) * k, 0, 0.03, 0);
            if (r.nextInt(3) == 0) {
                ang = r.nextDouble() * Math.PI * 2;
                k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.15 + r.nextDouble() * 0.6,
                        h.getZ() + Math.sin(ang) * k, 0, 0.01, 0);
            }
            if (r.nextInt(5) == 0) {
                ang = r.nextDouble() * Math.PI * 2;
                k = Math.sqrt(r.nextDouble()) * rad * 0.7;
                level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.15, h.getZ() + Math.sin(ang) * k,
                        Mth.cos((float) ang) * 0.01, 0.01, Mth.sin((float) ang) * 0.01);
            }
        } else if (h.kind() == EndHazardEntity.RIFT) {
            float rad = h.radius();
            if (h.tickCount < EndHazardEntity.RIFT_DELAY) {                 // runes : flammeches qui courent sur le cercle
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(EndFamilyRegistry.VOID_WISP.get(), h.getX() + Math.cos(ang) * rad, h.getY() + 0.05, h.getZ() + Math.sin(ang) * rad, 0, 0.02, 0);
                if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.getX() + s(r, rad), h.getY() + 0.1, h.getZ() + s(r, rad), 0, 0.03, 0);
            } else if (h.tickCount < EndHazardEntity.RIFT_DELAY + 14) {     // pointes dehors : neant qui fuse
                double ang = r.nextDouble() * Math.PI * 2, k = Math.sqrt(r.nextDouble()) * rad;
                level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), h.getX() + Math.cos(ang) * k, h.getY() + 0.3, h.getZ() + Math.sin(ang) * k, 0, 0.06, 0);
            }
        } else if (h.kind() == EndHazardEntity.SHOCK && h.tickCount <= EndHazardEntity.SHOCK_TICKS + 2) {
            float rad = h.radius() * Math.min(1.0F, h.tickCount / (float) EndHazardEntity.SHOCK_TICKS);
            for (int i = 0; i < 10; i++) {
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(i % 4 == 0 ? EndFamilyRegistry.OBSIDIAN_CHIP.get() : EndFamilyRegistry.END_DUST.get(),
                        h.getX() + Math.cos(ang) * rad, h.getY() + 0.15, h.getZ() + Math.sin(ang) * rad, Math.cos(ang) * 0.08, 0.06, Math.sin(ang) * 0.08);
            }
        } else if (h.kind() == EndHazardEntity.SPIKE_LINE && h.tickCount <= EndHazardEntity.LINE_COUNT) {
            Vec3 p = h.linePoint(h.tickCount - 1);                          // chaque pointe qui jaillit souleve la pierre
            for (int i = 0; i < 4; i++)
                level.addParticle(EndFamilyRegistry.END_DUST.get(), p.x + s(r, 0.8), p.y + 0.1, p.z + s(r, 0.8), s(r, 0.06), 0.05, s(r, 0.06));
            level.addParticle(EndFamilyRegistry.OBSIDIAN_CHIP.get(), p.x, p.y + 0.3, p.z, s(r, 0.15), 0.2, s(r, 0.15));
            level.addParticle(EndFamilyRegistry.VOID_FLAME.get(), p.x, p.y + 0.4, p.z, 0, 0.05, 0);
        } else if (h.kind() == EndHazardEntity.SINGULARITY) {
            for (int i = 0; i < 6; i++) {
                double ang = r.nextDouble() * Math.PI * 2, k = 1.0 + r.nextDouble() * h.radius();
                double px = h.getX() + Math.cos(ang) * k, pz = h.getZ() + Math.sin(ang) * k;
                level.addParticle(i == 0 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.END_DUST.get(), px, h.getY() + 0.15 + r.nextDouble() * 0.6, pz,
                        (h.getX() - px) * 0.08 - Math.sin(ang) * 0.12, 0.01, (h.getZ() - pz) * 0.08 + Math.cos(ang) * 0.12);
            }
        } else if (h.kind() == EndHazardEntity.VORTEX && h.tickCount < EndHazardEntity.VORTEX_TICKS) {
            for (int i = 0; i < 5; i++) {
                double ang = r.nextDouble() * Math.PI * 2, k = 0.4 + r.nextDouble() * h.radius();
                level.addParticle(i == 0 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.VOID_WISP.get(), h.getX() + Math.cos(ang) * k,
                        h.getY() + 0.2 + r.nextDouble() * 1.4, h.getZ() + Math.sin(ang) * k, -Math.sin(ang) * 0.15, 0.02, Math.cos(ang) * 0.15);
            }
        } else if (h.kind() == EndHazardEntity.BEACON && h.tickCount < h.life() - 6) {
            double ang = r.nextDouble() * Math.PI * 2;
            level.addParticle(EndFamilyRegistry.VOID_WISP.get(), h.getX() + Math.cos(ang) * h.radius(), h.getY() + 0.05, h.getZ() + Math.sin(ang) * h.radius(), 0, 0.03, 0);
            if (r.nextInt(2) == 0) level.addParticle(EndFamilyRegistry.STAR_SPARK.get(), h.getX() + s(r, 0.3), h.getY() + 0.3 + r.nextDouble() * 1.4, h.getZ() + s(r, 0.3), 0, 0.04, 0);
        } else if (h.kind() == EndHazardEntity.NOVA && h.tickCount <= EndHazardEntity.NOVA_TICKS) {
            float rad = h.radius() * h.tickCount / EndHazardEntity.NOVA_TICKS;
            for (int i = 0; i < 8; i++) {
                double ang = r.nextDouble() * Math.PI * 2;
                level.addParticle(i % 3 == 0 ? EndFamilyRegistry.STAR_SPARK.get() : EndFamilyRegistry.VOID_FLAME.get(),
                        h.getX() + Math.cos(ang) * rad, h.getY() + 0.2 + r.nextDouble() * 0.4, h.getZ() + Math.sin(ang) * rad,
                        Math.cos(ang) * 0.05, 0.01, Math.sin(ang) * 0.05);
            }
        }
    }
}
