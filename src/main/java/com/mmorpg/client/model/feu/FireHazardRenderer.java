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
 * </ul>
 */
public class FireHazardRenderer extends EntityRenderer<FireHazardEntity, FireHazardRenderer.State> {
    private static final Identifier WHIP = MMORPG.id("textures/entity/djinnar/fouet.png");
    private static final Identifier CRACKS = MMORPG.id("textures/entity/djinnar/sol_fendu.png");
    private static final Identifier PILLAR = MMORPG.id("textures/entity/djinnar/colonne.png");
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
        else if (s.kind == FireHazardEntity.PILLAR) pillar(s, ps, out);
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
        float h = 5.0F * rise * (0.7F + 0.3F * fade);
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
}
