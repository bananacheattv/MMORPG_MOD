package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.glace.FrostHazardEntity;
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
 * Zones au sol de la famille des glaces.
 * <ul>
 *   <li>Ligne de pics : une fissure de givre lumineuse file au sol, puis des faisceaux de cristaux de glace (pyramides
 *       translucides) jaillissent l'un apres l'autre avec un leger rebond, restent dresses, puis s'enfoncent en se brisant.</li>
 * </ul>
 */
public class FrostHazardRenderer extends EntityRenderer<FrostHazardEntity, FrostHazardRenderer.State> {
    private static final Identifier SPIKE = MMORPG.id("textures/entity/cervigel/pic.png");
    private static final Identifier CRACK = MMORPG.id("textures/entity/cervigel/fissure.png");
    private static final int FROST = 0x6CC6EC;

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float radius, age, dir;
    }

    public FrostHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(FrostHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(FrostHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.dir = e.dir();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == FrostHazardEntity.SPIKE_LINE) spikes(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void spikes(State s, PoseStack ps, SubmitNodeCollector out) {
        int n = FrostHazardEntity.spikeCount(s.radius);
        float yaw = s.dir * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw), t = s.age;
        out.submitCustomGeometry(ps, FxDraw.additive(CRACK), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float t0 = FrostHazardEntity.spikeTick(i), start = t0 - FrostHazardEntity.SPIKE_DELAY;
                if (t < start) continue;
                float on = Mth.clamp((t - start) / 3.0F, 0.0F, 1.0F);
                float off = Mth.clamp((t0 + FrostHazardEntity.SPIKE_STAND + FrostHazardEntity.SPIKE_BREAK - t) / 10.0F, 0.0F, 1.0F);
                float flare = t < t0 ? 0.6F + 0.4F * (t - start) / FrostHazardEntity.SPIKE_DELAY : 1.0F - 0.4F * Mth.clamp((t - t0) / 10.0F, 0.0F, 1.0F);
                float d = 1.0F + i;
                FxDraw.ground(b, p, fx * d, 0.03F, fz * d, 0.62F, -yaw + (i % 2) * Mth.PI, FxDraw.col(0xFFFFFF, on * off * flare));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float t0 = FrostHazardEntity.spikeTick(i);
                if (t < t0 - 2 || t > t0 + FrostHazardEntity.SPIKE_STAND + FrostHazardEntity.SPIKE_BREAK) continue;
                float k = 1.0F - Mth.clamp((t - t0) / 14.0F, 0.0F, 0.7F);
                float d = 1.0F + i;
                FxDraw.ground(b, p, fx * d, 0.04F, fz * d, 0.9F, 0, FxDraw.col(FROST, 0.55F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float t0 = FrostHazardEntity.spikeTick(i), dt = t - t0;
                if (dt < 0 || dt > FrostHazardEntity.SPIKE_STAND + FrostHazardEntity.SPIKE_BREAK) continue;
                float rise = dt < 3.0F ? FxDraw.ease(dt / 3.0F) * 1.12F : dt < 5.0F ? 1.12F - 0.12F * (dt - 3.0F) / 2.0F : 1.0F;
                float sink = dt > FrostHazardEntity.SPIKE_STAND ? 1.0F - (dt - FrostHazardEntity.SPIKE_STAND) / FrostHazardEntity.SPIKE_BREAK : 1.0F;
                float hk = rise * sink, alpha = Math.min(1.0F, 0.4F + sink);
                RandomSource rnd = RandomSource.create(s.seed * 131L + i * 17L);
                float d = 1.0F + i, cx = fx * d, cz = fz * d;
                float sx = -fz, sz = fx;                          // perpendiculaire a la ligne
                spike(b, p, cx, cz, (1.15F + rnd.nextFloat() * 0.55F) * hk, 0.3F, rnd.nextFloat() * Mth.TWO_PI,
                        (rnd.nextFloat() - 0.5F) * 0.15F, (rnd.nextFloat() - 0.5F) * 0.15F, alpha);
                for (int side = -1; side <= 1; side += 2) {
                    float off = 0.32F + rnd.nextFloat() * 0.12F;
                    spike(b, p, cx + sx * off * side, cz + sz * off * side, (0.55F + rnd.nextFloat() * 0.35F) * hk, 0.18F, rnd.nextFloat() * Mth.TWO_PI,
                            sx * side * 0.25F, sz * side * 0.25F, alpha);
                }
            }
        });
    }

    /** Cristal pyramidal a 4 faces : base carree de demi-cote w tournee de rot, sommet a h (penche de lx, lz). */
    private static void spike(VertexConsumer b, PoseStack.Pose p, float x, float z, float h, float w, float rot, float lx, float lz, float alpha) {
        if (h <= 0.02F) return;
        Vector3f apex = new Vector3f(x + lx * h, h, z + lz * h);
        Vector3f[] c = new Vector3f[4];
        for (int k = 0; k < 4; k++) {
            float a = rot + k * Mth.HALF_PI;
            c[k] = new Vector3f(x + Mth.cos(a) * w, -0.05F, z + Mth.sin(a) * w);
        }
        for (int k = 0; k < 4; k++) {
            float shade = k % 2 == 0 ? 1.0F : 0.78F;
            int col = FxDraw.colA(((int) (255 * shade) << 16) | ((int) (255 * shade) << 8) | 255, alpha);
            FxDraw.quad(b, p, c[k], c[(k + 1) % 4], apex, apex, 0, 0, 1, 1, col);
        }
    }
}
