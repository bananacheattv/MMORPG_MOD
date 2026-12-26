package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.end.EndCreatureModel;
import com.mmorpg.client.model.end.EndCreatureRenderState;
import com.mmorpg.entity.donjon.DungeonWeakPoint;
import com.mmorpg.entity.donjon.PyloneGeodeAnims;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu des points faibles des boss de donjon. Aspect {@link DungeonWeakPoint#GEODE_PYLON} : cristal resonnant de Geodrax
 * (modele anime art/boss_donjons/pylone_geode : surgit du sol, tremble a chaque coup, se brise) dont la lueur s'emballe a
 * mesure qu'il se fissure.
 */
public class DungeonWeakPointRenderer extends MobRenderer<DungeonWeakPoint, EndCreatureRenderState, EndCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/pylone_geode/pylone_geode.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/pylone_geode/pylone_geode_emissive.png");

    public DungeonWeakPointRenderer(EntityRendererProvider.Context c) {
        super(c, new EndCreatureModel(c.bakeLayer(PyloneGeodeModel.LAYER), PyloneGeodeModel.animations(), PyloneGeodeAnims.LENGTH_TICKS,
                EndCreatureModel.Move.WALK, "racine", 0.0F), 0.7F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 15.0F)
                        : Mth.clamp(0.7F + 0.3F * state.charge * Mth.sin(age * (0.2F + state.charge * 0.8F)) + 0.2F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public EndCreatureRenderState createRenderState() {
        return new EndCreatureRenderState(PyloneGeodeAnims.COUNT);
    }

    @Override
    public void extractRenderState(DungeonWeakPoint e, EndCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < PyloneGeodeAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        s.charge = e.damageFraction();
        s.deathTime = e.broken() ? e.brokenTicks() + partial : 0.0F;
        s.hasRedOverlay = false;
        s.walkAnimationSpeed = 0.0F;
    }

    @Override
    protected void scale(EndCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F, 0.5F, 0.5F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(EndCreatureRenderState state) {
        return TEXTURE;
    }
}
