package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.desert.PharaosAnims;
import com.mmorpg.entity.desert.PharaosEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu de Pharaos (boss de la famille des squelettes du desert) : meme modele anime generique que la famille, animations lues
 * dans celles du boss ({@code RpgBoss.animStates}), couche lumineuse (masque, ame, disque solaire) qui s'embrase pendant la
 * montee des attaques et s'eteint a la mort.
 */
public class PharaosRenderer extends MobRenderer<PharaosEntity, DesertCreatureRenderState, DesertCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/pharaos/pharaos.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/pharaos/pharaos_emissive.png");

    public PharaosRenderer(EntityRendererProvider.Context c) {
        super(c, new DesertCreatureModel(c.bakeLayer(PharaosModel.LAYER), PharaosModel.animations(), PharaosAnims.LENGTH_TICKS,
                DesertCreatureModel.Move.WALK, "tete", 0.35F), 1.0F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 50.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public DesertCreatureRenderState createRenderState() {
        return new DesertCreatureRenderState(PharaosAnims.COUNT);
    }

    @Override
    public void extractRenderState(PharaosEntity e, DesertCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < PharaosAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, PharaosAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(DesertCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F, 0.5F, 0.5F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(DesertCreatureRenderState state) {
        return TEXTURE;
    }
}
