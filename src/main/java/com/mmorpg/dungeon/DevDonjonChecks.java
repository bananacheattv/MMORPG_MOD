package com.mmorpg.dungeon;

import com.mmorpg.MMORPG;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStartedEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Controle automatique des donjons (./gradlew runServer -PdonjonChecks[=id,id]) : chaque donjon est construit pour de vrai, chaque epreuve
 * jouee avec de vrais gestes sur plusieurs tirages et aux trois difficultes, puis l'exemplaire est remis a neuf et compare a son plan.
 */
@EventBusSubscriber(modid = MMORPG.MODID)
public final class DevDonjonChecks {
    private static final int DRAWS = 12;

    private DevDonjonChecks() {
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new AssertionError(what);
    }

    @SubscribeEvent
    public static void run(ServerStartedEvent event) {
        String only = System.getProperty("mmorpg.checkDonjons", "");
        if (only.isEmpty()) return;
        var server = event.getServer();
        ServerLevel level = server.getLevel(InstanceManager.DIM);
        List<String> bad = new ArrayList<>();
        TrialManager.instant = true;
        try {
            for (DungeonType t : DungeonType.values()) {
                if (!only.equals("tous") && !List.of(only.split(",")).contains(t.id)) continue;
                try {
                    dungeon(level, t);
                } catch (Throwable e) {
                    bad.add(t.id + " : " + e.getMessage());
                    MMORPG.LOGGER.error("[DONJONS] {} ECHEC", t.id, e);
                }
            }
        } finally {
            TrialManager.instant = false;
            InstanceManager.debugForgetAll(server);
        }
        MMORPG.LOGGER.info(bad.isEmpty() ? "[DONJONS] TOUT PASS" : "[DONJONS] ECHECS : " + bad);
        server.halt(false);
    }

    /** Chaque monstre du donjon a une vraie vie RPG : un coup lui retire bien plus qu'un point. */
    private static void monsters(ServerLevel level, DungeonType t, net.minecraft.server.level.ServerPlayer p) {
        List<String> keys = new ArrayList<>(t.mobs);
        keys.add(t.elite);
        for (String key : keys) {
            var e = com.mmorpg.server.MobSpawner.spawnForCommand(level, key, new net.minecraft.core.BlockPos(0, 200, 0), t.level);
            check(e instanceof net.minecraft.world.entity.LivingEntity, "apparition de " + key);
            var mob = (net.minecraft.world.entity.LivingEntity) e;
            var data = mob.getExistingDataOrNull(com.mmorpg.registry.ModAttachments.MOB);
            check(data != null && data.initialized() && data.level == t.level, "donnees RPG de " + key);
            float before = data.hp;
            com.mmorpg.combat.RpgCombat.dealDamage(p, mob, 100, false, false);
            float lost = before - mob.getData(com.mmorpg.registry.ModAttachments.MOB).hp;
            check(lost > 10 && data.maxHp > 100, "degats sur " + key + " : " + lost + " / " + data.maxHp);
            mob.discard();
        }
    }

    /** Les renforts du boss, dans le donjon, sont des monstres de ce donjon. */
    private static void reinforcements(ServerLevel level, DungeonType t, InstanceData.Slot slot) {
        var o = slot.origin();
        var e = com.mmorpg.server.MobSpawner.spawnForCommand(level, t.boss, o.offset(0, 100, 20), t.level);
        check(e instanceof com.mmorpg.entity.boss.RpgBoss, "apparition du boss " + t.boss);
        var keys = com.mmorpg.entity.boss.BossFury.addKeys((com.mmorpg.entity.boss.RpgBoss) e, level);
        check(t.mobs.containsAll(keys), "renforts etrangers pour " + t.boss + " : " + keys);
        MMORPG.LOGGER.info("[DONJONS] {} : boss {}, renforts {}", t.id, t.boss, keys);
        e.discard();
    }

