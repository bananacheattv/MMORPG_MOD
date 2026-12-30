package com.mmorpg.client;

import com.mmorpg.MMORPG;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;

import java.util.ArrayList;
import java.util.List;

/**
 * Controle de l'aggro en solo (-Pshowcase=aggro) : un vrai joueur en survie, seul, sur une dalle ; chaque monstre
 * (familles + mobs de donjon) apparait a 6 blocs avec son IA normale. Journal [AGGRO] : cible prise, joueur touche.
 */
public final class DevAggroCheck {
    private static final int START = 760, SLOT = 120;
    private static int tick;
    private static int bx, by, bz;
    private static String dim = "";
    private static final List<EntityType<?>> TYPES = new ArrayList<>();
    private static Mob mob;
    private static float hpStart;
    private static boolean targeted, hitSeen;
    private static int ok, noTarget, noHit;
    private static final List<String> FAILS = new ArrayList<>();
    private static boolean dungeonPhase;
    /** PV RPG tampon : bien au-dessus du maximum, un coup se voit sans jamais tuer le joueur. */
    private static final float BUFFER = 100000F;
    private static final String CLASSE = System.getProperty("mmorpg.aggro.classe", "");
    private static final int NIVEAU = Integer.getInteger("mmorpg.aggro.niveau", 0);
    private static final boolean MORT = Boolean.getBoolean("mmorpg.aggro.mort");
    private static final boolean FRAPPE = Boolean.getBoolean("mmorpg.aggro.frappe");
    private static int dStart;
    private static final String[] DUNGEONS = System.getProperty("mmorpg.aggro.donjons", "mine_amethyste,crypte_gobeline").split(",");
    private static final List<double[]> SPOTS = new ArrayList<>();
    private static int dIndex, spotHits, spotTargets, spotsTried;

