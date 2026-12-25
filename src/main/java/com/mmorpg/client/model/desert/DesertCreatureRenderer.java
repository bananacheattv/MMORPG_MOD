package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.desert.BoneCreature;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu commun de la famille des squelettes du desert : modele construit a l'echelle 2 (32 texels par bloc) dessine a 0,5, couche
 * lumineuse (orbites, coeur et fissures d'ame) qui pulse et s'intensifie pendant la montee d'une attaque, mort animee sans bascule.
 */
public class DesertCreatureRenderer<E extends BoneCreature> extends MobRenderer<E, DesertCreatureRenderState, DesertCreatureModel> {
    private final Identifier texture;
    private final int count;

    public DesertCreatureRenderer(EntityRendererProvider.Context c, DesertCreatureModel model, String key, int count, float shadow) {
        super(c, model, shadow);
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 30.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.12F) + 0.25F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public DesertCreatureRenderState createRenderState() {
        return new DesertCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, DesertCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < count; i++) s.anims[i].copyFrom(e.anims[i]);
        s.alert = e.alert();
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.anims[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, e.strikeTick(a)) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 400.0F);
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
        return texture;
    }
}
