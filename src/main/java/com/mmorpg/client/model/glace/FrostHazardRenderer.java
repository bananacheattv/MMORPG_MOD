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
    private static final Identifier PATCH = MMORPG.id("textures/entity/yetigel/verglas.png");
    private static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF;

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
        else if (s.kind == FrostHazardEntity.ICE_PATCH) patch(s, ps, out);
        else if (s.kind == FrostHazardEntity.FROST_RING) ring(s, ps, out);
        else if (s.kind == FrostHazardEntity.ERUPT_MARK) mark(s, ps, out);
        else if (s.kind == FrostHazardEntity.ICE_PRISON) prison(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    /** Plaque de verglas : disque de glace translucide qui se forme d'un coup, reflets qui glissent, fond et disparait. */
    private void patch(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(t / 4.0F), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float rot = (s.seed % 16) * 0.39F, h = s.radius * grow;
        out.submitCustomGeometry(ps, FxDraw.translucent(PATCH), (p, b) -> FxDraw.ground(b, p, 0, 0.02F, 0, h, rot, FxDraw.colA(0xFFFFFF, 0.85F * fade)));
        float shine = 0.25F + 0.15F * Mth.sin(t * 0.15F);
        out.submitCustomGeometry(ps, FxDraw.additive(PATCH), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, h, rot, FxDraw.col(0xFFFFFF, shine * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, h * 1.2F, 0,
                FxDraw.col(FROST, (0.35F + 0.4F * Mth.clamp(1.0F - t / 8.0F, 0.0F, 1.0F)) * fade)));
    }

    /** Marque d'eruption : craquelures de givre qui s'ouvrent en etoile et palpitent de plus en plus vite. */
    private void mark(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(t / 6.0F), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float pulse = 0.65F + 0.35F * Mth.sin(t * (0.6F + t * 0.08F));
        out.submitCustomGeometry(ps, FxDraw.additive(CRACK), (p, b) -> {
            for (int k = 0; k < 3; k++)
                FxDraw.ground(b, p, 0, 0.03F + k * 0.002F, 0, s.radius * grow * (0.8F + 0.15F * k), k * 1.05F + (s.seed % 5) * 0.3F,
                        FxDraw.col(0xFFFFFF, pulse * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * 1.3F * grow, 0,
                FxDraw.col(FROST, 0.5F * pulse * fade)));
    }

    /** Prison de glace : des cristaux jaillissent en cercle autour de la victime et se referment sur elle, givre au sol. */
    private void prison(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), end = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float r = s.radius;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r * 2.6F, 0,
                FxDraw.col(FROST, (0.45F + 0.4F * Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F)) * end)));
        out.submitCustomGeometry(ps, FxDraw.translucent(PATCH), (p, b) -> FxDraw.ground(b, p, 0, 0.02F, 0, r * 1.8F, (s.seed % 7) * 0.5F,
                FxDraw.colA(0xFFFFFF, 0.8F * end)));
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            RandomSource rnd = RandomSource.create(s.seed * 53L);
            int n = 9;
            for (int i = 0; i < n; i++) {
                float a = Mth.TWO_PI * i / n + rnd.nextFloat() * 0.3F;
                float h = (1.5F + rnd.nextFloat() * 0.8F) * grow * end, lean = -0.32F - rnd.nextFloat() * 0.1F;
                spike(b, p, Mth.cos(a) * r, Mth.sin(a) * r, h, 0.2F + rnd.nextFloat() * 0.08F, rnd.nextFloat() * Mth.TWO_PI,
                        Mth.cos(a) * lean, Mth.sin(a) * lean, 0.85F);
            }
            for (int i = 0; i < 5; i++) {                       // petits eclats a l'exterieur
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * (1.25F + rnd.nextFloat() * 0.4F);
                spike(b, p, Mth.cos(a) * d, Mth.sin(a) * d, (0.4F + rnd.nextFloat() * 0.4F) * grow * end, 0.12F, rnd.nextFloat() * Mth.TWO_PI,
                        Mth.cos(a) * 0.3F, Mth.sin(a) * 0.3F, 0.8F);
            }
        });
    }

    /** Onde de givre : anneau lumineux qui s'elargit au sol, couronne de cristaux sur le front, fissure au centre. */
    private void ring(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = FrostHazardEntity.ringRadius(s.radius, t);
        float k = 1.0F - Mth.clamp((t - FrostHazardEntity.RING_TICKS) / 8.0F, 0.0F, 1.0F);
        float fadeAll = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(CRACK), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, 2.4F, (s.seed % 8) * 0.7F, FxDraw.col(0xFFFFFF, fadeAll)));
        if (k <= 0.0F) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {          // front lumineux de l'onde
            Vector3f c = new Vector3f(0, 0.05F, 0), e1 = new Vector3f(1, 0, 0), e2 = new Vector3f(0, 0, 1);
            FxDraw.arc(b, p, c, e1, e2, Math.max(0.0F, r - 0.45F), r + 0.45F, 0, Mth.TWO_PI, 48, FxDraw.col(FROST, 0.8F * k));
            FxDraw.arc(b, p, new Vector3f(0, 0.06F, 0), e1, e2, Math.max(0.0F, r - 0.2F), r + 0.2F, 0, Mth.TWO_PI, 48, FxDraw.col(PALE, 0.7F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            int n = Math.max(6, (int) (r * Mth.TWO_PI / 0.55F));
            RandomSource rnd = RandomSource.create(s.seed * 71L);
            for (int i = 0; i < n; i++) {
                float a = Mth.TWO_PI * i / n + rnd.nextFloat() * 0.1F;
                float hh = (0.45F + rnd.nextFloat() * 0.35F) * k;
                spike(b, p, Mth.cos(a) * r, Mth.sin(a) * r, hh, 0.14F, rnd.nextFloat() * Mth.TWO_PI, Mth.cos(a) * 0.35F, Mth.sin(a) * 0.35F, 0.9F * k);
            }
        });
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
