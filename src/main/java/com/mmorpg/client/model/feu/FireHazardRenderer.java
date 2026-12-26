package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.feu.FireHazardEntity;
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
 * Zones de la famille de feu.
 * <ul>
 *   <li>Fouet : arc de flammes qui balaie devant le Djinnar de droite a gauche en s'inclinant, coeur blanc et queue
 *       rouge sombre, puis se dissipe.</li>
 *   <li>Colonne : le sol se fend en etoile de magma de plus en plus vive (l'alerte), puis une colonne de flammes jaillit
 *       (deux parois qui tournent a contresens), et le sol reste calcine un instant.</li>
 *   <li>Flaque de lave : s'etale en 6 ticks, tourne tres lentement, lueur qui pulse, se couvre de croute et s'eteint.</li>
 *   <li>Eruption : anneau de magma et de debris qui part du Magmasaure jusqu'a son rayon, sol fendu sous lui, et des
 *       geysers de lave qui jaillissent derriere le front de l'onde.</li>
 * </ul>
 */
public class FireHazardRenderer extends EntityRenderer<FireHazardEntity, FireHazardRenderer.State> {
    private static final Identifier WHIP = MMORPG.id("textures/entity/djinnar/fouet.png");
    private static final Identifier CRACKS = MMORPG.id("textures/entity/djinnar/sol_fendu.png");
    private static final Identifier PILLAR = MMORPG.id("textures/entity/djinnar/colonne.png");
    private static final Identifier POOL = MMORPG.id("textures/entity/magmasaure/flaque.png");
    private static final Identifier WAVE = MMORPG.id("textures/entity/magmasaure/onde.png");
    private static final Identifier LOW_FLAMES = MMORPG.id("textures/entity/corbrase/flammeche.png");
    private static final int HOT = 0xFFD86A, FIRE = 0xF06A12, DEEP = 0xC83508;

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float radius, age, yaw;
    }

    public FireHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(FireHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(FireHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.yaw = e.getYRot();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == FireHazardEntity.WHIP) whip(s, ps, out);
        else if (s.kind == FireHazardEntity.PILLAR || s.kind == FireHazardEntity.EMERGE) pillar(s, ps, out);
        else if (s.kind == FireHazardEntity.LAVA_POOL) pool(s, ps, out);
        else if (s.kind == FireHazardEntity.QUAKE) quake(s, ps, out);
        else if (s.kind == FireHazardEntity.TRAIL) trail(s, ps, out);
        else if (s.kind == FireHazardEntity.RING) ring(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    /** Arc du fouet : croissant de flammes qui balaie de +60 a -60 degres en 4 ticks (de la droite vers la gauche), en
     *  descendant legerement, et laisse une trainee qui palit ; lueur au sol sous l'arc. */
    private void whip(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        if (fade <= 0.01F) return;
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), left = new Vector3f(Mth.cos(yaw), 0, Mth.sin(yaw));
        Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(left).add(0, -0.18F, 0).normalize();
        float span = 2 * Mth.PI / 3, head = -Mth.PI / 3 + sweep * span;       // la tete de l'arc va de la droite (-60) a la gauche (+60)
        float tail = Math.max(-Mth.PI / 3, head - 1.3F - 0.6F * (1 - fade));
        float r = s.radius;
        Vector3f c = new Vector3f(0, 0.0F, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(WHIP), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, r * 0.62F, r, head, tail, 14, FxDraw.col(0xFFFFFF, fade));
            FxDraw.arc(b, p, c, e1, e2, r * 0.8F, r * 1.04F, head, Math.max(tail, head - 0.45F), 6, FxDraw.col(HOT, fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, fwd.x * r * 0.6F, -0.85F, fwd.z * r * 0.6F, r * 0.7F, 0, FxDraw.col(FIRE, 0.3F * fade)));
    }

    private void pillar(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius, d = FireHazardEntity.PILLAR_DELAY;
        if (t < d + 4) {                                       // alerte : fissures de magma de plus en plus vives
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            float pulse = 0.7F + 0.3F * Mth.sin(t * (0.5F + k));
            float rot = (s.seed % 5) * 1.3F;
            out.submitCustomGeometry(ps, FxDraw.additive(CRACKS), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.6F + 0.4F * FxDraw.ease(k)), rot, FxDraw.col(0xFFFFFF, (0.25F + 0.75F * k) * pulse)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.2F, 0, FxDraw.col(DEEP, 0.2F + 0.4F * k)));
        }
        if (t < d) return;
        float e = t - d, rise = FxDraw.ease(Mth.clamp(e / 3.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float h = (s.kind == FireHazardEntity.EMERGE ? 2.2F : 5.0F) * rise * (0.7F + 0.3F * fade);
        out.submitCustomGeometry(ps, FxDraw.additive(PILLAR), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.75F, h, 20, -t * 0.12F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.45F, h * 1.15F, 16, t * 0.18F + 0.5F, FxDraw.col(HOT, 0.8F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 1.0F, h * 0.45F, 24, t * 0.08F, FxDraw.col(DEEP, 0.6F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.5F, 0, FxDraw.col(FIRE, 0.6F * fade));
            FxDraw.ground(b, p, 0, h * 0.5F, 0, r * 1.2F, 0, FxDraw.col(HOT, 0.25F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(CRACKS), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r, (s.seed % 5) * 1.3F, FxDraw.col(DEEP, 0.8F * fade)));
    }

    private void pool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius;
        float grow = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float rot = (s.seed % 7) * 0.9F + t * 0.004F;
        float pulse = 0.8F + 0.2F * Mth.sin(t * 0.21F);
        out.submitCustomGeometry(ps, FxDraw.translucent(POOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * grow, rot, FxDraw.col(0xFFFFFF, 0.35F + 0.65F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(POOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * grow * 0.96F, rot, FxDraw.col(0xFFFFFF, 0.55F * fade * pulse)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r * grow * 1.6F, 0, FxDraw.col(FIRE, 0.35F * fade * pulse));
            FxDraw.ground(b, p, 0, 0.6F, 0, r * grow * 1.2F, 0, FxDraw.col(DEEP, 0.12F * fade));
        });
    }

    private void quake(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, R = s.radius, n = FireHazardEntity.QUAKE_TICKS;
        float k = Mth.clamp(t / n, 0.0F, 1.0F), r = R * k;
        float ringFade = t < n ? 1.0F : Mth.clamp(1.0F - (t - n) / 5.0F, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        Vector3f c = new Vector3f(0, 0.06F, 0), ex = new Vector3f(1, 0, 0), ez = new Vector3f(0, 0, 1);
        if (ringFade > 0.01F) {
            float w = 0.9F + 0.6F * k;
            out.submitCustomGeometry(ps, FxDraw.additive(WAVE), (p, b) -> {
                FxDraw.arc(b, p, c, ex, ez, Math.max(0.0F, r - w), r + 0.15F, 0, Mth.TWO_PI, 40, FxDraw.col(0xFFFFFF, ringFade));
                FxDraw.arc(b, p, c, ex, ez, Math.max(0.0F, r - w * 0.4F), r + 0.25F, 0.3F, Mth.TWO_PI + 0.3F, 40, FxDraw.col(HOT, 0.6F * ringFade));
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r + 1.0F, 0, FxDraw.col(FIRE, 0.25F * ringFade)));
        }
        out.submitCustomGeometry(ps, FxDraw.additive(CRACKS), (p, b) -> {           // le sol fendu sous le Magmasaure
            FxDraw.ground(b, p, 0, 0.04F, 0, 2.6F * FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), (s.seed % 5) * 1.3F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.045F, 0, R * 0.75F * k, (s.seed % 3) * 2.1F, FxDraw.col(DEEP, 0.5F * fade));
        });
        // geysers : jaillissent quand le front de l'onde passe, montent en 2 ticks, retombent en 8
        int count = 9;
        out.submitCustomGeometry(ps, FxDraw.additive(PILLAR), (p, b) -> {
            for (int i = 0; i < count; i++) {
                float a = i * Mth.TWO_PI / count + (s.seed % 11) * 0.37F, d = R * (0.35F + 0.55F * (((i * 7 + s.seed) % 5) / 4.0F));
                float born = n * d / R, e = t - born;
                if (e < 0 || e > 12) continue;
                float h = (e < 2 ? e / 2.0F : 1.0F - (e - 2) / 10.0F) * (1.6F + 0.8F * ((i * 3 + s.seed) % 4) / 3.0F);
                float al = e < 9 ? 1.0F : (12 - e) / 3.0F;
                float x = Mth.cos(a) * d, z = Mth.sin(a) * d;
                FxDraw.cylinder(b, p, x, 0.0F, z, 0.32F, h, 10, -t * 0.2F + i, FxDraw.col(0xFFFFFF, 0.9F * al));
                FxDraw.cylinder(b, p, x, 0.0F, z, 0.18F, h * 1.2F, 8, t * 0.25F + i, FxDraw.col(HOT, 0.8F * al));
            }
        });
    }

    /** Trainee de la comete : sol calcine et rougeoyant, petites flammes basses qui montent vite puis baissent. */
    private void trail(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius;
        float rise = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 15.0F, 0.0F, 1.0F);
        float h = (0.9F - 0.4F * Mth.clamp(t / s.life, 0.0F, 1.0F)) * rise * (0.4F + 0.6F * fade);
        out.submitCustomGeometry(ps, FxDraw.additive(LOW_FLAMES), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.7F, h, 10, -t * 0.07F + s.seed * 0.3F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.4F, h * 1.3F, 8, t * 0.1F + s.seed * 0.7F, FxDraw.col(HOT, 0.7F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.3F, 0, FxDraw.col(FIRE, 0.45F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(CRACKS), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r, (s.seed % 7) * 0.9F, FxDraw.col(0x302018, 0.6F * Math.max(fade, 0.3F))));
    }

    /** Embrasement : un mur de flammes qui part du Molossard en anneau, haut au depart puis plus bas en s'elargissant,
     *  et laisse un cercle de sol calcine et rougeoyant qui s'eteint. */
    private void ring(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, R = s.radius, n = FireHazardEntity.RING_TICKS;
        float k = FxDraw.ease(Mth.clamp(t / n, 0.0F, 1.0F)), r = Math.max(0.3F, R * k);
        float wall = t < n ? 1.0F : Mth.clamp(1.0F - (t - n) / 4.0F, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        if (wall > 0.01F) {
            float h = (2.0F - 1.0F * k) * (0.6F + 0.4F * wall);
            out.submitCustomGeometry(ps, FxDraw.additive(LOW_FLAMES), (p, b) -> {
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r, h, 36, -t * 0.12F + s.seed * 0.3F, FxDraw.col(0xFFFFFF, 0.95F * wall));
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.93F, h * 0.7F, 32, t * 0.15F + s.seed, FxDraw.col(HOT, 0.8F * wall));
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 1.05F, h * 1.25F, 36, t * 0.09F, FxDraw.col(FIRE, 0.5F * wall));
            });
        }
        Vector3f c = new Vector3f(0, 0.05F, 0), ex = new Vector3f(1, 0, 0), ez = new Vector3f(0, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(WAVE), (p, b) ->
                FxDraw.arc(b, p, c, ex, ez, Math.max(0.0F, r - 0.9F), r + 0.1F, 0, Mth.TWO_PI, 40, FxDraw.col(HOT, 0.7F * wall)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r + 0.8F, 0, FxDraw.col(FIRE, 0.35F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(CRACKS), (p, b) ->                  // sol fendu sous lui seulement
                FxDraw.ground(b, p, 0, 0.03F, 0, 1.8F, (s.seed % 7) * 0.9F, FxDraw.col(0xFFFFFF, 0.7F * fade)));
    }
}
