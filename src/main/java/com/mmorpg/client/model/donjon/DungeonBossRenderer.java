package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.end.EndCreatureModel;
import com.mmorpg.client.model.end.EndCreatureRenderState;
import com.mmorpg.entity.donjon.DungeonBoss;
import com.mojang.blaze3d.vertex.PoseStack;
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
 * Rendu commun des boss de donjon : modele anime (construit a l'echelle 2, dessine a {@code scale}), animations lues dans
 * celles du boss, couche lumineuse qui pulse, s'avive pendant la montee des attaques et s'eteint a la mort, et, tant que la
 * barre du boss est « protegee », une enveloppe d'energie tourbillonnante a sa couleur.
 */
public class DungeonBossRenderer<E extends DungeonBoss> extends MobRenderer<E, EndCreatureRenderState, EndCreatureModel> {
    private static final Identifier SWIRL = Identifier.withDefaultNamespace("textures/entity/wither/wither_armor.png");
    private final Identifier texture;
    private final int count;
    private final float scale;

    public DungeonBossRenderer(EntityRendererProvider.Context c, EndCreatureModel model, String key, int count, float scale, float shadow,
                               int deathTicks, int shieldColor) {
        super(c, model, shadow);
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        this.scale = scale;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / (float) deathTicks)
                        : Mth.clamp(0.72F + 0.12F * Mth.sin(age * 0.1F) + 0.3F * state.charge
                        + (state.shield ? 0.2F * Mth.sin(age * 0.45F) + 0.15F : 0.0F), 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
        this.addLayer(new Shield(this, 0xFF000000 | shieldColor));
    }

    /** Effet dessine en plus du modele, dans le repere de l'entite (pieds, non tourne). */
    public interface Extra {
        void draw(EndCreatureRenderState s, PoseStack ps, SubmitNodeCollector out);
    }

    private Extra extra;

    public DungeonBossRenderer<E> withExtra(Extra extra) {
        this.extra = extra;
        return this;
    }

    @Override
    public void submit(EndCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, net.minecraft.client.renderer.state.level.CameraRenderState camera) {
        super.submit(s, ps, out, camera);
        if (extra != null && !s.hidden && s.deathTime == 0) extra.draw(s, ps, out);
    }

    /** Enveloppe d'energie (barriere levee : invulnerable). */
    static final class Shield extends RenderLayer<EndCreatureRenderState, EndCreatureModel> {
        private final int color;

        Shield(RenderLayerParent<EndCreatureRenderState, EndCreatureModel> parent, int color) {
            super(parent);
            this.color = color;
        }

        @Override
        public void submit(PoseStack pose, SubmitNodeCollector collector, int light, EndCreatureRenderState s, float yRot, float xRot) {
            if (!s.shield || s.deathTime > 0) return;
            float t = s.ageInTicks;
            pose.pushPose();
            pose.translate(0.0F, 0.15F, 0.0F);
            pose.scale(1.06F, 1.04F, 1.06F);
            collector.order(1).submitModel(this.getParentModel(), s, pose, RenderTypes.energySwirl(SWIRL, Mth.cos(t * 0.02F) * 3.0F % 1.0F, t * 0.012F % 1.0F),
                    light, OverlayTexture.NO_OVERLAY, color, null, s.outlineColor);
            pose.popPose();
        }
    }

    @Override
    public EndCreatureRenderState createRenderState() {
        return new EndCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(E e, EndCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        boolean started = false;
        for (int i = 0; i < count; i++) {
            s.anims[i].copyFrom(e.animStates[i]);
            started |= e.animStates[i].isStarted();
        }
        // le serveur lance l'animation d'apparition au 3e tick : avant, le boss serait visible un instant en pose de repos
        s.hidden = !started && e.tickCount < 12 && e.deathTime == 0;
        if (s.hidden) {
            s.shadowPieces.clear();
            s.shadowRadius = 0.0F;
        }
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, e.strikeTicks(a)) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.shield = e.barShielded();
        s.hasRedOverlay = e.hurtTime > 0 && !s.shield;
    }

    @Override
    protected void scale(EndCreatureRenderState state, PoseStack poseStack) {
        float k = state.hidden ? 0.0001F : scale;
        poseStack.scale(k, k, k);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(EndCreatureRenderState state) {
        return texture;
    }
}
