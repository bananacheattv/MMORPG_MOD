package com.mmorpg.client.model.gobelin;

import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.gobelin.GoblinHazardEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.util.Mth;

/**
 * Zones au sol des gobelins.
 * <ul>
 *   <li>Fumee : disque sombre violace au sol et anneau qui pulse (les volutes sont des particules).</li>
 * </ul>
 */
public class GoblinHazardRenderer extends EntityRenderer<GoblinHazardEntity, GoblinHazardRenderer.State> {
    private static final int SHADOW = 0x6A3CB0, DARK = 0x2A1640;

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float radius, age;
    }

    public GoblinHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(GoblinHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(GoblinHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == GoblinHazardEntity.SMOKE) smoke(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void smoke(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius;
        float a = Mth.clamp(t / 6.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        if (a <= 0.01F) return;
        float grow = 0.5F + 0.5F * FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
        float pulse = 0.8F + 0.2F * Mth.sin(t * 0.25F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.4F * grow, 0, FxDraw.colA(DARK, 0.75F * a));
            FxDraw.ground(b, p, 0, 0.8F, 0, r * 1.2F * grow, t * 0.01F, FxDraw.colA(DARK, 0.35F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * grow, -t * 0.02F, FxDraw.col(SHADOW, 0.45F * a * pulse)));
    }
}
