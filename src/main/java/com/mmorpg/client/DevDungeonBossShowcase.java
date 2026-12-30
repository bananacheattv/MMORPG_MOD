package com.mmorpg.client;

import com.mmorpg.entity.donjon.DungeonBoss;
import com.mmorpg.entity.donjon.DungeonWeakPoint;
import com.mmorpg.registry.ModAttachments;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.rpg.MobData;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * Vitrine des boss de donjon (-Pshowcase=bossdj_&lt;cle&gt;, ex. bossdj_geodrax), en spectateur, HUD visible : le boss surgit
 * (animation d'apparition, carton-titre, barre de vie qui se deploie), enchaine chacune de ses attaques sur un mannequin, perd de
 * la vie par paliers (trainee de degats, changements de phase), joue sa mecanique de phase (barriere et points faibles que l'on
 * brise), puis meurt. Avec -Dmmorpg.donjon.frames=true, une image par tick pour la video ; le journal [DJSND] donne l'instant de
 * chaque attaque (montage du son, Xvfb n'a pas de sortie audio).
 * Reglages : -Dmmorpg.donjon.camz (recul), camy (hauteur), pitch, fov, bossz (distance du boss).
 */
public final class DevDungeonBossShowcase {
    private static final boolean FRAMES = Boolean.getBoolean("mmorpg.donjon.frames");
    /** -Dmmorpg.donjon.meca=true : seulement l'apparition puis la mecanique de phase (pas d'attaques), pour la tester vite. */
    private static final boolean MECA = Boolean.getBoolean("mmorpg.donjon.meca");
    private static final int START = 830;
    private static int tick, frame, deathTick = -1, songTick = -1, stunTick = -1;
    private static DungeonBoss boss;
    private static net.minecraft.world.entity.decoration.ArmorStand dummy, actor;
    private static int bx, by, bz;
    private static final double BOSS_Z = Double.parseDouble(System.getProperty("mmorpg.donjon.bossz", "8.0"));

    /** Scenario d'un boss : attaques (instant relatif au surgissement, identifiant), paliers de vie, mecanique de phase. */
    private record Plan(String[][] moves, double[][] hp, String mechanic, int death, int level, String floor, String deco) {
        Plan(String[][] moves, double[][] hp, String mechanic, int death) {
            this(moves, hp, mechanic, death, 5, "minecraft:deepslate_tiles", "minecraft:amethyst_cluster");
        }
    }

    private static Plan plan(String key) {
        Plan full = fullPlan(key);
        if (!MECA || full.mechanic().isEmpty()) return full;
        return new Plan(new String[0][], new double[][]{{110, 0.49}}, full.mechanic(), 1300, full.level(), full.floor(), full.deco());
    }

    private static Plan fullPlan(String key) {
        if (key.equals("geodrax")) {
            return new Plan(new String[][]{{"100", "griffes"}, {"185", "queue"}, {"270", "eclats"}, {"370", "stalactites"}, {"480", "eruption"},
                    {"570", "roulade"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {460, 0.72}, {550, 0.62}, {650, 0.49}, {1000, 0.36}, {1040, 0.3}},
                    "chant", 1080);
        }
        if (key.equals("morvran")) {
            return new Plan(new String[][]{{"110", "ancre"}, {"190", "chaine"}, {"280", "harpon"}, {"370", "bordee"}, {"490", "lame"},
                    {"590", "brume"}, {"670", "_retour"}},
                    new double[][]{{160, 0.93}, {250, 0.86}, {340, 0.8}, {470, 0.72}, {560, 0.62}, {680, 0.49}, {1010, 0.36}, {1050, 0.3}},
                    "cloche", 1090, 15, "minecraft:dark_oak_planks", "minecraft:soul_lantern");
        }
        if (key.equals("mycorhize")) {
            return new Plan(new String[][]{{"110", "massue"}, {"190", "spores"}, {"290", "racines"}, {"380", "vesses"}, {"490", "onde"},
                    {"590", "enfouir"}, {"700", "_retour"}},
                    new double[][]{{160, 0.93}, {250, 0.86}, {350, 0.8}, {470, 0.72}, {560, 0.62}, {710, 0.49}, {1040, 0.36}, {1080, 0.3}},
                    "floraison", 1120, 20, "minecraft:mycelium", "minecraft:red_mushroom");
        }
        if (key.equals("ronceraine")) {
            return new Plan(new String[][]{{"110", "fouet"}, {"190", "etreinte"}, {"290", "graines"}, {"390", "essaim"}, {"520", "petales"},
                    {"630", "saisie"}},
                    new double[][]{{160, 0.93}, {250, 0.86}, {350, 0.8}, {470, 0.72}, {580, 0.62}, {700, 0.49}, {1060, 0.36}, {1100, 0.3}},
                    "communion", 1140, 25, "minecraft:moss_block", "minecraft:rose_bush");
        }
        if (key.equals("vesperal")) {
            return new Plan(new String[][]{{"110", "encensoir"}, {"190", "accord"}, {"290", "glas"}, {"390", "fugue"}, {"500", "notes"},
                    {"600", "dies_irae"}},
                    new double[][]{{160, 0.93}, {250, 0.86}, {350, 0.8}, {470, 0.72}, {580, 0.62}, {700, 0.49}, {1060, 0.36}, {1100, 0.3}},
                    "requiem", 1140, 35, "minecraft:polished_deepslate", "minecraft:candle[candles=4,lit=true]");
        }
        if (key.equals("fornax")) {
            return new Plan(new String[][]{{"110", "marteau"}, {"180", "tenailles"}, {"250", "coulee"}, {"340", "etincelles"}, {"420", "soufflet"},
                    {"500", "enclumes"}, {"590", "fournaise"}, {"680", "_retour"}},
                    new double[][]{{160, 0.93}, {230, 0.86}, {320, 0.8}, {400, 0.72}, {480, 0.62}, {700, 0.49}, {1080, 0.36}, {1120, 0.3}},
                    "forge", 1160, 40, "minecraft:polished_blackstone_bricks", "minecraft:blast_furnace[lit=true]");
        }
        if (key.equals("ysolde")) {
            return new Plan(new String[][]{{"110", "eventail"}, {"170", "valse"}, {"240", "_retour"}, {"260", "soupir"}, {"350", "lustres"},
                    {"440", "danseurs"}, {"540", "rideau"}, {"640", "_retour"}},
                    new double[][]{{150, 0.93}, {230, 0.86}, {320, 0.8}, {420, 0.72}, {520, 0.62}, {700, 0.49}},
                    "bal", 1600, 45, "minecraft:mangrove_planks", "minecraft:soul_lantern");
        }
        if (key.equals("jadeon")) {
            return new Plan(new String[][]{{"110", "paume"}, {"180", "disques"}, {"270", "sceptre"}, {"360", "dragon"}, {"470", "portes"},
                    {"580", "lotus"}, {"680", "_retour"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {440, 0.72}, {550, 0.62}, {700, 0.49}},
                    "regard", 1600, 50, "minecraft:polished_deepslate", "minecraft:lantern");
        }
        if (key.equals("alchimere")) {
            return new Plan(new String[][]{{"110", "pince"}, {"170", "jet"}, {"250", "fioles"}, {"340", "geysers"}, {"450", "reaction"},
                    {"570", "deluge"}, {"680", "_retour"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {440, 0.72}, {550, 0.62}, {700, 0.49}},
                    "neutralisation", 1600, 55, "minecraft:polished_deepslate", "minecraft:soul_lantern");
        }
        if (key.equals("thalassar")) {
            return new Plan(new String[][]{{"110", "morsure"}, {"170", "trombe"}, {"250", "tourbillons"}, {"340", "queue"}, {"430", "corail"},
                    {"510", "raz"}, {"590", "_retour"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {420, 0.77}, {600, 0.72}, {700, 0.49}},
                    "abysses", 1600, 65, "minecraft:polished_deepslate", "minecraft:sea_lantern");
        }
        if (key.equals("palimpseste")) {
            return new Plan(new String[][]{{"110", "claque"}, {"170", "pages"}, {"240", "encre"}, {"330", "runes"}, {"430", "rayonnages"},
                    {"510", "tempete"}, {"590", "_retour"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {420, 0.77}, {600, 0.72}, {700, 0.49}},
                    "enigme", 1600, 70, "minecraft:polished_deepslate", "minecraft:soul_lantern");
        }
        if (key.equals("invictus")) {
            return new Plan(new String[][]{{"110", "taille"}, {"170", "bouclier"}, {"230", "_retour"}, {"250", "pilums"}, {"340", "sable"},
                    {"410", "lions"}, {"510", "saut"}, {"590", "_retour"}},
                    new double[][]{{150, 0.93}, {240, 0.86}, {330, 0.8}, {420, 0.77}, {610, 0.72}, {700, 0.49}},
                    "spectacle", 1600, 75, "minecraft:smooth_sandstone", "minecraft:lantern");
        }
        if (key.equals("cadran")) {
            return new Plan(new String[][]{{"110", "aiguille"}, {"170", "pendule"}, {"240", "engrenages"}, {"320", "carillon"},
                    {"400", "arret"}, {"490", "rembobine"}, {"570", "_retour"}},
                    new double[][]{{150, 0.93}, {220, 0.87}, {300, 0.82}, {380, 0.79}, {470, 0.76}, {600, 0.72}, {700, 0.49}},
                    "cadran", 1600, 85, "minecraft:dark_oak_planks", "minecraft:lantern");
        }
        if (key.equals("cyclone")) {
            return new Plan(new String[][]{{"110", "foudre"}, {"170", "rafale"}, {"240", "eclairs"}, {"320", "tornades"},
                    {"400", "grele"}, {"480", "tonnerre"}, {"560", "_retour"}},
                    new double[][]{{150, 0.93}, {220, 0.87}, {300, 0.82}, {380, 0.79}, {460, 0.76}, {600, 0.72}, {700, 0.49}},
                    "oeil", 1700, 90, "minecraft:smooth_basalt", "minecraft:lightning_rod");
        }
        if (key.equals("silence")) {
            return new Plan(new String[][]{{"110", "frappe"}, {"170", "cri_muet"}, {"240", "echos"}, {"320", "battement"},
                    {"400", "mains"}, {"480", "chape"}, {"570", "_retour"}},
                    new double[][]{{150, 0.93}, {220, 0.87}, {300, 0.82}, {380, 0.79}, {460, 0.76}, {600, 0.72}, {700, 0.49}},
                    "labyrinthe", 1800, 95, "minecraft:polished_deepslate", "minecraft:soul_lantern");
        }
        return new Plan(new String[0][], new double[0][], "", 300);
    }

    private DevDungeonBossShowcase() {
    }

    private static float rate = 20.0F;

    /** Tournage image par image : Mesa ne rend que quelques images par seconde ; le jeu est ralenti (tick rate) pour qu'il y ait
     *  toujours au moins une image rendue par tick, donc une image neuve par capture (video a 20 vraies images par seconde). */
    private static void pace(Minecraft mc) {
        if (tick < 700 || tick % 20 != 0) return;
        float want = Math.max(1.0F, Math.min(20.0F, Math.round(mc.getFps() * 0.55F * 4) / 4.0F));
        if (tick == 700 || Math.abs(want - rate) >= 0.5F) {
            rate = want;
            scmd(mc, "tick rate " + String.format(java.util.Locale.ROOT, "%.2f", rate));
            com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} cadence {} fps -> tick rate {}", tick, mc.getFps(), rate);
        }
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void server(Minecraft mc, java.util.function.BiConsumer<ServerLevel, net.minecraft.server.level.ServerPlayer> r) {
        var s = mc.getSingleplayerServer();
        if (s == null) return;
        String me = mc.player.getName().getString();
        s.execute(() -> {
            try {
                var pl = s.getPlayerList().getPlayerByName(me);
                r.accept(pl != null ? pl.level() : s.overworld(), pl);
            } catch (RuntimeException ex) {
                com.mmorpg.MMORPG.LOGGER.error("[DJF] echec", ex);
            }
        });
    }

    private static void place() {
        boss.snapTo(bx + 0.5, by, bz + BOSS_Z, 180.0F, 0.0F);
        boss.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
        boss.setYHeadRot(180.0F);
        boss.setYBodyRot(180.0F);
        boss.setTarget(dummy);
    }

    public static void tick(Minecraft mc, String key) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        if (FRAMES) {
            ShowClock.useGameTime();
            ShowClock.tick();
            pace(mc);
        }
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
        String dim = tick > 600 ? mc.level.dimension().identifier().toString() : "";
        if (tick == 690) {
            var bp = mc.player.blockPosition();
            bx = bp.getX();
            by = Math.min(bp.getY() + 24, 300);
            bz = bp.getZ();
        }
        if (tick == 700) {
            mc.getWindow().setWindowed(1280, 720);
            mc.options.guiScale().set(2);
            mc.options.fov().set(Integer.getInteger("mmorpg.donjon.fov", 55));
            mc.resizeGui();
            scmd(mc, "gamemode spectator @a");
            scmd(mc, "time set " + System.getProperty("mmorpg.donjon.time", "1000"));
            scmd(mc, "weather clear");
            scmd(mc, "gamerule doDaylightCycle false");
            int w = 22;
            Plan pl0 = plan(key);
            String floor = System.getProperty("mmorpg.donjon.floor", pl0.floor());
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d %s", bx - w, by - 1, bz - 12, bx + w, by - 1, bz + 30, floor));
            for (int y0 = 0; y0 <= 20; y0 += 7)                       // par tranches : /fill est limite a 32768 blocs
                scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - w, by + y0, bz - 12, bx + w, by + Math.min(20, y0 + 6), bz + 30));
            // decor d'ambiance le long des bords (cristaux de la mine, lanternes du galion...)
            for (int z = -8; z <= 28; z += 6) {
                for (int sx : new int[]{-12, 12}) scmd(mc, "execute in " + dim + " run " + String.format("setblock %d %d %d %s", bx + sx, by, bz + z, pl0.deco()));
            }
        }
        if (tick == 720) {
            float h = Float.parseFloat(System.getProperty("mmorpg.donjon.camy", "3.6"));
            float back = Float.parseFloat(System.getProperty("mmorpg.donjon.camz", "3.5"));
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.1f %.1f 0 %s", dim, bx + 0.5, by + h, bz - back,
                    System.getProperty("mmorpg.donjon.pitch", "12")));
        }
        if (tick == 760) {
            server(mc, (level, pl) -> {
                dummy = net.minecraft.world.entity.EntityTypes.ARMOR_STAND.create(level, EntitySpawnReason.COMMAND);   // cible invisible
                dummy.snapTo(bx + 0.5, by - 2.5, bz + 1.5, 0.0F, 0.0F);   // sous le sol : le spectateur voit les invisibles
                dummy.setInvisible(true);
                dummy.setPermanentlyInvulnerable(true);
                level.addFreshEntity(dummy);
            });
        }
        if (tick < START) return;
        Plan p = plan(key);
        int rel = tick - START;
        if (rel == 0) {
            server(mc, (level, pl) -> {
                boss = (DungeonBoss) ModEntities.SPAWNABLE.get(key).get().create(level, EntitySpawnReason.COMMAND);
                boss.setNoAi(true);
                place();
                level.addFreshEntity(boss);
                com.mmorpg.server.MobLevels.forceLevel(boss, key, Integer.getInteger("mmorpg.donjon.level", p.level()));
                boss.setTarget(dummy);
                boss.intro();
            });
            com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} eveil", tick);
        }
        if (boss == null) return;
        if (rel == 14) DevShowcase.shot(mc, key + "_eveil_1");
        if (rel == 40) DevShowcase.shot(mc, key + "_titre");
        if (rel == 56) DevShowcase.shot(mc, key + "_eveil_2");
        for (String[] m : p.moves()) {
            int at = Integer.parseInt(m[0]), k = rel - at;
            if (k == 0 && m[1].startsWith("_")) {                    // simple remise en place (apres une teleportation)
                server(mc, (l, pl) -> place());
                continue;
            }
            if (k == 0) {
                server(mc, (l, pl) -> {
                    place();
                    boss.forceMove(l, m[1]);
                });
                com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} attaque {}", tick, m[1]);
            }
            if (k == 14) DevShowcase.shot(mc, key + "_" + m[1] + "_1");
            if (k == 30) DevShowcase.shot(mc, key + "_" + m[1] + "_2");
            if (k == 50) DevShowcase.shot(mc, key + "_" + m[1] + "_3");
        }
        for (double[] h : p.hp()) {
            if (rel == (int) h[0]) server(mc, (l, pl) -> setHp(h[1]));
        }
        if (!p.mechanic().isEmpty()) mechanic(mc, key, rel);
        if ((rel == p.death() || stunTick > 0 && rel == stunTick + 110) && deathTick < 0) {
            deathTick = tick;
            server(mc, (l, pl) -> {
                setHp(0.0);
                boss.kill(l);
            });
            com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} mort", tick);
        }
        if (deathTick > 0) {
            int d = tick - deathTick;
            if (d == 15) DevShowcase.shot(mc, key + "_mort_1");
            if (d == 45) DevShowcase.shot(mc, key + "_mort_2");
            if (d == 80) DevShowcase.stop(mc);
        }
        if (rel > p.death() + 200) DevShowcase.stop(mc);         // garde-fou
        if (FRAMES) DevShowcase.shot(mc, String.format("%s_f%04d", key, frame++));
    }

    /** La phase 3 declenche la mecanique (le boss la lance de lui-meme) ; les points faibles sont brises un a un, coup par coup. */
    private static void mechanic(Minecraft mc, String key, int rel) {
        if (songTick < 0 && boss.barShielded()) {
            songTick = rel;
            // recul de la camera : les points faibles entourent le boss
            scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.1f %.1f 0 %s", mc.level.dimension().identifier(), bx + 0.5,
                    by + Double.parseDouble(System.getProperty("mmorpg.donjon.mecay", "7.5")), bz - Double.parseDouble(System.getProperty("mmorpg.donjon.mecaz", "7.5")),
                    System.getProperty("mmorpg.donjon.mecapitch", "24")));
            server(mc, (l, pl) -> place());
            com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} mecanique", tick);
        }
        if (songTick < 0) return;
        int s = rel - songTick;
        server(mc, (l, pl) -> actorTick(l));
        if (s == 10) DevShowcase.shot(mc, key + "_mecanique_1");
        if (s == 60) DevShowcase.shot(mc, key + "_mecanique_2");
        if (s >= 70 && boss.barShielded() && (s - 70) % 7 == 0) {
            server(mc, (l, pl) -> {
                if (pl == null) return;
                if (boss.showcaseStrike()) {                                  // le figurant frappe le boss lui-meme (foyer ouvert...)
                    boss.hurtServer(l, l.damageSources().playerAttack(pl), 5.0F);
                    return;
                }
                List<DungeonWeakPoint> wps = l.getEntitiesOfClass(DungeonWeakPoint.class, boss.getBoundingBox().inflate(20), w -> !w.broken() && !w.guarded());
                if (actor != null && !actor.isRemoved()) {                    // figurant : seulement ce qui est a portee de son epee
                    wps.removeIf(w -> w.distanceTo(actor) > 3.5);
                    wps.sort(java.util.Comparator.comparingDouble(w -> w.distanceTo(actor)));
                }
                if (!wps.isEmpty()) wps.get(0).hurtServer(l, l.damageSources().playerAttack(pl), 5.0F);
            });
        }
        if (stunTick < 0 && s > 70 && !boss.barShielded()) {
            stunTick = rel;
            if (Boolean.getBoolean("mmorpg.donjon.mecaback"))                 // le boss retombe au sol : camera remise au cadrage normal
                scmd(mc, String.format(java.util.Locale.ROOT, "execute in %s run tp @a %.2f %.1f %.1f 0 %s", mc.level.dimension().identifier(), bx + 0.5,
                        by + Float.parseFloat(System.getProperty("mmorpg.donjon.camy", "3.6")), bz - Float.parseFloat(System.getProperty("mmorpg.donjon.camz", "3.5")),
                        System.getProperty("mmorpg.donjon.pitch", "12")));
            com.mmorpg.MMORPG.LOGGER.info("[DJSND] {} etourdi", tick);
        }
        if (stunTick > 0 && rel == stunTick + 6) DevShowcase.shot(mc, key + "_etourdi");
    }

    /** Figurant (porte-armure en armure de fer, epee) qui joue le role du joueur dans la mecanique : il marche vers la place
     *  que le boss lui indique (derriere un pilier, dans le cercle d'une cloche, pres du boss avec la bombe...). */
    private static void actorTick(net.minecraft.server.level.ServerLevel l) {
        Vec3 spot = boss.isAlive() ? boss.actorSpot() : null;
        if (actor == null || actor.isRemoved()) {
            if (spot == null) return;
            actor = net.minecraft.world.entity.EntityTypes.ARMOR_STAND.create(l, EntitySpawnReason.COMMAND);
            Vec3 start = boss.position().add(0, 0, -5);
            actor.snapTo(start.x, start.y, start.z, 180.0F, 0.0F);
            actor.setPermanentlyInvulnerable(true);
            actor.addTag(com.mmorpg.entity.donjon.DungeonBoss.ACTOR_TAG);
            actor.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_HELMET));
            actor.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_CHESTPLATE));
            actor.setItemSlot(net.minecraft.world.entity.EquipmentSlot.LEGS, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_LEGGINGS));
            actor.setItemSlot(net.minecraft.world.entity.EquipmentSlot.FEET, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_BOOTS));
            actor.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
            l.addFreshEntity(actor);
        }
        if (spot == null) return;
        Vec3 cur = actor.position(), d = spot.subtract(cur).multiply(1, 0, 1);
        double len = d.length();
        Vec3 next = len < 0.45 ? new Vec3(spot.x, cur.y, spot.z) : cur.add(d.scale(0.45 / len));
        float yaw = (float) (Math.atan2(boss.getZ() - next.z, boss.getX() - next.x) * 180.0 / Math.PI) - 90.0F;
        actor.setNoGravity(true);                                         // sa hauteur vient de la place indiquee (courant ascendant...)
        actor.setDeltaMovement(Vec3.ZERO);
        actor.snapTo(next.x, spot.y, next.z, yaw, 0.0F);
    }

    private static void setHp(double frac) {
        MobData md = boss.getExistingDataOrNull(ModAttachments.MOB);
        if (md == null) return;
        md.hp = (float) Math.max(0, md.maxHp * frac);
        boss.syncData(ModAttachments.MOB);
        boss.hurtTime = 10;
    }
}
