package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.end.NihilarqueAnims;
import com.mmorpg.entity.end.NihilarqueEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu de Nihilarque (boss de la famille de l'End) : meme modele anime generique que la famille, animations lues dans
 * celles du boss ({@code RpgBoss.animStates}), couche lumineuse (yeux, coeur, halo, lame) qui s'avive pendant la montee
 * des attaques et s'eteint a la mort.
 */
public class NihilarqueRenderer extends MobRenderer<NihilarqueEntity, EndCreatureRenderState, EndCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/nihilarque/nihilarque.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/nihilarque/nihilarque_emissive.png");

    public NihilarqueRenderer(EntityRendererProvider.Context c) {
        super(c, new EndCreatureModel(c.bakeLayer(NihilarqueModel.LAYER), NihilarqueModel.animations(), NihilarqueAnims.LENGTH_TICKS,
                EndCreatureModel.Move.WALK, "tete", 0.35F), 1.8F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 55.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public EndCreatureRenderState createRenderState() {
        return new EndCreatureRenderState(NihilarqueAnims.COUNT);
    }

    @Override
    public void extractRenderState(NihilarqueEntity e, EndCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < NihilarqueAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, NihilarqueAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(EndCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(NihilarqueEntity.RENDER_SCALE, NihilarqueEntity.RENDER_SCALE, NihilarqueEntity.RENDER_SCALE);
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
