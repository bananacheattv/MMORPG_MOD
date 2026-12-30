package com.mmorpg.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Voile lumineux d'un portail de donjon : traversable, incassable en survie, une teinte par donjon (ordre de DungeonType).
 * Pose et retire uniquement par les portails (AdventurePortals) ; aucun objet.
 */
public class VeilBlock extends Block {
    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
    public static final IntegerProperty TEINTE = IntegerProperty.create("teinte", 0, 19);
    private static final VoxelShape X = Block.box(0, 0, 6, 16, 16, 10), Z = Block.box(6, 0, 0, 10, 16, 16);

    public VeilBlock(Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(AXIS, Direction.Axis.X).setValue(TEINTE, 0));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(AXIS, TEINTE); }

    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return s.getValue(AXIS) == Direction.Axis.X ? X : Z; }

    @Override protected VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return Shapes.empty(); }

    /** Couleur RVB du donjon de cette teinte. */
    public static int color(BlockState s) {
        var types = com.mmorpg.world.DungeonBuilder.DungeonType.values();
        return types[Math.min(types.length - 1, s.getValue(TEINTE))].color;
    }

    @Override
    public void animateTick(BlockState s, Level level, BlockPos pos, RandomSource r) {
        boolean x = s.getValue(AXIS) == Direction.Axis.X;
        int c = color(s);
        for (int i = 0; i < 2; i++) {
            double a = pos.getX() + (x ? r.nextDouble() : .5 + (r.nextDouble() - .5) * .6), b = pos.getY() + r.nextDouble(), z = pos.getZ() + (x ? .5 + (r.nextDouble() - .5) * .6 : r.nextDouble());
            level.addParticle(new DustParticleOptions(r.nextInt(3) == 0 ? 0xFFFFFF : c, .7f + r.nextFloat() * .5f), a, b, z, 0, .02 + r.nextDouble() * .03, 0);
        }
        if (r.nextInt(160) == 0) level.playLocalSound(pos.getX() + .5, pos.getY() + .5, pos.getZ() + .5, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, .35f, .6f + r.nextFloat() * .4f, false);
    }
}