    private static void dungeon(ServerLevel level, DungeonType t) {
        var server = level.getServer();
        Blueprint bp = Blueprint.of(t);
        var p = net.neoforged.neoforge.common.util.FakePlayerFactory.get(level, new com.mojang.authlib.GameProfile(UUID.randomUUID(), "Donjons"));
        monsters(level, t, p);
        for (int diff = 0; diff < 3; diff++) {
            String pool = InstanceManager.pool(t, diff);
            long t0 = System.nanoTime();
            var slot = InstanceManager.allocate(server, pool, p.getUUID().toString());
            long built = (System.nanoTime() - t0) / 1_000_000;
            check(slot != null && slot.ready, "exemplaire construit");
            String group = InstanceManager.group(pool, slot);
            var trials = TrialData.get(server).inGroup(group);
            check(trials.size() == bp.meta.trials.size(), "epreuves enregistrees " + trials.size() + " sur " + bp.meta.trials.size() + ", groupe " + group + ", connues : " + TrialData.get(server).all().stream().map(TrialData.Trial::id).toList());
            int same = compare(level, slot, bp);
            if (diff == 0) reinforcements(level, t, slot);
            if (diff == 0) MMORPG.LOGGER.info("[DONJONS] {} construit en {} ms, {} blocs differents du plan (raccords), {} epreuves, {} salles", t.id, built, same, trials.size(), bp.meta.rooms.size());
            for (var e : bp.meta.chests) {
                check(level.getBlockEntity(Blueprint.at(slot.origin(), e.getAsJsonArray())) instanceof ChestBlockEntity c && !c.isEmpty(), "coffre vide en " + e);
            }
            check(bp.meta.runes.length == 3, "trois runes");
            if (diff == 0) pits(level, t, bp, slot);
            // chaque epreuve, plusieurs tirages : la solution calculee doit toujours gagner
            for (var trial : trials) {
                for (int n = 0; n < (diff == 0 ? DRAWS : 4); n++) {
                    TrialData.get(server).markUndone(trial.id());
                    var spec = TrialManager.spec(trial);
                    check(spec != null, "plan de " + trial.kind());
                    var live = Enigmes.create(level, trial, spec, t, 1000L * n + 17);
                    if (live == null) break;                                              // les combats et parcours n'ont qu'un tirage
                    live.arm();
                    live.solve(p);
                    check(live.over, trial.kind() + " « " + trial.title() + " » tirage " + n + " non resolu");
                }
                TrialData.get(server).markUndone(trial.id());
            }
            StyledDungeon.Job again = StyledDungeon.prepare(level, slot.origin(), t, diff);
            for (int i = 0; i < again.size(); i++) again.run(i);
            // la partie complete, dans l'ordre du plan
            p.setPos(slot.x + 0.5, slot.y, slot.z + 0.5);
            var meta = bp.meta;
            for (var trial : TrialData.get(server).inGroup(group)) {
                boolean ambush = trial.kind().equals(TrialData.AMBUSH);
                if (!ambush && trial.gate().size() == 6) check(!level.getBlockState(gate(trial)).isAir(), "herse fermee avant " + trial.title());
                boolean ok = TrialManager.debugSolve(level, trial.id(), p);
                check(ok, trial.kind() + " « " + trial.title() + " » non reussie");
                if (!ambush && trial.gate().size() == 6) check(level.getBlockState(gate(trial)).isAir(), "herse levee apres " + trial.title());
            }
            // le boss apparait au centre exact de sa salle, sans rien qui le gene
            BlockPos center = Blueprint.at(slot.origin(), meta.altar);
            check(level.getBlockState(center).getCollisionShape(level, center).isEmpty(), "centre de la salle du boss libre");
            var boss = com.mmorpg.entity.boss.BossManager.spawnBoss(level, com.mmorpg.entity.boss.BossManager.typeFor(t.boss), t.boss, center, "");
            check(boss != null && Math.hypot(boss.getX() - center.getX() - 0.5, boss.getZ() - center.getZ() - 0.5) < 0.1 && Math.abs(boss.getY() - center.getY()) < 1.1, "boss au centre de la salle : " + (boss == null ? "aucun" : boss.position()));
            boss.discard();
            BlockPos door = Blueprint.at(slot.origin(), meta.boss.g);
            check(level.getBlockState(door).isAir(), "grande porte ouverte");
            for (int[] lamp : meta.seals) check(level.getBlockState(Blueprint.at(slot.origin(), lamp)) == Blueprint.state(meta.boss.on), "lampes allumees");
            for (int i = 0; i < 3; i++) check(DungeonSecrets.touch(p, level, slot, Blueprint.at(slot.origin(), meta.runes[i])), "rune " + i);
            // remise a neuf : on retrouve exactement l'exemplaire du debut
            InstanceManager.release(server, pool, slot.owner);
            slot.owner = "";
            InstanceManager.resetSlot(server, slot);
            var next = InstanceManager.allocate(server, pool, UUID.randomUUID().toString());
            check(next == slot && slot.ready, "exemplaire reutilise");
            int now = compare(level, slot, bp);
            check(now == same, "remise a neuf : " + now + " blocs differents au lieu de " + same);
            check(TrialData.get(server).inGroup(group).stream().noneMatch(TrialData.Trial::done), "epreuves rearmees");
            check(!level.getBlockState(door).isAir(), "grande porte refermee");
            slot.owner = "";
        }
        MMORPG.LOGGER.info("[DONJONS] {} PASS", t.id);
    }

