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
import org.joml.Vector3f;

/**
 * Zones au sol des gobelins.
 * <ul>
 *   <li>Fumee : disque sombre violace au sol et anneau qui pulse (les volutes sont des particules).</li>
 * </ul>
 */
public class GoblinHazardRenderer extends EntityRenderer<GoblinHazardEntity, GoblinHazardRenderer.State> {
    private static final int SHADOW = 0x6A3CB0, DARK = 0x2A1640, ELEC = 0xFFD84A, GAS = 0x7EE03A, GAS_DARK = 0x2E5A10;
    private static final net.minecraft.resources.Identifier TOTEM = com.mmorpg.MMORPG.id("textures/entity/gobelin_chaman/totem.png");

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
        else if (s.kind == GoblinHazardEntity.TOTEM) totem(s, ps, out, camera);
        else if (s.kind == GoblinHazardEntity.GAS) gas(s, ps, out);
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

    /** Totem de foudre : poteau sculpte (sprite vertical tourne vers la camera), coeur electrique qui pulse, zone au sol. */
    private void totem(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        float t = s.age, r = s.radius;
        float rise = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 15.0F, 0.0F, 1.0F);
        float pulse = (t + 10.0F) % 20.0F;
        float flash = pulse < 4.0F ? 1.0F - pulse / 4.0F : 0.0F;
        Vector3f right = camera.orientation.transform(new Vector3f(1, 0, 0));
        right.y = 0;
        if (right.lengthSquared() < 1.0E-4F) right.set(1, 0, 0);
        right.normalize().mul(0.42F);
        float h = 1.9F * rise;
        out.submitCustomGeometry(ps, FxDraw.translucent(TOTEM), (p, b) -> FxDraw.quad(b, p,
                new Vector3f(-right.x, 0, -right.z), new Vector3f(right.x, 0, right.z), new Vector3f(right.x, h, right.z), new Vector3f(-right.x, h, -right.z),
                0, 0, 1, 1, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, camera.orientation, 0, h - 0.25F, 0, (0.35F + 0.35F * flash) * rise, 0, FxDraw.col(ELEC, (0.7F + 0.3F * flash) * fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, 0.9F, 0, FxDraw.col(ELEC, (0.25F + 0.3F * flash) * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.01F, FxDraw.col(ELEC, (0.12F + 0.25F * flash) * fade * rise)));
    }

    /** Gaz corrosif : nappe verte au sol qui bouillonne et anneau pulsant. */
    private void gas(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius;
        float a = Mth.clamp(t / 6.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        if (a <= 0.01F) return;
        float grow = 0.5F + 0.5F * FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
        float pulse = 0.75F + 0.25F * Mth.sin(t * 0.3F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.35F * grow, 0, FxDraw.colA(GAS_DARK, 0.65F * a));
            FxDraw.ground(b, p, 0, 0.7F, 0, r * 1.15F * grow, t * 0.012F, FxDraw.colA(GAS_DARK, 0.3F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * grow, -t * 0.02F, FxDraw.col(GAS, 0.4F * a * pulse)));
    }
}
