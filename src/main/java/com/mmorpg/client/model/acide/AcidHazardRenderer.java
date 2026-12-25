package com.mmorpg.client.model.acide;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.acide.AcidHazardEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import org.joml.Vector3f;

/**
 * Zones au sol de la famille du Pallastre.
 * <ul>
 *   <li>Racines : cercle telegraphe qui se resserre et s'intensifie, puis pics de racine-cristal (quads croises texturees)
 *       qui jaillissent, restent, puis rentrent sous terre.</li>
 *   <li>Spores : disque vert diffus et anneau qui pulse (les spores sont des particules).</li>
 * </ul>
 */
public class AcidHazardRenderer extends EntityRenderer<AcidHazardEntity, AcidHazardRenderer.State> {
    private static final Identifier SPIKE = MMORPG.id("textures/entity/veneflore/racine_pic.png");
    private static final Identifier CRACKS = MMORPG.id("textures/entity/veneflore/sol_fissure.png");
    private static final Identifier HONEY = MMORPG.id("textures/entity/bourdastre/flaque_miel.png");
    private static final int LIME = 0x9EE636, PALE = 0xD6F86A, SPORE = 0x8FCB4A;

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float radius, age;
    }

    public AcidHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(AcidHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(AcidHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == AcidHazardEntity.ROOTS) roots(s, ps, out);
        else if (s.kind == AcidHazardEntity.HONEY) honey(s, ps, out);
        else if (s.kind == AcidHazardEntity.BURROW) burrow(s, ps, out);
        else spores(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void roots(State s, PoseStack ps, SubmitNodeCollector out) {
        float d = AcidHazardEntity.ROOT_DELAY, t = s.age, r = s.radius;
        float fadeOut = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        if (t < d + 6) {               // telegraphe : anneau qui se resserre, disque qui s'intensifie, fissures
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            float ring = r * (1.6F - 0.6F * FxDraw.ease(k));
            float flash = t > d ? Math.max(0, 1.0F - (t - d) / 6.0F) : 0.0F;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, ring, t * 0.05F, FxDraw.col(PALE, 0.5F + 0.5F * k)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.1F, 0, FxDraw.col(LIME, 0.25F + 0.35F * k + flash * 0.6F)));
            out.submitCustomGeometry(ps, FxDraw.translucent(CRACKS), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.6F + 0.5F * k), s.seed * 0.7F, FxDraw.colA(0xFFFFFF, Math.min(1, k * 1.4F) * (1 - flash * 0.3F))));
        }
        if (t < d) return;
        float up = FxDraw.ease((t - d) / 4.0F) * fadeOut;
        if (up <= 0.01F) return;
        RandomSource rnd = RandomSource.create(s.seed * 7919L);
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            spike(b, p, 0, 0, 1.7F * up, 0.32F, 0, 0, 0);
            for (int i = 0; i < 7; i++) {
                float a = i / 7.0F * Mth.TWO_PI + rnd.nextFloat() * 0.5F, k = r * (0.45F + 0.45F * rnd.nextFloat());
                float x = Mth.cos(a) * k, z = Mth.sin(a) * k, h = (0.7F + 0.6F * rnd.nextFloat()) * up;
                spike(b, p, x, z, h, 0.2F + 0.08F * rnd.nextFloat(), Mth.cos(a) * 0.35F * h, Mth.sin(a) * 0.35F * h, a);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.2F, 0, FxDraw.col(LIME, 0.5F * up)));
    }

    /** Pic : deux quads verticaux croises, sommet decale (penche vers l'exterieur). */
    private static void spike(VertexConsumer b, PoseStack.Pose p, float x, float z, float h, float w, float lx, float lz, float rot) {
        for (int k = 0; k < 2; k++) {
            float a = rot + k * Mth.HALF_PI, cx = Mth.cos(a) * w, cz = Mth.sin(a) * w;
            FxDraw.quad(b, p, new Vector3f(x - cx, -0.1F, z - cz), new Vector3f(x + cx, -0.1F, z + cz),
                    new Vector3f(x + lx + cx, h, z + lz + cz), new Vector3f(x + lx - cx, h, z + lz - cz), 0, 0, 1, 1, 0xFFFFFFFF);
        }
    }

    /** Miel : decal d'alveoles qui s'etale avec un leger rebond, se resorbe a la fin ; reflet qui pulse. */
    private void honey(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age;
        float k = t < 6 ? FxDraw.ease(t / 6.0F) * (1.0F + 0.12F * Mth.sin(t / 6.0F * Mth.PI)) : 1.0F;
        float end = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * k * (0.6F + 0.4F * end);
        if (r < 0.05F) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(HONEY), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.05F, s.seed * 0.9F, FxDraw.colA(0xFFFFFF, 0.92F * Math.max(end, 0.3F))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.2F, 0, FxDraw.col(0xC8E040, (0.25F + 0.1F * Mth.sin(t * 0.2F)) * end)));
    }

    /** Fouir : fissures qui s'etendent en tournant, disque qui pulse de plus en plus vite, eclair a l'emergence, puis trou qui se referme. */
    private void burrow(State s, PoseStack ps, SubmitNodeCollector out) {
        float d = AcidHazardEntity.BURROW_DELAY, t = s.age, r = s.radius;
        float k = Mth.clamp(t / d, 0.0F, 1.0F), after = t > d ? (t - d) : 0.0F;
        float fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        float pulse = t < d ? 0.5F + 0.5F * Mth.sin(t * (0.4F + k * 1.2F)) : 0.0F;
        float flash = t > d ? Math.max(0.0F, 1.0F - after / 8.0F) : 0.0F;
        out.submitCustomGeometry(ps, FxDraw.translucent(CRACKS), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.4F + 0.8F * FxDraw.ease(k)), s.seed * 0.7F, FxDraw.colA(0xFFFFFF, Math.min(1, k * 1.5F) * fade));
            FxDraw.ground(b, p, 0, 0.036F, 0, r * (0.3F + 0.6F * FxDraw.ease(k)), s.seed * 0.7F + 1.9F, FxDraw.colA(0xFFFFFF, Math.min(1, k * 1.5F) * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.2F, 0, FxDraw.col(LIME, (0.15F + 0.35F * k * pulse + flash * 0.7F) * fade)));
        if (t < d + 4) {
            float ring = r * (1.5F - 0.5F * FxDraw.ease(k)) + after * 0.25F;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, ring, -t * 0.06F, FxDraw.col(PALE, (0.35F + 0.5F * k) * (t > d ? 1 - after / 4.0F : 1))));
        }
    }

    private void spores(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius;
        float a = Mth.clamp(t / 8.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        if (a <= 0.01F) return;
        float grow = 0.6F + 0.4F * FxDraw.ease(t / 10.0F);
        float pulse = 0.8F + 0.2F * Mth.sin(t * 0.3F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.3F * grow, 0, FxDraw.col(SPORE, 0.35F * a));
            FxDraw.ground(b, p, 0, 0.9F, 0, r * 1.1F * grow, t * 0.01F, FxDraw.col(SPORE, 0.12F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * grow, -t * 0.02F, FxDraw.col(LIME, 0.55F * a * pulse)));
    }
}
