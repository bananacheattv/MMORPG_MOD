package com.mmorpg.client.model.acide;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.acide.AcidCreature;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu commun de la famille du Pallastre : modele construit a l'echelle 2 (32 texels par bloc) dessine a 0,5, couche
 * lumineuse (cristaux, yeux, acide) qui pulse et s'intensifie pendant la montee d'une attaque, mort animee sans bascule.
 */
public class AcidCreatureRenderer<E extends AcidCreature> extends MobRenderer<E, AcidCreatureRenderState, AcidCreatureModel> {
    private final Identifier texture;
    private final int count;

    public AcidCreatureRenderer(EntityRendererProvider.Context c, AcidCreatureModel model, String key, int count, float shadow) {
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
    public AcidCreatureRenderState createRenderState() {
        return new AcidCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, AcidCreatureRenderState s, float partial) {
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
        if (s.isInvisible) {             // sous terre (Fouir du Scolastre) : ni corps, ni couche lumineuse, ni ombre
            s.shadowRadius = 0.0F;
            s.shadowPieces.clear();
        }
    }

    @Override
    public void submit(AcidCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (!s.isInvisible) super.submit(s, ps, out, camera);
    }

    @Override
    protected void scale(AcidCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F, 0.5F, 0.5F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(AcidCreatureRenderState state) {
        return texture;
    }
}
