package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.feu.FlameCreature;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu commun de la famille de feu : modele construit a l'echelle 2 (32 texels par bloc) dessine a 0,5, couche
 * lumineuse (orbites, coeur et fissures d'ame) qui pulse et s'intensifie pendant la montee d'une attaque, mort animee sans bascule.
 */
public class FireCreatureRenderer<E extends FlameCreature> extends MobRenderer<E, FireCreatureRenderState, FireCreatureModel> {
    private final Identifier texture;
    private final int count;
    private final float scale;

    public FireCreatureRenderer(EntityRendererProvider.Context c, FireCreatureModel model, String key, int count, float shadow) {
        this(c, model, key, count, shadow, 0.5F);
    }

    /** scale : taille du modele (0,5 = 1 px du modele pour 1/32 de bloc). */
    public FireCreatureRenderer(EntityRendererProvider.Context c, FireCreatureModel model, String key, int count, float shadow, float scale) {
        super(c, model, shadow);
        this.scale = scale;
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 30.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.12F) + 0.25F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public FireCreatureRenderState createRenderState() {
        return new FireCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, FireCreatureRenderState s, float partial) {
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
    protected void scale(FireCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(scale, scale, scale);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(FireCreatureRenderState state) {
        return texture;
    }
}
