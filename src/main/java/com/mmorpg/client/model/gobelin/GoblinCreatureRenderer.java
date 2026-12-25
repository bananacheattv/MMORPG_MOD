package com.mmorpg.client.model.gobelin;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.gobelin.GoblinCreature;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu commun de la famille des gobelins : modele construit a l'echelle 2 (32 texels par bloc) dessine a 'size'
 * (0,5 = taille du modele), couche lumineuse (yeux, braises, runes) qui pulse et s'intensifie pendant la montee d'une
 * attaque, mort animee sans bascule.
 */
public class GoblinCreatureRenderer<E extends GoblinCreature> extends MobRenderer<E, GoblinCreatureRenderState, GoblinCreatureModel> {
    private final Identifier texture;
    private final int count;
    private final float size;

    public GoblinCreatureRenderer(EntityRendererProvider.Context c, GoblinCreatureModel model, String key, int count, float shadow, float size) {
        super(c, model, shadow);
        this.size = size;
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 30.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.12F) + 0.25F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public GoblinCreatureRenderState createRenderState() {
        return new GoblinCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, GoblinCreatureRenderState s, float partial) {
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
    protected void scale(GoblinCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(size, size, size);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(GoblinCreatureRenderState state) {
        return texture;
    }
}
