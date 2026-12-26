package com.mmorpg.client;

import com.mmorpg.client.anim.BodyAnims;
import com.mmorpg.client.fx.CastAnimations;
import com.mmorpg.entity.dummy.TrainingDummyEntity;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.skill.SkillAnims;
import com.mmorpg.skill.SkillExecutor;
import com.mmorpg.skill.Skills;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

/**
 * Vitrine des animations du joueur (-Pshowcase=animations) : sur une dalle dans le ciel, jeu fige (/tick freeze) puis
 * avance tick par tick (/tick step 1) avec une capture par tick : marche, course, saut, coups de base de chaque arme,
 * puis chaque competence des quatre classes (lancee sur le serveur pour avoir ses effets visuels).
 * Captures : showcase_anim_SSS_libelle_TT.png (SSS = segment, TT = tick dans le segment).
 */
public final class DevAnimShowcase {
    private record Seg(String label, int ticks, Runnable start, IntConsumer tick) {
    }

    private static final List<Seg> SEGS = new ArrayList<>();
    private static int tick, seg = -1, segTick, state, settle;
    /** Images prises jusqu'ici (le journal des sons s'en sert pour caler chaque son sur son image). */
    private static volatile int shots;
    private static volatile boolean active;

    /** Numero de la prochaine image si la vitrine tourne (premiere image = 0), sinon -1. */
    public static int frameIndex() {
        return active ? shots : -1;
    }
    private static long gt0;
    private static int bx, by, bz;
    private static final float VIEW_YAW = Float.parseFloat(System.getProperty("mmorpg.anim.yaw", "-50"));
    private static final String ONLY = System.getProperty("mmorpg.anim.only", "");
    /** Ticks ajoutes apres chaque competence (voir retomber fumee et debris, entendre la fin des sons). */
    private static final int TAIL = Integer.getInteger("mmorpg.anim.tail", 5);

    private DevAnimShowcase() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void onServerPlayer(Minecraft mc, java.util.function.Consumer<ServerPlayer> r) {
        var s = mc.getSingleplayerServer();
        if (s == null) return;
        String me = mc.player.getName().getString();
        s.execute(() -> {
            var pl = s.getPlayerList().getPlayerByName(me);
            if (pl != null) try {
                r.accept(pl);
            } catch (RuntimeException ex) {
                com.mmorpg.MMORPG.LOGGER.error("[ANIM] echec", ex);
            }
        });
    }

    private static void equip(Minecraft mc, String main, String off) {
        scmd(mc, "item replace entity @a weapon.mainhand with " + main);
        scmd(mc, "item replace entity @a weapon.offhand with " + off);
    }

    private static void center(Minecraft mc) {
        scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.1f %d %.1f 0 0", mc.level.dimension().identifier(), bx + 0.5, by, bz + 0.5));
    }

    private static void idle() {
        CastAnimations.Dev.reset();
        CastAnimations.Dev.walkSpeed = 0;
    }

