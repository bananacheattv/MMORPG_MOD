package com.mmorpg.server;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.MountEntity;
import com.mmorpg.mount.MountType;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.PlayerData;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

@EventBusSubscriber(modid = MMORPG.MODID)
public final class DevMountChecks {
    private static boolean done;
    @SubscribeEvent public static void tick(PlayerTickEvent.Post event) {
        if (done || !Boolean.getBoolean("mmorpg.checkMounts") || !(event.getEntity() instanceof ServerPlayer p) || p.tickCount < 100 || !p.onGround()) return;
        done = true;
        var d = RpgPlayers.get(p); var snapshot = d.save();
        var inventory = p.getInventory();
        var items = new net.minecraft.world.item.ItemStack[inventory.getContainerSize()];
        for (int i = 0; i < items.length; i++) items[i] = inventory.getItem(i).copy();
        long cooldown = d.nextMountTick;
        try {
            var shown = new MountEntity(com.mmorpg.registry.ModEntities.MOUNTS.get(MountType.SANGLIER).get(), p.level());
            shown.setDisplay(); shown.snapTo(p.getX() + 3, p.getY(), p.getZ(), 0, 0); p.level().addFreshEntity(shown);
            check(shown.shouldBeSaved() && shown.isNoAi() && shown.isDisplay(), "display flags");
            for (int i = 0; i < 60; i++) shown.tick();
            check(!shown.isRemoved(), "display survives without owner");
            check(!shown.hurtServer((net.minecraft.server.level.ServerLevel) p.level(), p.level().damageSources().generic(), 10) && shown.getHealth() == shown.getMaxHealth(), "display invulnerable");
            check(!p.startRiding(shown), "display not rideable");
            shown.discard();
            MMORPG.LOGGER.info("[CODEX CHECKS] MOUNT DISPLAY PASS");
            MountManager.despawn(p); d.mounts.clear(); d.nextMountTick = 0;
            for (int i = 0; i < items.length; i++) inventory.setItem(i, net.minecraft.world.item.ItemStack.EMPTY);
            d.playerClass = PlayerClass.GUERRIER; d.level = 1; d.gold = 10000;
            check(!MountManager.unlock(p, "sanglier") && d.gold == 10000, "no gold purchase");
            d.level = 100;
            check(MountManager.grant(p, com.mmorpg.mount.MountType.SANGLIER), "seal grant");
            check(!MountManager.grant(p, com.mmorpg.mount.MountType.SANGLIER) && d.gold == 10000, "no double grant");
            var saved = new PlayerData(); saved.load(d.save());
            check(saved.mounts.contains("sanglier"), "persistence");
            check(!MountManager.summon(p, "felin_vide"), "unowned summon denied");
            check(MountManager.summon(p, "sanglier"), "summon on solid ground");
            var entity = (MountEntity) p.level().getEntity(d.mountEntity);
            check(entity != null && entity.isSaddled(), "saddle included");
            var pig = net.minecraft.world.entity.EntityTypes.PIG.create(p.level(), net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            check(pig != null && !pig.startRiding(entity), "foreign rider denied");
            check(entity.canSprint(), "mount allows sprint");
            float walk = entity.getRiddenSpeed(p);
            p.setSprinting(true);
            check(entity.getRiddenSpeed(p) > walk * 1.3f, "sprint speeds up mount");
            p.setSprinting(false);
            check(p.getVehicle() == entity && entity.getControllingPassenger() == p, "summon mounts owner who steers");
            p.stopRiding();
            check(!MountManager.summon(p, "sanglier"), "summon cooldown");
            MountManager.despawn(p);
            check(entity.isRemoved() && d.mountEntity == null && d.activeMount.isEmpty(), "dismissal cleanup");
            MMORPG.LOGGER.info("[CODEX CHECKS] MOUNTS PASS: level, gold, purchase, persistence, ownership, riding, cooldown, cleanup, display");
        } finally {
            for (int i = 0; i < items.length; i++) inventory.setItem(i, items[i]);
            MountManager.despawn(p); d.load(snapshot); d.nextMountTick = cooldown; RpgPlayers.recomputeAndSync(p);
        }
    }
    private static void check(boolean b, String label) { if (!b) throw new IllegalStateException("Mount check: " + label); }
}
