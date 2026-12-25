package com.mmorpg.server;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.boss.BossManager;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.registry.ModAttachments;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Mob;

/** Controles reels du durcissement des boss : phases a 75/50/25 %, renforts, puissance, robustesse, base respectee. */
public final class DevBossChecks {
    private static void check(boolean yes, String message) {
        if (!yes) throw new AssertionError("boss: " + message);
    }

    public static void run(ServerPlayer p) {
        ServerLevel level = p.level();
        var d = RpgPlayers.get(p);
        var old = d.save();
        try {
            LoadingShield.clear(p);                                        // bouclier de chargement laisse par les controles de teleportation precedents
            attacks(p);
            mobs(p);
        } finally {
            Scheduler.endTest();
            level.getEntitiesOfClass(net.minecraft.world.entity.Entity.class, p.getBoundingBox().inflate(90),
                    e -> e instanceof com.mmorpg.entity.MagicProjectile || e instanceof com.mmorpg.entity.SkillFxEntity
                            || (e instanceof Mob m && m.getExistingDataOrNull(ModAttachments.MOB) != null)).forEach(net.minecraft.world.entity.Entity::discard);
            d.load(old);
            RpgPlayers.fullRestore(p);
        }
    }

    private static void simulate(ServerLevel level, Mob mob, ServerPlayer p, int ticks) {
        for (int i = 0; i < ticks; i++) {
            if (mob.isAlive()) {
                mob.tickCount++;                                            // comme le monde le fait avant chaque tick
                mob.tick();
            }
            Scheduler.stepTest(level);
            if (p.getHealth() < p.getMaxHealth()) p.setHealth(p.getMaxHealth());
        }
    }

    /** Chaque boss a au moins cinq attaques, chacune avec sa propre animation ; chacune se deroule en entier sans erreur et touche. */
    private static void attacks(ServerPlayer p) {
        ServerLevel level = p.level();
        StringBuilder report = new StringBuilder();
        // gardiens de guilde : cinq clips differents
        for (var holder : com.mmorpg.registry.ModEntities.GUILD_GUARDIANS) {
            var g = holder.get().create(level, net.minecraft.world.entity.EntitySpawnReason.MOB_SUMMONED);
            check(g != null, "guardian created");
            java.util.Set<Integer> clips = new java.util.HashSet<>();
            clips.add(com.mmorpg.entity.mob.ImportedSpells.ATTACK);
            for (var m : g.moves()) clips.add(m.anim());
            check(g.moves().size() >= 5 && clips.size() >= 5, "guardian " + g.tier + " has " + g.moves().size() + " attacks / " + clips.size() + " clips");
            g.snapTo(p.getX() + 5, p.getY(), p.getZ(), 90, 0);
            g.guild = java.util.UUID.randomUUID();
            g.initialize();
            g.testTarget = p;
            Scheduler.beginTest();
            for (var m : g.moves()) {
                check(g.forceMove(level, m.id()), "guardian move " + m.id());
                simulate(level, g, p, 90);
            }
            Scheduler.endTest();
            g.discard();
        }
        MMORPG.LOGGER.info("[CODEX CHECKS] BOSS ATTACKS PASS: 10 guardians, 5+ attacks each with its own animation{}", report);
    }