    private static void build(Minecraft mc) {
        // ---------------------------------------------------------------- demarche (avec l'epee)
        SEGS.add(new Seg("equipe_guerrier", 4, () -> {
            equip(mc, "mmorpg:epee_recrue", "minecraft:air");
            center(mc);
        }, t -> idle()));
        SEGS.add(new Seg("repos", 12, null, t -> idle()));
        SEGS.add(new Seg("marche", 34, null, t -> {
            idle();
            CastAnimations.Dev.walkSpeed = Math.min(0.6f, t * 0.12f);
            CastAnimations.Dev.walkPos = t * 0.6f;
        }));
        SEGS.add(new Seg("course", 28, null, t -> {
            idle();
            CastAnimations.Dev.walkSpeed = 1.0f;
            CastAnimations.Dev.walkPos = t * 1.0f;
            CastAnimations.Dev.sprint = true;
        }));
        SEGS.add(new Seg("saut", 20, null, t -> {
            idle();
            float a = t < 2 ? 0 : t < 5 ? (t - 2) / 3f : t < 14 ? 1 : Math.max(0, 1 - (t - 14) / 3f);
            CastAnimations.Dev.air = a;
            CastAnimations.Dev.vy = t < 9 ? 0.3f : -0.3f;
        }));
        // ---------------------------------------------------------------- coups de base
        attacks(mc, "epee", "mmorpg:epee_recrue", "minecraft:air", BodyAnims.Weapon.SWORD, 3);
        attacks(mc, "hache", "minecraft:iron_axe", "minecraft:air", BodyAnims.Weapon.AXE, 2);
        // ---------------------------------------------------------------- competences
        skills(mc, "mmorpg:epee_recrue", "minecraft:air", "frappe_puissante", "cri_de_guerre", "tourbillon", "charge_brutale", "rage_sanguinaire",
                "fureur_divine", "frappe_fragilisante", "execution", "impact_vampirique", "second_souffle");
        attacks(mc, "baton", "mmorpg:baton_apprenti", "minecraft:air", BodyAnims.Weapon.STAFF, 2);
        skills(mc, "mmorpg:baton_apprenti", "minecraft:air", "boule_de_feu", "nova_de_givre", "eclair_en_chaine", "teleportation_arcanique",
                "bouclier_de_mana", "meteore_celeste", "lance_de_givre", "souffle_draconique", "implosion", "meditation");
        SEGS.add(new Seg("equipe_arc", 4, () -> equip(mc, "mmorpg:arc_chasseur", "minecraft:air"), t -> idle()));
        SEGS.add(new Seg("arc_bande", 26, null, t -> {
            idle();
            CastAnimations.Dev.bowDraw = t < 22 ? t : Float.NaN;
        }));
        skills(mc, "mmorpg:arc_chasseur", "minecraft:air", "chimere", "pluie_de_fleches", "saut_arriere", "fleche_explosive", "volee_de_fleches",
                "tempete_divine", "tir_entravant", "tir_de_recul", "esquive", "pas_leger");
        attacks(mc, "marteau", "mmorpg:masse_garde", "mmorpg:bouclier_paladin_2", BodyAnims.Weapon.HAMMER, 2);
        skills(mc, "mmorpg:masse_garde", "mmorpg:bouclier_paladin_2", "coup_de_bouclier", "provocation", "forteresse", "onde_de_choc",
                "aura_sacree", "rempart_du_titan", "crochet_du_gardien", "jugement", "garde_partagee", "souffle_du_gardien");
        if (ONLY.contains("vfx")) vfxGallery(mc);
        if (!ONLY.isEmpty()) {
            java.util.List<String> keep = java.util.Arrays.asList(ONLY.split(","));
            SEGS.removeIf(s -> !s.label.startsWith("equipe") && keep.stream().noneMatch(s.label::contains));
        }
    }

    private static void attacks(Minecraft mc, String name, String main, String off, BodyAnims.Weapon w, int count) {
        SEGS.add(new Seg("equipe_" + name, 4, () -> {
            equip(mc, main, off);
            center(mc);
        }, t -> idle()));
        int per = 8;
        SEGS.add(new Seg("coups_" + name, per * count + 3, null, t -> {
            idle();
            int i = t / per, k = t % per;
            if (i < count && k <= 6) {
                CastAnimations.Dev.attackWeapon = w;
                CastAnimations.Dev.combo = i;
                CastAnimations.Dev.attackP = k / 6f;
            }
        }));
    }

    private static final java.util.Set<String> CLIENT_ONLY = java.util.Set.of("charge_brutale", "fureur_divine", "teleportation_arcanique", "esquive", "saut_arriere");

