package com.mmorpg.item;

import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** Baguette de l'atelier d'architecte : les clics sont interceptes cote client (ArchitectClient) ; ici, elle ne casse ni ne pose rien. */
public final class ArchitectWandItem extends Item {
    public ArchitectWandItem(Properties properties) { super(properties.stacksTo(1)); }
    @Override public InteractionResult use(Level level, Player player, InteractionHand hand) { return InteractionResult.FAIL; }
    @Override public InteractionResult useOn(UseOnContext context) { return InteractionResult.FAIL; }
    @Override public boolean canDestroyBlock(ItemStack stack, BlockState state, Level level, BlockPos pos, LivingEntity user) { return false; }
}