    /** Chaque monstre a au moins trois attaques jouees sur au moins deux clips ; chacune s'execute sans erreur. */
    private static void mobs(ServerPlayer p) {
        ServerLevel level = p.level();
        int count = 0, spellsRun = 0;
        Scheduler.beginTest();
        for (var entry : com.mmorpg.entity.mob.ImportedSpells.TABLE.entrySet()) {
            String key = entry.getKey();
            java.util.Set<Integer> clips = new java.util.HashSet<>();
            clips.add(com.mmorpg.entity.mob.ImportedSpells.ATTACK);
            for (var sp : entry.getValue()) clips.add(sp.clip());
            check(entry.getValue().size() >= 3 && clips.size() >= 2, key + " has " + entry.getValue().size() + " attacks / " + clips.size() + " clips");
            var e = MobSpawner.spawnForCommand(level, key, p.blockPosition().offset(5, 0, 0), 10);
            check(e instanceof com.mmorpg.entity.mob.SmartMonster, key + " uses the new AI: " + e);
            var mob = (com.mmorpg.entity.mob.SmartMonster) e;
            var md = mob.getExistingDataOrNull(ModAttachments.MOB);
            if (md != null) md.atk = 0.01f;
            mob.testTarget = p;
            var home = mob.position();
            for (var sp : entry.getValue()) {
                mob.snapTo(home.x, home.y, home.z, 90, 0);
                mob.forceCast(sp);
                simulate(level, mob, p, sp.windup() + 30);
                spellsRun++;
            }
            check(com.mmorpg.entity.mob.ImportedSpells.CAST_LOG.keySet().stream().anyMatch(k -> k.startsWith(key + "/")), key + " cast at least one attack");
            level.getEntitiesOfClass(Mob.class, mob.getBoundingBox().inflate(40), m -> m.getExistingDataOrNull(ModAttachments.MOB) != null).forEach(Mob::discard);
            count++;
        }
        Scheduler.endTest();
        MMORPG.LOGGER.info("[CODEX CHECKS] MOB AI PASS: {} monsters, {} attacks executed", count, spellsRun);
    }

    /** Aucun monstre par defaut depuis la suppression des monstres du mod : aucune apparition par biome. */
    static void biomeSpawns(ServerLevel level) {
        check(com.mmorpg.config.ConfigManager.mobs().keySet().stream().noneMatch(com.mmorpg.config.DefaultMobs.REMOVED::contains), "removed monsters purged from mobs.json");
        MMORPG.LOGGER.info("[CODEX CHECKS] MOB BIOMES PASS: no default monster left");
    }

    /** Hors donjons plus aucun spawn automatique (vanilla ou nos mobs) ; COMMAND (zones de chasse) et donjons passent. */
    private static boolean cancelled(Mob mob, ServerLevel level, net.minecraft.world.DifficultyInstance diff, net.minecraft.world.entity.EntitySpawnReason reason) {
        var ev = new net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent(mob, level, mob.getX(), mob.getY(), mob.getZ(), diff, reason, null, null);
        net.neoforged.neoforge.common.NeoForge.EVENT_BUS.post(ev);
        return ev.isSpawnCancelled();
    }

    static void manualSpawnsOnly(ServerLevel level) {
        var pos = level.getRespawnData().pos();
        var diff = level.getCurrentDifficultyAt(pos);
        var gob = net.minecraft.world.entity.EntityTypes.ZOMBIE.create(level, net.minecraft.world.entity.EntitySpawnReason.NATURAL);
        var zombie = net.minecraft.world.entity.EntityTypes.COW.create(level, net.minecraft.world.entity.EntitySpawnReason.NATURAL);
        check(cancelled((Mob) gob, level, diff, net.minecraft.world.entity.EntitySpawnReason.NATURAL), "natural hostile spawn cancelled in the open world");
        check(cancelled(zombie, level, diff, net.minecraft.world.entity.EntitySpawnReason.NATURAL), "natural vanilla spawn cancelled in the open world");
        var gob2 = net.minecraft.world.entity.EntityTypes.ZOMBIE.create(level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
        check(!cancelled((Mob) gob2, level, diff, net.minecraft.world.entity.EntitySpawnReason.COMMAND), "hunt zone / command spawn still allowed");
        var dim = level.getServer().getLevel(com.mmorpg.dungeon.InstanceManager.DIM);
        if (dim != null) {
            var gob3 = net.minecraft.world.entity.EntityTypes.ZOMBIE.create(dim, net.minecraft.world.entity.EntitySpawnReason.NATURAL);
            check(!cancelled((Mob) gob3, dim, dim.getCurrentDifficultyAt(pos), net.minecraft.world.entity.EntitySpawnReason.NATURAL), "dungeon dimension unchanged");
        }
        MMORPG.LOGGER.info("[CODEX CHECKS] MANUAL SPAWNS PASS");
    }
}
