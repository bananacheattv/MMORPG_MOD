package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.glace.BorealisAnims;
import com.mmorpg.entity.glace.BorealisEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Rendu de Borealis (boss de la famille des glaces) : modele anime commun de la famille (animations lues dans celles du boss,
 * {@code RpgBoss.animStates}), couche lumineuse (cristaux, defenses, yeux) qui s'embrase pendant la montee des attaques et
 * s'eteint a la mort, souffle glace du barrissement (cone de brume et de vent qui jaillit de la trompe).
 */
public class BorealisRenderer extends MobRenderer<BorealisEntity, GlaceCreatureRenderState, GlaceCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/borealis/borealis.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/borealis/borealis_emissive.png");
    private static final Identifier AURORA = MMORPG.id("textures/entity/harfangel/aurore.png");
    private static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF;

    public BorealisRenderer(EntityRendererProvider.Context c) {
        super(c, new GlaceCreatureModel(c.bakeLayer(BorealisModel.LAYER), BorealisModel.animations(), BorealisAnims.LENGTH_TICKS,
                GlaceCreatureModel.Move.WALK, "tete", 0.3F), 2.2F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 60.0F)
                        : Mth.clamp(0.75F + 0.12F * Mth.sin(age * 0.09F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public GlaceCreatureRenderState createRenderState() {
        return new GlaceCreatureRenderState(BorealisAnims.COUNT);
    }

    @Override
    public void extractRenderState(BorealisEntity e, GlaceCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < BorealisAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F, fx = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, BorealisAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
            if (a == BorealisAnims.BARRISSEMENT) {
                float b = strike + BorealisEntity.BLAST_TICKS * 50.0F;
                if (ms > strike - 60 && ms < b + 250) fx = Mth.clamp((ms - strike + 60) / 160.0F, 0.0F, 1.0F) * Mth.clamp((b + 250 - ms) / 300.0F, 0.0F, 1.0F);
            }
        }
        s.charge = charge;
        s.fx = fx;
        s.bodyYaw = Mth.lerp(partial, e.yBodyRotO, e.yBodyRot);
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    public void submit(GlaceCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        super.submit(s, ps, out, camera);
        if (s.fx <= 0.0F || s.deathTime > 0.0F) return;
        float k = s.fx, t = s.ageInTicks, sc = BorealisEntity.RENDER_SCALE / 0.5F;
        float yaw = s.bodyYaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Quaternionf cam = camera.orientation;
        float ox = fx * 1.75F * sc, oy = 1.2F * sc, oz = fz * 1.75F * sc;
        float range = (float) BorealisEntity.BLAST_RANGE;
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 22; i++) {                    // bouffees de blizzard qui avancent le long du cone
                float d = ((i / 22.0F + t * 0.08F) % 1.0F) * range;
                float size = 0.5F + d * 0.48F, a = k * 0.8F * (1.0F - d / (range * 1.08F));
                float wob = Mth.sin(t * 0.6F + i * 2.3F) * d * 0.12F;
                FxDraw.billboard(b, p, cam, ox + fx * d - fz * wob, oy - d * 0.17F, oz + fz * d + fx * wob, size, t * 0.1F + i,
                        FxDraw.colA(i % 2 == 0 ? 0xB8E6FA : FROST, a));
            }
            FxDraw.billboard(b, p, cam, ox, oy, oz, 1.0F, 0, FxDraw.colA(PALE, 0.85F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(AURORA), (p, b) -> {
            for (int i = 0; i < 14; i++) {                    // traits de vent glace
                float ph = (i * 0.37F + t * 0.12F) % 1.0F, sp = (i - 6.5F) * 0.075F;
                float dx = fx * Mth.cos(sp) - fz * Mth.sin(sp), dz = fz * Mth.cos(sp) + fx * Mth.sin(sp);
                float d0 = ph * range * 0.85F, d1 = d0 + 2.2F, h = (i % 3 - 1) * 0.3F;
                FxDraw.ribbon(b, p, cam, new Vector3f(ox + dx * d1, oy - d1 * 0.17F + h, oz + dz * d1), new Vector3f(ox + dx * d0, oy - d0 * 0.17F + h, oz + dz * d0),
                        0.12F, 0.3F, 0, 1, FxDraw.colA(0x8FD0F0, k * (1.0F - ph)), FxDraw.colA(PALE, k * (1.0F - ph)));
            }
        });
    }

    @Override
    protected void scale(GlaceCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(BorealisEntity.RENDER_SCALE, BorealisEntity.RENDER_SCALE, BorealisEntity.RENDER_SCALE);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(GlaceCreatureRenderState state) {
        return TEXTURE;
    }
}
