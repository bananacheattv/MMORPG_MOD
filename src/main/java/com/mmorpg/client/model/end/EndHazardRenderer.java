package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.end.EndHazardEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

/**
 * Zones au sol de la famille de l'End.
 * <ul>
 *   <li>Nappe de neant : s'etale d'un coup, tourbillonne lentement (deux couches en sens contraire), palpite au rythme des
 *       pulsations, halo violet ; se resorbe a la fin.</li>
 * </ul>
 */
public class EndHazardRenderer extends EntityRenderer<EndHazardEntity, EndHazardRenderer.State> {
    private static final Identifier POOL = MMORPG.id("textures/entity/dracith/nappe.png");
    private static final Identifier RUNES = MMORPG.id("textures/entity/necrith/runes.png");
    private static final Identifier SPIKE = MMORPG.id("textures/entity/necrith/pointe.png");
    private static final Identifier NOVA = MMORPG.id("textures/entity/necrith/nova.png");
    private static final Identifier BEACON = MMORPG.id("textures/entity/javelith/balise.png");
    private static final Identifier SLASH = MMORPG.id("textures/entity/fendith/taillade.png");
    private static final Identifier VORTEX = MMORPG.id("textures/entity/fendith/vortex.png");
    private static final Identifier PIC = MMORPG.id("textures/entity/golith/pic.png");
    private static final Identifier WAVE = MMORPG.id("textures/entity/golith/onde.png");

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float yaw, pitch;
        float radius, age;
    }

    public EndHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(EndHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(EndHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.yaw = e.getYRot();
        s.pitch = e.getXRot();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == EndHazardEntity.VOID_POOL) pool(s, ps, out);
        else if (s.kind == EndHazardEntity.RIFT) rift(s, ps, out);
        else if (s.kind == EndHazardEntity.NOVA) nova(s, ps, out);
        else if (s.kind == EndHazardEntity.SHOCK) shock(s, ps, out);
        else if (s.kind == EndHazardEntity.BEACON) beacon(s, ps, out);
        else if (s.kind == EndHazardEntity.SLASH) slash(s, ps, out);
        else if (s.kind == EndHazardEntity.VORTEX) vortex(s, ps, out);
        else if (s.kind == EndHazardEntity.SINGULARITY) singularity(s, ps, out);
        else if (s.kind == EndHazardEntity.SPIKE_LINE) spikeLine(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void pool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 5.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius * (0.25F + 0.75F * grow) * (0.8F + 0.2F * fade);
        float pulse = 0.5F + 0.5F * Mth.cos((t % EndHazardEntity.POOL_PULSE - 5) / EndHazardEntity.POOL_PULSE * Mth.TWO_PI);
        float rot = (s.seed % 7) * 0.9F + t * 0.03F;
        out.submitCustomGeometry(ps, FxDraw.translucent(POOL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.85F * fade));
            FxDraw.ground(b, p, 0, 0.036F, 0, r * 0.72F, -rot * 1.6F + 1.0F, FxDraw.colA(0xFFFFFF, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.2F, 0, FxDraw.col(EndShotRenderer.VOID, (0.2F + 0.25F * pulse) * fade)));
    }

    /**
     * Faille : le cercle de runes s'ouvre en tournant et s'illumine de plus en plus vite pendant l'avertissement ; puis neuf
     * pointes de neant jaillissent (3 ticks), restent, et rentrent dans le sol pendant que les runes s'eteignent.
     */
    private void rift(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = EndHazardEntity.RIFT_DELAY;
        float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), blink = t < d ? 0.6F + 0.4F * Mth.sin(t * (0.5F + warn * 1.2F)) : 1.0F;
        float r = s.radius * (0.4F + 0.6F * open), rot = t * (t < d ? 0.05F + warn * 0.08F : 0.02F);
        out.submitCustomGeometry(ps, FxDraw.additive(RUNES), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, r, rot, FxDraw.col(0xFFFFFF, (0.55F + 0.45F * warn) * blink * fade));
            FxDraw.ground(b, p, 0, 0.046F, 0, r * 0.62F, -rot * 1.7F, FxDraw.col(0xFFFFFF, 0.5F * warn * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.25F, 0, FxDraw.col(EndShotRenderer.VOID, (0.15F + 0.35F * warn) * fade)));
        if (t < d) return;
        float up = t - d;
        float rise = up < 3 ? FxDraw.ease(up / 3.0F) : up < 16 ? 1.0F : Mth.clamp(1.0F - (up - 16) / 8.0F, 0.0F, 1.0F);
        if (rise <= 0) return;
        java.util.Random rnd = new java.util.Random(s.seed * 31L);
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            for (int i = 0; i < 9; i++) {
                double a = i * 2.4 + rnd.nextDouble() * 0.6, k = i == 0 ? 0 : Math.sqrt((i + rnd.nextDouble()) / 9.0) * s.radius * 0.85;
                float x = (float) (Math.cos(a) * k), z = (float) (Math.sin(a) * k);
                float h = (i == 0 ? 2.0F : 1.0F + rnd.nextFloat() * 0.8F) * rise, w = (i == 0 ? 0.32F : 0.2F + rnd.nextFloat() * 0.1F);
                float lx = (float) (Math.cos(a) * 0.12) * h, lz = (float) (Math.sin(a) * 0.12) * h;   // penchees vers l'exterieur
                float yaw = rnd.nextFloat() * Mth.PI;
                for (int j = 0; j < 2; j++) {
                    float c = Mth.cos(yaw + j * Mth.HALF_PI) * w, sn = Mth.sin(yaw + j * Mth.HALF_PI) * w;
                    Vector3f top = new Vector3f(x + lx, h - 0.1F, z + lz);
                    FxDraw.quad(b, p, new Vector3f(x - c, -0.15F, z - sn), new Vector3f(x + c, -0.15F, z + sn), top, top, 0, 0, 1, 1, 0xFFFFFFFF);
                }
            }
        });
    }

    /** Nova : anneau qui s'etend jusqu'au rayon en NOVA_TICKS ticks, lueur au centre, puis se dissipe. */
    private void nova(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, n = EndHazardEntity.NOVA_TICKS;
        float k = FxDraw.ease(Mth.clamp(t / n, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / (s.life - n * 0.6F), 0.0F, 1.0F);
        float r = s.radius * (0.15F + 0.85F * k);
        out.submitCustomGeometry(ps, FxDraw.additive(NOVA), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.1F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.ground(b, p, 0, 0.9F * (1 - k) + 0.1F, 0, r * 0.8F, -t * 0.15F, FxDraw.col(0xFFFFFF, 0.6F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * 0.6F, 0, FxDraw.col(EndShotRenderer.VOID, 0.8F * (1 - k) * fade + 0.1F * fade)));
    }

    /** Onde de pierre des poings : anneau de poussiere qui file au ras du sol, puis retombe. */
    private void shock(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, n = EndHazardEntity.SHOCK_TICKS;
        float k = FxDraw.ease(Mth.clamp(t / n, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / (s.life - n * 0.7F), 0.0F, 1.0F);
        float r = s.radius * (0.2F + 0.8F * k);
        out.submitCustomGeometry(ps, FxDraw.translucent(WAVE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r, s.seed * 0.7F, FxDraw.colA(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.3F * (1 - k) + 0.08F, 0, r * 0.85F, s.seed * 0.7F + 1.3F, FxDraw.colA(0xFFFFFF, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * 0.5F, 0, FxDraw.col(EndShotRenderer.VOID, 0.5F * (1 - k) * fade)));
    }

    /** Ligne de pics : chaque pointe jaillit (2 ticks) a son tour le long de la ligne, reste, puis rentre dans le sol. */
    private void spikeLine(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        java.util.Random rnd = new java.util.Random(s.seed * 17L);
        out.submitCustomGeometry(ps, FxDraw.translucent(PIC), (p, b) -> {
            for (int i = 0; i < EndHazardEntity.LINE_COUNT; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.7F, hgt = 1.1F + rnd.nextFloat() * 0.9F + Math.min(i, 6) * 0.05F, w = 0.28F + rnd.nextFloat() * 0.12F;
                float lean = (rnd.nextFloat() - 0.5F) * 0.5F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - (i + 1), sink = s.life - 8 - t;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.1F : up < 3 ? 1.1F - 0.1F * (up - 2) : 1.0F;
                k *= Mth.clamp(sink / 8.0F + 1.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float d = (float) (EndHazardEntity.LINE_START + i * EndHazardEntity.LINE_STEP);
                float x = dx * d - dz * side, z = dz * d + dx * side, h = hgt * k;
                Vector3f top = new Vector3f(x + -dz * lean * h * 0.3F, h, z + dx * lean * h * 0.3F);
                for (int j = 0; j < 2; j++) {
                    float c = Mth.cos(rot + j * Mth.HALF_PI) * w, sn = Mth.sin(rot + j * Mth.HALF_PI) * w;
                    FxDraw.quad(b, p, new Vector3f(x - c, -0.2F, z - sn), new Vector3f(x + c, -0.2F, z + sn), top, top, 0, 0, 1, 1, 0xFFFFFFFF);
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int n = Math.min(EndHazardEntity.LINE_COUNT, (int) t);
            float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
            for (int i = 0; i < n; i++) {
                float d = (float) (EndHazardEntity.LINE_START + i * EndHazardEntity.LINE_STEP);
                FxDraw.ground(b, p, dx * d, 0.05F, dz * d, 0.7F, 0, FxDraw.col(EndShotRenderer.VOID, 0.35F * fade));
            }
        });
    }

    /** Balise : javelot fiche dans le sol (incline selon sa chute), cercle a fleches qui tourne et palpite. */
    private void beacon(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        float yaw = s.yaw * Mth.DEG_TO_RAD, pitch = Mth.clamp(s.pitch, 35.0F, 85.0F) * Mth.DEG_TO_RAD;
        Vector3f dir = new Vector3f(-Mth.sin(yaw) * Mth.cos(pitch), -Mth.sin(pitch), Mth.cos(yaw) * Mth.cos(pitch));
        if (fade > 0.05F) EndShotRenderer.drawJavelin(ps, out, dir, -0.45F, 1.5F, 0.16F);
        float pulse = 0.75F + 0.25F * Mth.sin(t * 0.6F);
        out.submitCustomGeometry(ps, FxDraw.additive(BEACON), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, t * 0.08F, FxDraw.col(0xFFFFFF, pulse * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.3F * open, 0, FxDraw.col(EndShotRenderer.VOID, 0.35F * fade)));
    }

    /**
     * Taillade : croissant de neant devant le Fendith, dans un plan incline de pitch degres autour de sa direction ; il se
     * deploie d'un bout a l'autre en 2 ticks puis s'efface en s'elargissant.
     */
    private void slash(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, roll = s.pitch * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
        Vector3f side = new Vector3f(Mth.cos(yaw), 0, Mth.sin(yaw));
        Vector3f e2 = new Vector3f(side).mul(Mth.cos(roll)).add(0, Mth.sin(roll), 0);
        float sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / (s.life - 2.0F), 0.0F, 1.0F);
        boolean rev = s.radius < 0;
        float r = Math.abs(s.radius) * (1.0F + 0.12F * (1 - fade));
        float span = 1.5F, a0 = rev ? span : -span, a1 = a0 + (rev ? -2 * span : 2 * span) * sweep;
        float lo = Math.min(a0, a1), hi = Math.max(a0, a1);
        if (hi - lo < 0.05F) return;
        out.submitCustomGeometry(ps, FxDraw.additive(SLASH), (p, b) ->
                FxDraw.arc(b, p, new Vector3f(0, 0, 0), fwd, e2, r * 0.45F, r, lo, hi, 14, FxDraw.col(0xFFFFFF, fade)));
    }

    /** Vortex : deux couches de spirale qui tournent vite en sens contraire, halo violet. */
    private void vortex(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float r = s.radius * open;
        out.submitCustomGeometry(ps, FxDraw.additive(VORTEX), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.08F, 0, r, -t * 0.9F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.ground(b, p, 0, 1.0F, 0, r * 0.85F, -t * 1.2F + 1.0F, FxDraw.col(0xFFFFFF, 0.6F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.09F, 0, r * 1.2F, 0, FxDraw.col(EndShotRenderer.VOID, 0.35F * fade)));
    }

    /** Singularite : grand tourbillon au sol qui se resserre en tournant de plus en plus vite, coeur noir cercle de violet. */
    private void singularity(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float k = Mth.clamp(t / s.life, 0.0F, 1.0F), r = s.radius * open * (1.0F - 0.35F * k);
        float spin = t * (0.25F + 0.5F * k);
        out.submitCustomGeometry(ps, FxDraw.additive(VORTEX), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, -spin, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.1F, 0, r * 0.6F, -spin * 1.6F + 1.3F, FxDraw.col(0xFFFFFF, 0.8F * fade));
            FxDraw.ground(b, p, 0, 0.14F, 0, r * 0.3F, -spin * 2.4F + 2.1F, FxDraw.col(0xFFFFFF, fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.1F, 0, FxDraw.col(EndShotRenderer.VOID, 0.35F * fade));
            FxDraw.ground(b, p, 0, 0.15F, 0, 1.2F + 1.5F * k, 0, FxDraw.col(0xFFFFFF, 0.5F * fade));
        });
    }
}