    /** Phase 2 : vrai donjon en solo, le joueur entre dans chaque salle de combat (vagues reelles). */
    private static void dungeon(Minecraft mc, int t) {
        if (dIndex >= DUNGEONS.length) {
            if (t % 600 == 1) {
                MMORPG.LOGGER.info("[AGGRO] DONJONS {} : {} salles, cible prise dans {}, joueur touche dans {}",
                        spotsTried > 0 && spotTargets == spotsTried && spotHits == spotsTried ? "PASS" : "FAIL", spotsTried, spotTargets, spotHits);
                DevShowcase.stop(mc);
            }
            return;
        }
        int local = t % 3000;
        String id = DUNGEONS[dIndex];
        if (local == 1) server(mc, (level, p) -> {
            if (com.mmorpg.server.RpgPlayers.get(p).level < 100) com.mmorpg.server.RpgPlayers.get(p).level = Math.max(NIVEAU, 30);
            String pool = com.mmorpg.dungeon.InstanceManager.pool(com.mmorpg.world.DungeonBuilder.DungeonType.byId(id), 0);
            try {
                var m = com.mmorpg.dungeon.InstanceManager.class.getDeclaredMethod("enterLocal", ServerPlayer.class, String.class, boolean.class);
                m.setAccessible(true);
                MMORPG.LOGGER.info("[AGGRO] entree {} ({}) = {}", id, pool, m.invoke(null, p, pool, false));
            } catch (ReflectiveOperationException ex) {
                MMORPG.LOGGER.error("[AGGRO] entree", ex);
            }
        });
        if (local == 900) server(mc, (level, p) -> {
            SPOTS.clear();
            var slot = com.mmorpg.dungeon.InstanceManager.slotAt(level.getServer(), level, p.getX(), p.getZ());
            MMORPG.LOGGER.info("[AGGRO] {} arrive : dim={} slot={} sur={} bouclier={}", id, level.dimension().identifier(), slot == null ? null : slot.pool,
                    com.mmorpg.server.SafeSpawn.safe(p), com.mmorpg.server.LoadingShield.active(p));
            if (slot == null) return;
            for (var sp : com.mmorpg.dungeon.Blueprint.of(com.mmorpg.dungeon.InstanceManager.typeOf(slot.pool)).meta.trials) {
                if (sp.p == null || !java.util.Set.of("waves", "elite", "defense", "cercles", "totems", "embuscade", "ambush").contains(sp.k)) continue;
                SPOTS.add(new double[]{slot.x + sp.p[0] + 0.5, slot.y + sp.p[1], slot.z + sp.p[2] + 0.5});
                MMORPG.LOGGER.info("[AGGRO]   salle {} {}", sp.k, java.util.Arrays.toString(sp.p));
                if (SPOTS.size() >= 3) break;
            }
        });
        if (local >= 1000 && local < 1000 + 600 * 3) {
            int si = (local - 1000) / 600, sk = (local - 1000) % 600;
            if (si < SPOTS.size()) {
                double[] at = SPOTS.get(si);
                if (sk == 0) server(mc, (level, p) -> {
                    p.teleportTo(at[0], at[1], at[2]);
                    var d = com.mmorpg.server.RpgPlayers.get(p);
                    com.mmorpg.server.RpgPlayers.recompute(p);
                    d.hp = BUFFER;
                    hpStart = d.hp;
                    targeted = false;
                    hitSeen = false;
                });
                if (sk > 0 && sk % 2 == 0 && sk < 598) server(mc, (level, p) -> {
                    if (sk < 300) p.teleportTo(at[0], at[1], at[2]);                // reste au centre de la salle
                    var d = com.mmorpg.server.RpgPlayers.get(p);
                    for (var m : level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(40), m -> m instanceof com.mmorpg.entity.RpgMob))
                        if (m.getTarget() == p) targeted = true;
                    if (d.hp < hpStart - 0.01f || p.getHealth() < p.getMaxHealth()) { hitSeen = true; d.hp = hpStart; p.setHealth(p.getMaxHealth()); }
                });
                if (sk == 598) server(mc, (level, p) -> {
                    var mobs = level.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(40), m -> m instanceof com.mmorpg.entity.RpgMob);
                    StringBuilder sb = new StringBuilder();
                    for (var m : mobs) sb.append(EntityType.getKey(m.getType()).getPath()).append('>').append(m.getTarget() == null ? "-" : m.getTarget().getName().getString())
                            .append(String.format("@%.0f ", m.distanceTo(p)));
                    MMORPG.LOGGER.info("[AGGRO] {} salle {} : {} mobs, vise={} touche={} sur={} : {}", id, si, mobs.size(), targeted, hitSeen,
                            com.mmorpg.server.SafeSpawn.safe(p), sb);
                    spotsTried++;
                    if (targeted) spotTargets++;
                    if (hitSeen) spotHits++;
                    for (var m : mobs) m.discard();
                });
            }
        }
        if (local == 2999) dIndex++;
    }

    private DevAggroCheck() {
    }

    private static void scmd(Minecraft mc, String c) {
        var s = mc.getSingleplayerServer();
        if (s != null) s.execute(() -> s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c));
    }

    private static void server(Minecraft mc, java.util.function.BiConsumer<ServerLevel, ServerPlayer> r) {
        var s = mc.getSingleplayerServer();
        if (s == null) return;
        String me = mc.player.getName().getString();
        s.execute(() -> {
            try {
                var pl = s.getPlayerList().getPlayerByName(me);
                if (pl != null) r.accept(pl.level(), pl);
            } catch (RuntimeException ex) {
                MMORPG.LOGGER.error("[AGGRO] echec", ex);
            }
        });
    }

    public static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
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
        if (tick >= 20 && tick <= 740 && tick % 10 == 0) com.mmorpg.client.cinematic.CinematicClient.skip();
        if (MORT && tick == 600) server(mc, (level, p) -> {
            var d = com.mmorpg.server.RpgPlayers.get(p);
            d.hp = 1;
            boolean r = p.hurtServer(level, level.damageSources().generic(), 5);
            MMORPG.LOGGER.info("[AGGRO] mort volontaire : coup={} mort={}", r, p.isDeadOrDying());
        });
        if (MORT && tick > 600 && tick < 680 && tick % 10 == 0 && !mc.player.isAlive()) {
            MMORPG.LOGGER.info("[AGGRO] reapparition (ecran {})", mc.gui.screen() == null ? null : mc.gui.screen().getClass().getSimpleName());
            mc.player.respawn();
        }
        if (MORT && tick == 685) server(mc, (level, p) -> MMORPG.LOGGER.info("[AGGRO] apres reapparition : vivant={} dim={} charge={}", p.isAlive(),
                level.dimension().identifier(), p.connection.hasClientLoaded()));
        if (tick == 690) {
            dim = mc.level.dimension().identifier().toString();
            var bp = mc.player.blockPosition();
            bx = bp.getX();
            by = Math.min(bp.getY() + 30, 300);
            bz = bp.getZ();
        }
        if (tick == 700) {
            mc.getWindow().setWindowed(1280, 720);
            scmd(mc, "difficulty normal");
            scmd(mc, "gamemode survival @a");
            scmd(mc, "time set 6000");
            scmd(mc, "gamerule doDaylightCycle false");
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:smooth_stone", bx - 14, by - 1, bz - 14, bx + 14, by - 1, bz + 14));
            scmd(mc, "execute in " + dim + " run " + String.format("fill %d %d %d %d %d %d minecraft:air", bx - 14, by, bz - 14, bx + 14, by + 8, bz + 14));
        }
        if (tick == 720) scmd(mc, String.format("execute in %s run tp @a %d.5 %d %d.5 0 0", dim, bx, by, bz));
        if (tick == 740) {
            for (var h : com.mmorpg.registry.ModEntities.SPAWNABLE.values()) TYPES.add(h.get());
            for (var h : com.mmorpg.entity.donjonmob.DungeonMobRegistry.ENTITIES.getEntries()) {
                var t = h.get();
                if (!TYPES.contains(t) && t != com.mmorpg.entity.donjonmob.DungeonMobRegistry.HAZARD.get()
                        && t != com.mmorpg.entity.donjonmob.DungeonMobRegistry.SHOT.get()) TYPES.add(t);
            }
            String only = System.getProperty("mmorpg.aggro.only", "");
            if (!only.isEmpty()) TYPES.removeIf(t -> java.util.Arrays.stream(only.split(",")).noneMatch(o -> EntityType.getKey(t).getPath().equals(o)));
            if (Boolean.getBoolean("mmorpg.aggro.trace")) {
                net.neoforged.neoforge.common.NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST, true,
                        (net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent e) -> {
                            if (e.getEntity() instanceof ServerPlayer sp) MMORPG.LOGGER.info("[AGGRO]   coup recu {} de {} montant={} annule={} sur={} bouclier={} fige={} invul={}",
                                    e.getSource().getMsgId(), e.getSource().getEntity() == null ? null : EntityType.getKey(e.getSource().getEntity().getType()).getPath(),
                                    e.getAmount(), e.isCanceled(), com.mmorpg.server.SafeSpawn.safe(sp), com.mmorpg.server.LoadingShield.active(sp),
                                    com.mmorpg.dungeon.BossReveal.isLocked(sp), sp.isInvulnerable());
                        });
            }
            server(mc, (level, p) -> {
                var d = com.mmorpg.server.RpgPlayers.get(p);
                if (!CLASSE.isEmpty()) d.playerClass = com.mmorpg.rpg.PlayerClass.valueOf(CLASSE);
                if (NIVEAU > 0) d.level = NIVEAU;
                com.mmorpg.server.RpgPlayers.recompute(p);
                MMORPG.LOGGER.info("[AGGRO] classe={} niveau={} PV max={} ESQ={} DEF={}", d.playerClass, d.level, d.stats.get(com.mmorpg.rpg.Stat.MAX_HP),
                        d.stats.get(com.mmorpg.rpg.Stat.ESQ), d.stats.get(com.mmorpg.rpg.Stat.valueOf("DEF")));
            });
            server(mc, (level, p) -> MMORPG.LOGGER.info("[AGGRO] {} types, joueur {} survie={} sur={} bouclier={} difficulte={}", TYPES.size(),
                    p.getName().getString(), p.gameMode.isSurvival(), com.mmorpg.server.SafeSpawn.safe(p),
                    com.mmorpg.server.LoadingShield.active(p), level.getDifficulty()));
        }
        if (tick < START) return;
        int rel = tick - START, i = rel / SLOT, k = rel % SLOT;
        if (i >= TYPES.size()) {
            if (k == 0 && !dungeonPhase) {
                MMORPG.LOGGER.info("[AGGRO] {} : {} ok, {} sans cible, {} cible sans degat / {}", FAILS.isEmpty() ? "AGGRO PASS" : "AGGRO FAIL",
                        ok, noTarget, noHit, TYPES.size());
                for (String f : FAILS) MMORPG.LOGGER.info("[AGGRO]   echec {}", f);
                dungeonPhase = true;
                dStart = tick;
            }
            if (dungeonPhase) dungeon(mc, tick - dStart);
            return;
        }
        EntityType<?> type = TYPES.get(i);
        if (k == 1) MMORPG.LOGGER.info("[AGGRO] -> {}", EntityType.getKey(type).getPath());
        String key = EntityType.getKey(type).getPath();
        if (k == 0) server(mc, (level, p) -> {
            p.setHealth(p.getMaxHealth());
            var d = com.mmorpg.server.RpgPlayers.get(p);
            com.mmorpg.server.RpgPlayers.recompute(p);
            d.hp = BUFFER;
            p.teleportTo(bx + 0.5, by, bz + 0.5);
            if (!(type.create(level, EntitySpawnReason.MOB_SUMMONED) instanceof Mob m)) { mob = null; return; }
            m.snapTo(bx + 0.5, by, bz + 6.5, 180.0F, 0.0F);
            m.finalizeSpawn(level, level.getCurrentDifficultyAt(m.blockPosition()), EntitySpawnReason.MOB_SUMMONED, null);
            level.addFreshEntity(m);
            mob = m;
            hpStart = d.hp;
            targeted = false;
            hitSeen = false;
        });
        if (k > 0 && k < SLOT - 2 && k % 2 == 0) server(mc, (level, p) -> {
            if (mob != null && mob.getTarget() == p) targeted = true;
            var d = com.mmorpg.server.RpgPlayers.get(p);
            if (d.hp < hpStart - 0.01f || p.getHealth() < p.getMaxHealth()) { hitSeen = true; d.hp = hpStart; p.setHealth(p.getMaxHealth()); }
        });
        if (k == 8 && FRAPPE) server(mc, (level, p) -> { if (mob != null) com.mmorpg.combat.RpgCombat.playerHit(p, mob, 1.0, false); });
        if (k == 60 && Boolean.getBoolean("mmorpg.aggro.trace")) server(mc, (level, p) -> {
            var src = com.mmorpg.combat.RpgCombat.skillSource(level, mob);
            MMORPG.LOGGER.info("[AGGRO]   etat joueur : hurtTime={} abilInvul={} invulnerableTo={} mort={} pv={} effets={} vehicule={} vivant={}",
                    p.hurtTime, p.getAbilities().invulnerable, p.isInvulnerableTo(level, src), p.isDeadOrDying(), p.getHealth(),
                    p.getActiveEffects(), p.getVehicle(), p.isAlive());
            MMORPG.LOGGER.info("[AGGRO]   detail : retire={} raison={} invul={} feu={} immuFeu={} chute={} base={} srcCreatif={} identique={}", p.isRemoved(), p.getRemovalReason(),
                    p.isInvulnerable(), src.is(net.minecraft.tags.DamageTypeTags.IS_FIRE), p.fireImmune(), src.is(net.minecraft.tags.DamageTypeTags.IS_FALL),
                    false, src.isCreativePlayer(), p == level.getServer().getPlayerList().getPlayer(p.getUUID()));
            boolean r = mob != null && com.mmorpg.combat.RpgCombat.mobHit(mob, p, 1.0);
            MMORPG.LOGGER.info("[AGGRO]   coup force mobHit = {}", r);
        });
        if (k == SLOT - 2) server(mc, (level, p) -> {
            var d = com.mmorpg.server.RpgPlayers.get(p);
            boolean hit = hitSeen || d.hp < hpStart - 0.01f || p.getHealth() < p.getMaxHealth();
            String tgt = mob == null ? "aucun mob" : mob.getTarget() == null ? "null" : mob.getTarget().getName().getString();
            MMORPG.LOGGER.info("[AGGRO] {} cible={} vise={} touche={} pv {} -> {} sur={} bouclier={} fige={} invul={} dist={}", key, tgt, targeted, hit, hpStart, d.hp,
                    com.mmorpg.server.SafeSpawn.safe(p), com.mmorpg.server.LoadingShield.active(p), com.mmorpg.dungeon.BossReveal.isLocked(p), p.isInvulnerable(),
                    mob == null ? -1 : String.format("%.1f", mob.distanceTo(p)));
            if (mob == null || !targeted) { noTarget++; FAILS.add(key + " (pas de cible)"); }
            else if (!hit) { noHit++; FAILS.add(key + " (aucun degat)"); }
            else ok++;
            if (mob != null) mob.discard();
            mob = null;
            for (var e : level.getEntitiesOfClass(net.minecraft.world.entity.Entity.class, p.getBoundingBox().inflate(30),
                    e -> !(e instanceof net.minecraft.world.entity.player.Player))) e.discard();
        });
    }
}
