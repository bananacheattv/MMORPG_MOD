package com.mmorpg.client.model.pallastre;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.pallastre.PallastreAnims;
import com.mmorpg.entity.pallastre.PallastreEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu du Pallastre. Le modele est construit a l'echelle 2 (32 texels par bloc) et dessine a l'echelle 0,5 ;
 * les cristaux, les yeux et la poche d'acide sont dans une couche lumineuse qui pulse et s'intensifie pendant la charge.
 */
public class PallastreRenderer extends MobRenderer<PallastreEntity, PallastreRenderState, PallastreEntityModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/pallastre/pallastre.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/pallastre/pallastre_emissive.png");

    public PallastreRenderer(EntityRendererProvider.Context c) {
        super(c, new PallastreEntityModel(c.bakeLayer(PallastreModel.LAYER)), 0.9F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 30.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.12F) + 0.25F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public PallastreRenderState createRenderState() {
        return new PallastreRenderState();
    }

    @Override
    public void extractRenderState(PallastreEntity e, PallastreRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < PallastreAnims.COUNT; i++) s.anims[i].copyFrom(e.anims[i]);
        float charge = 0.0F;
        if (e.anims[PallastreAnims.CRACHAT_CHARGE].isStarted()) {
            float ms = e.anims[PallastreAnims.CRACHAT_CHARGE].getTimeInMillis(s.ageInTicks);
            charge = ms < 1100 ? ms / 1100.0F : Math.max(0.0F, 1.0F - (ms - 1100) / 400.0F);
        }
        s.charge = charge;
        s.hasRedOverlay = e.hurtTime > 0;          // pas de teinte rouge pendant toute l'animation de mort
    }

    @Override
    protected void scale(PallastreRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F, 0.5F, 0.5F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;                               // la mort est animee : pas de bascule sur le cote
    }

    @Override
    public Identifier getTextureLocation(PallastreRenderState state) {
        return TEXTURE;
    }
}