    /** Galerie des effets (-Dmmorpg.anim.only=vfx) : chaque FxKind lance tel qu'en jeu, a cote du personnage immobile. */
    private static void vfxGallery(Minecraft mc) {
        SEGS.add(new Seg("equipe_vfx", 4, () -> {
            equip(mc, "mmorpg:epee_recrue", "minecraft:air");
            center(mc);
        }, t -> idle()));
        Object[][] list = {
                {com.mmorpg.entity.FxKind.RING, 3.0, 0xFF8040, 14}, {com.mmorpg.entity.FxKind.SHOCKWAVE, 3.5, 0xFFC060, 18},
                {com.mmorpg.entity.FxKind.CIRCLE, 3.0, 0x60A0FF, 30}, {com.mmorpg.entity.FxKind.PILLAR, 1.0, 0xFFE080, 20},
                {com.mmorpg.entity.FxKind.SLASH, 2.6, 0xFFE0A0, 8}, {com.mmorpg.entity.FxKind.WHIRL, 2.6, 0xFFB070, 14},
                {com.mmorpg.entity.FxKind.AURA, 1.0, 0xFF5020, 30}, {com.mmorpg.entity.FxKind.DOME, 2.2, 0x60C0FF, 30},
                {com.mmorpg.entity.FxKind.CHAIN, 1.0, 0xA8D8FF, 12}, {com.mmorpg.entity.FxKind.BEAM, 0.35, 0xFF60C0, 12},
                {com.mmorpg.entity.FxKind.BURST, 1.6, 0xFF7A1E, 14}, {com.mmorpg.entity.FxKind.NOVA, 4.0, 0xA0E0FF, 16},
                {com.mmorpg.entity.FxKind.CRACKS, 3.0, 0xFF6A10, 30}, {com.mmorpg.entity.FxKind.HALO, 1.2, 0xFFE080, 30},
                {com.mmorpg.entity.FxKind.BLINK, 1.5, 0xB070FF, 10}, {com.mmorpg.entity.FxKind.SHIELD, 1.0, 0x80C0FF, 12},
                {com.mmorpg.entity.FxKind.STORM, 5.0, 0xA8D8FF, 40}, {com.mmorpg.entity.FxKind.SPIN_ARC, 2.5, 0xFFB070, 12},
        };
        for (Object[] o : list) {
            com.mmorpg.entity.FxKind k = (com.mmorpg.entity.FxKind) o[0];
            double r = (double) o[1];
            int col = (int) o[2], life = (int) o[3];
            SEGS.add(new Seg("vfx_" + k.name().toLowerCase(java.util.Locale.ROOT), life + 20, () -> {
                center(mc);
                onServerPlayer(mc, pl -> {
                    var level = (net.minecraft.server.level.ServerLevel) pl.level();
                    net.minecraft.world.phys.Vec3 c = pl.position();
                    net.minecraft.world.phys.Vec3 dum = new net.minecraft.world.phys.Vec3(bx + 0.5, by + 1.0, bz + 7.5);
                    switch (k) {
                        case WHIRL, AURA, DOME, HALO, SPIN_ARC -> com.mmorpg.skill.Fx.attach(level, k, pl, r, col, life);
                        case SLASH, SHIELD -> com.mmorpg.skill.Fx.facing(level, k, pl, r, col, life);
                        case CHAIN, BEAM -> com.mmorpg.skill.Fx.path(level, k, java.util.List.of(c.add(0, 1.4, 0), c.add(1.5, 1.2, 2.5), dum), r, col, life);
                        case BURST -> com.mmorpg.skill.Fx.spawn(level, k, c.add(2, 1, 0), r, col, life);
                        default -> com.mmorpg.skill.Fx.spawn(level, k, c, r, col, life);
                    }
                });
            }, t -> idle()));
        }
    }

