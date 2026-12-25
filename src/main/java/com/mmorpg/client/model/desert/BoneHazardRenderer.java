package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.desert.BoneHazardEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Zones au sol de la famille des squelettes du desert.
 * <ul>
 *   <li>Hurlement : anneau d'ame a crocs (texture) qui s'elargit avec le front de l'onde, mur d'ame translucide sur le
 *       front, echo plus pale derriere, disque qui s'eteint.</li>
 * </ul>
 */
public class BoneHazardRenderer extends EntityRenderer<BoneHazardEntity, BoneHazardRenderer.State> {
    private static final Identifier HOWL = MMORPG.id("textures/entity/chacalos/onde.png");
    private static final int SOUL = 0x3CC9BB, PALE = 0x8AF0E2;

    public static class State extends EntityRenderState {
        int kind, life;
        float radius, age;
    }

    public BoneHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(BoneHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(BoneHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == BoneHazardEntity.HOWL) howl(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void howl(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, front = BoneHazardEntity.howlFront(t, s.radius);
        float k = Mth.clamp(t / BoneHazardEntity.HOWL_TICKS, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F) * (1.0F - 0.55F * k);
        if (fade <= 0.01F) return;
        float echo = BoneHazardEntity.howlFront(Math.max(0, t - 4), s.radius);
        out.submitCustomGeometry(ps, FxDraw.additive(HOWL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, front, t * 0.04F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, echo, -t * 0.03F, FxDraw.col(SOUL, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, front * 1.05F, 0, FxDraw.col(SOUL, 0.35F * fade * (1.0F - k))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, front * 0.92F, 0.9F * (1.0F - 0.5F * k), 28, t * 0.05F, FxDraw.col(PALE, 0.5F * fade)));
    }
}
