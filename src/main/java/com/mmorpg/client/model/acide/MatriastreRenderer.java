package com.mmorpg.client.model.acide;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.acide.MatriastreAnims;
import com.mmorpg.entity.acide.MatriastreEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu de la Matriastre (boss de la famille du Pallastre) : meme modele anime generique que la famille, animations lues
 * dans celles du boss ({@code RpgBoss.animStates}), couche lumineuse qui s'embrase pendant la montee des attaques.
 */
public class MatriastreRenderer extends MobRenderer<MatriastreEntity, AcidCreatureRenderState, AcidCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/matriastre/matriastre.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/matriastre/matriastre_emissive.png");

    public MatriastreRenderer(EntityRendererProvider.Context c) {
        super(c, new AcidCreatureModel(c.bakeLayer(MatriastreModel.LAYER), MatriastreModel.animations(), MatriastreAnims.LENGTH_TICKS,
                AcidCreatureModel.Move.WALK, "tete", 0.35F), 1.6F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 50.0F)
                        : Mth.clamp(0.72F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public AcidCreatureRenderState createRenderState() {
        return new AcidCreatureRenderState(MatriastreAnims.COUNT);
    }

    @Override
    public void extractRenderState(MatriastreEntity e, AcidCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < MatriastreAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, MatriastreAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(AcidCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(MatriastreEntity.RENDER_SCALE, MatriastreEntity.RENDER_SCALE, MatriastreEntity.RENDER_SCALE);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(AcidCreatureRenderState state) {
        return TEXTURE;
    }
}
