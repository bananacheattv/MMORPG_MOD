package com.mmorpg.item;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** Outil du donjon de setup : clic droit en l'air = menu ; les clics sur les blocs sont traites par {@code DungeonPlacements}. */
public final class DungeonToolItem extends Item {
    public DungeonToolItem(Properties properties) { super(properties.stacksTo(1)); }
    @Override public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer p) com.mmorpg.dungeon.DungeonPlacements.open(p, false);
        return InteractionResult.SUCCESS;
    }
    @Override public boolean canDestroyBlock(ItemStack stack, BlockState state, Level level, BlockPos pos, LivingEntity user) { return false; }
}
