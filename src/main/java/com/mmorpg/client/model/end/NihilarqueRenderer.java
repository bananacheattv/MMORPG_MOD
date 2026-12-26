package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.end.NihilarqueAnims;
import com.mmorpg.entity.end.NihilarqueEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu de Nihilarque (boss final de la famille de l'End) : colosse a l'echelle {@link NihilarqueEntity#RENDER_SCALE},
 * animations lues dans celles du boss, couche lumineuse (yeux, coeur, halo, lames) qui s'avive pendant la montee des
 * attaques et quand le coeur est expose, ailes de cristal visibles seulement dans sa derniere forme, et pendant l'egide
 * une enveloppe d'energie tourbillonnante (meme principe que l'armure du Wither) teintee de neant.
 */
public class NihilarqueRenderer extends MobRenderer<NihilarqueEntity, EndCreatureRenderState, EndCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/nihilarque/nihilarque.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/nihilarque/nihilarque_emissive.png");
    private static final Identifier SWIRL = Identifier.withDefaultNamespace("textures/entity/wither/wither_armor.png");

    public NihilarqueRenderer(EntityRendererProvider.Context c) {
        super(c, new Model(c.bakeLayer(NihilarqueModel.LAYER)), 4.0F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 65.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
        this.addLayer(new Aegis(this));
    }

    /** Modele commun de la famille + ailes cachees tant que la derniere forme n'est pas atteinte. */
    static final class Model extends EndCreatureModel {
        private final ModelPart wings;

        Model(ModelPart root) {
            super(root, NihilarqueModel.animations(), NihilarqueAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "tete", 0.3F);
            this.wings = root.createPartLookup().apply("ailes");
        }

        @Override
        public void setupAnim(EndCreatureRenderState s) {
            super.setupAnim(s);
            if (wings != null) wings.visible = s.alt;
        }
    }

    /** Enveloppe d'energie de l'egide (invulnerable). */
    static final class Aegis extends RenderLayer<EndCreatureRenderState, EndCreatureModel> {
        Aegis(RenderLayerParent<EndCreatureRenderState, EndCreatureModel> parent) {
            super(parent);
        }

        @Override
        public void submit(PoseStack pose, SubmitNodeCollector collector, int light, EndCreatureRenderState s, float yRot, float xRot) {
            if (!s.shield) return;
            float t = s.ageInTicks;
            pose.pushPose();
            pose.translate(0.0F, 0.2F, 0.0F);
            pose.scale(1.05F, 1.03F, 1.05F);
            collector.order(1).submitModel(this.getParentModel(), s, pose, RenderTypes.energySwirl(SWIRL, Mth.cos(t * 0.02F) * 3.0F % 1.0F, t * 0.012F % 1.0F),
                    light, OverlayTexture.NO_OVERLAY, 0xFFB04EE6, null, s.outlineColor);
            pose.popPose();
        }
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
        if (e.mode() == NihilarqueEntity.COLLAPSE) charge = Math.max(charge, 0.7F + 0.3F * Mth.sin(s.ageInTicks * 0.3F));
        if (e.tickCount - e.heartPulse < 6) charge = 1.0F;
        s.charge = charge;
        s.alt = e.finalForm();
        s.shield = e.shielded();
        s.hasRedOverlay = e.hurtTime > 0 && e.mode() != NihilarqueEntity.COLLAPSE;   // le coeur flashe a la place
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