    /** Chute dans chaque vide du plan : retour au dernier sol sur (ici le depart du donjon). */
    private static void pits(ServerLevel level, DungeonType t, Blueprint bp, InstanceData.Slot slot) {
        final double[] to = new double[3];
        var p = new net.neoforged.neoforge.common.util.FakePlayer(level, new com.mojang.authlib.GameProfile(UUID.randomUUID(), "Chute")) {
            @Override public boolean teleportTo(ServerLevel l, double x, double y, double z, java.util.Set<net.minecraft.world.entity.Relative> rel, float yaw, float pitch, boolean reset) {
                to[0] = x; to[1] = y; to[2] = z; return true;       // la connexion d'un faux joueur ignore les teleportations
            }
        };
        BlockPos o = slot.origin(), start = Blueprint.at(o, bp.meta.spawn);
        p.setPos(start.getX() + 0.5, start.getY(), start.getZ() + 0.5);
        p.setOnGround(true);
        check(!PitRescue.check(level, p, bp, o, slot.x, slot.z), "depart hors des vides");
        int tried = 0, course = 0;
        for (int[] r : bp.meta.pits) {
            boolean found = false;
            for (int x = r[0]; x <= r[2] && !found; x++) for (int z = r[1]; z <= r[3] && !found; z++) {
                if (Course.covers(level, o.getX() + x + 0.5, o.getZ() + z + 0.5)) continue;
                found = true;
                to[0] = to[1] = to[2] = 0;
                p.setPos(o.getX() + x + 0.5, o.getY() - 1 + r[4] - 3, o.getZ() + z + 0.5);
                p.setOnGround(false);
                check(PitRescue.check(level, p, bp, o, slot.x, slot.z), "chute non rattrapee en " + x + "," + z);
                check(to[0] == start.getX() + 0.5 && to[1] == start.getY() && to[2] == start.getZ() + 0.5, "retour au sol sur");
            }
            if (found) tried++;
            else course++;
        }
        MMORPG.LOGGER.info("[DONJONS] {} vides : {} testes, {} dans un parcours", t.id, tried, course);
    }

    private static BlockPos gate(TrialData.Trial t) {
        return new BlockPos(t.gate().get(0), t.gate().get(1), t.gate().get(2));
    }

    /** Nombre de blocs du monde qui different du plan (murets et escaliers raccordes compris). */
    private static int compare(ServerLevel level, InstanceData.Slot slot, Blueprint bp) {
        short[] cells = bp.cells();
        int n = 0, i = 0;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int x = 0; x < bp.w; x++) for (int z = 0; z < bp.d; z++) for (int y = 0; y < bp.h; y++, i++) {
            if (cells[i] == 0) continue;
            if (level.getBlockState(p.set(slot.x + bp.x0 + x, slot.y - 1 + bp.y0 + y, slot.z + bp.z0 + z)) != bp.palette[cells[i]]) n++;
        }
        return n;
    }
}
