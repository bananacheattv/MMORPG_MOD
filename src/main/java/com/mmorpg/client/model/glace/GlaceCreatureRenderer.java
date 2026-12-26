package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.glace.FrostCreature;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu commun de la famille des glaces : modele construit a l'echelle 2 (32 texels par bloc) dessine a 0,5, couche
 * lumineuse (yeux, cristaux et givre) qui pulse et s'intensifie pendant la montee d'une attaque, mort animee sans bascule.
 */
public class GlaceCreatureRenderer<E extends FrostCreature> extends MobRenderer<E, GlaceCreatureRenderState, GlaceCreatureModel> {
    private final Identifier texture;
    private final int count;
    private final float scale;

    public GlaceCreatureRenderer(EntityRendererProvider.Context c, GlaceCreatureModel model, String key, int count, float shadow) {
        this(c, model, key, count, shadow, 1.0F);
    }

    /** scale : agrandissement du modele (1 = taille de l'atelier). */
    public GlaceCreatureRenderer(EntityRendererProvider.Context c, GlaceCreatureModel model, String key, int count, float shadow, float scale) {
        super(c, model, shadow);
        this.scale = scale;
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.min(1.0F, 0.75F + state.deathTime / 25.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.12F) + 0.25F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public GlaceCreatureRenderState createRenderState() {
        return new GlaceCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, GlaceCreatureRenderState s, float partial) {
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
        if (e.isInvisible()) {                                  // cache sous la neige : ni ombre ni corps
            s.shadowRadius = 0.0F;
            s.shadowPieces.clear();
        }
    }

    @Override
    protected void scale(GlaceCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F * scale, 0.5F * scale, 0.5F * scale);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(GlaceCreatureRenderState state) {
        return texture;
    }
}
