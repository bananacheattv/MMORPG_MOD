package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.feu.VolcarionAnims;
import com.mmorpg.entity.feu.VolcarionEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu de Volcarion (boss de la famille de feu) : meme modele anime generique que la famille, animations lues dans celles
 * du boss ({@code RpgBoss.animStates}), couche lumineuse (coeur, veines, flammes) qui s'embrase pendant la montee des
 * attaques et s'eteint a la mort.
 */
public class VolcarionRenderer extends MobRenderer<VolcarionEntity, FireCreatureRenderState, FireCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/volcarion/volcarion.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/volcarion/volcarion_emissive.png");

    public VolcarionRenderer(EntityRendererProvider.Context c) {
        super(c, new FireCreatureModel(c.bakeLayer(VolcarionModel.LAYER), VolcarionModel.animations(), VolcarionAnims.LENGTH_TICKS,
                FireCreatureModel.Move.WALK, "tete", 0.35F), 2.0F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 55.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public FireCreatureRenderState createRenderState() {
        return new FireCreatureRenderState(VolcarionAnims.COUNT);
    }

    @Override
    public void extractRenderState(VolcarionEntity e, FireCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < VolcarionAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, VolcarionAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(FireCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(VolcarionEntity.RENDER_SCALE, VolcarionEntity.RENDER_SCALE, VolcarionEntity.RENDER_SCALE);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(FireCreatureRenderState state) {
        return TEXTURE;
    }
}