    private static void skills(Minecraft mc, String main, String off, String... ids) {
        SEGS.add(new Seg("equipe_" + ids[0], 4, () -> {
            equip(mc, main, off);
            center(mc);
        }, t -> idle()));
        for (String id : ids) {
            SkillAnims.Entry e = SkillAnims.of(id);
            int len = (e == null ? 12 : e.ticks()) + TAIL;
            SEGS.add(new Seg(id, len, () -> {
                center(mc);
                if (CLIENT_ONLY.contains(id) && e != null) {
                    CastAnimations.start(mc.player.getId(), e.anim().ordinal(), e.ticks());
                } else {
                    var skill = Skills.get(id);
                    onServerPlayer(mc, pl -> {
                        boolean ok = SkillExecutor.devCast(pl, skill);
                        com.mmorpg.MMORPG.LOGGER.info("[ANIM] {} lance={}", id, ok);
                    });
                }
            }, t -> idle()));
        }
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        active = true;
        tick++;
        if (tick == 5) {
            var srv = mc.getSingleplayerServer();
            String me = mc.player.getName().getString();
            srv.execute(() -> {
                var pl = srv.getPlayerList().getPlayerByName(me);
                if (pl == null) return;
                if (com.mmorpg.character.Characters.selecting(pl)) {
                    var t = new net.minecraft.nbt.CompoundTag();
                    t.putString("action", "play");
                    t.putInt("slot", 0);
                    com.mmorpg.character.Characters.action(pl, t);
                }
                com.mmorpg.hub.CinematicManager.finish(pl);
            });
        }
        if (tick == 12 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen) mc.gui.setScreen(null);
        mc.gui.toastManager().clear();
        if (tick >= 20 && tick <= 800 && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (tick == 690) {
            var bp = mc.player.blockPosition();
            bx = bp.getX();
            by = Math.min(bp.getY() + 24, 300);
            bz = bp.getZ();
        }
        if (tick == 700) {
            mc.getWindow().setWindowed(960, 540);
            mc.options.guiScale().set(2);
            mc.resizeGui();
            scmd(mc, "gamemode creative @a");
            scmd(mc, "time set 6000");
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            String dim = mc.level.dimension().identifier().toString();
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 16, by - 1, bz - 16, bx + 16, by - 1, bz + 16));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 16, by, bz - 16, bx + 16, by + 10, bz + 16));
        }
        if (tick == 720) {
            center(mc);
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            CastAnimations.devViewYaw = VIEW_YAW;
        }
        if (tick == 760) {
            onServerPlayer(mc, pl -> {
                TrainingDummyEntity dummy = ModEntities.TRAINING_DUMMY.get().create(pl.level(), EntitySpawnReason.COMMAND);
                dummy.snapTo(bx + 0.5, by, bz + 7.5, 180.0F, 0.0F);
                pl.level().addFreshEntity(dummy);
            });
            build(mc);
        }
        if (tick == 790) scmd(mc, "tick freeze");
        if (tick < 800) return;
        // ---- avance tick par tick : step -> attente du nouveau tick -> 2 images -> capture
        switch (state) {
            case 0 -> {
                gt0 = mc.level.getGameTime();
                scmd(mc, "tick step 1");
                state = 1;
                settle = 0;
            }
            case 1 -> {
                if (mc.level.getGameTime() > gt0 || ++settle > 40) {
                    if (seg < 0 || ++segTick >= SEGS.get(seg).ticks) {
                        seg++;
                        segTick = 0;
                        if (seg >= SEGS.size()) {
                            state = 9;
                            return;
                        }
                    }
                    Seg s = SEGS.get(seg);
                    CastAnimations.devClock = mc.level.getGameTime();
                    if (segTick == 0 && s.start != null) s.start.run();
                    s.tick.accept(segTick);
                    settle = 0;
                    state = 2;
                }
            }
            case 2 -> {
                if (++settle >= 2) {
                    Seg s = SEGS.get(seg);
                    if (!s.label.startsWith("equipe")) {
                        DevShowcase.shot(mc, String.format("anim_%03d_%s_%02d", seg, s.label, segTick));
                        shots++;
                    }
                    state = 0;
                }
            }
            case 9 -> {
                scmd(mc, "tick unfreeze");
                CastAnimations.devClock = Float.NaN;
                CastAnimations.Dev.reset();
                state = 10;
                settle = 0;
            }
            case 10 -> {
                if (++settle > 20) DevShowcase.stop(mc);
            }
            default -> {
            }
        }
    }
}
