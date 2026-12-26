package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.desert.BoneShotEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * Projectiles de la famille des squelettes du desert : fleches orientees selon leur vitesse (deux quads croises texturees),
 * halo et trainee d'ame ; la fleche d'ame est un trait additif plus long avec une trainee epaisse.
 */
public class BoneShotRenderer extends EntityRenderer<BoneShotEntity, BoneShotRenderer.State> {
    private static final Identifier ARROW = MMORPG.id("textures/entity/sablarcos/fleche.png");
    private static final Identifier SOUL_ARROW = MMORPG.id("textures/entity/sablarcos/fleche_ame.png");
    private static final Identifier FEATHER = MMORPG.id("textures/entity/vautros/plume.png");
    private static final Identifier BANDAGE = MMORPG.id("textures/entity/embaumos/bandelette.png");
    private static final Identifier JAR = MMORPG.id("textures/entity/embaumos/jarre.png");
    private static final Identifier VENOM = MMORPG.id("textures/entity/scorpios/goutte.png");
    private static final Identifier SKULL = MMORPG.id("textures/entity/pharaos/crane.png");
    private static final int SOUL = 0x3CC9BB, PALE = 0x8AF0E2, VENOM_LIGHT = 0xB4F59A, VENOM_DARK = 0x2F9A48;

    public static class State extends EntityRenderState {
        int kind;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public BoneShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(BoneShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(BoneShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        if (s.kind == BoneShotEntity.SKULL) {                   // crane d'ame : face au joueur, halo palpitant, longue trainee
            float pulse = 1.0F + 0.12F * (float) Math.sin(s.ageInTicks * 0.9F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                FxDraw.billboard(b, p, cam, 0, 0, 0, 1.0F * pulse, 0, FxDraw.col(SOUL, 0.9F));
                for (int i = 1; i < s.trail.size(); i++) {
                    Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                    float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                    FxDraw.ribbon(b, p, cam, a, c, 0.35F * k0, 0.35F * k1, 0, 1, FxDraw.col(PALE, 0.6F * k0), FxDraw.col(SOUL, 0.4F * k1));
                }
            });
            out.submitCustomGeometry(ps, FxDraw.translucent(SKULL), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0, 0, 0.42F * pulse, (float) Math.sin(s.ageInTicks * 0.3F) * 0.25F, 0xFFFFFFFF));
            out.submitCustomGeometry(ps, FxDraw.additive(SKULL), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0, 0, 0.42F * pulse, (float) Math.sin(s.ageInTicks * 0.3F) * 0.25F, FxDraw.col(0xFFFFFF, 0.35F)));
            super.submit(s, ps, out, camera);
            return;
        }
        if (s.kind == BoneShotEntity.JAR) {                     // vase canope qui tournoie, halo d'ame
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(SOUL, 0.35F)));
            out.submitCustomGeometry(ps, FxDraw.translucent(JAR), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F, s.ageInTicks * 0.45F, 0xFFFFFFFF));
            super.submit(s, ps, out, camera);
            return;
        }
        if (s.kind == BoneShotEntity.BANDAGE) {                 // ruban de lin oriente, ondulant
            float len = 1.4F, w = 0.16F;
            Vector3f tip = new Vector3f(s.dir).mul(len * 0.5F), tail = new Vector3f(s.dir).mul(-len * 0.5F);
            Vector3f up = Math.abs(s.dir.y) > 0.95F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0);
            float wav = (float) Math.sin(s.ageInTicks * 1.3F) * 0.5F;
            Vector3f side1 = new Vector3f(s.dir).cross(up).normalize().mul(w), side2 = new Vector3f(s.dir).cross(side1).normalize().mul(w * (0.6F + wav));
            out.submitCustomGeometry(ps, FxDraw.translucent(BANDAGE), (p, b) -> arrow(b, p, tip, tail, side1, side2, 0xFFFFFFFF));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.3F, 0, FxDraw.col(SOUL, 0.5F)));
            super.submit(s, ps, out, camera);
            return;
        }
        if (s.kind == BoneShotEntity.VENOM) {
            venom(s, ps, out, cam);
            super.submit(s, ps, out, camera);
            return;
        }
        boolean soul = s.kind == BoneShotEntity.SOUL_ARROW;
        float len = soul ? 1.6F : 0.9F, w = soul ? 0.22F : 0.12F;
        Vector3f tip = new Vector3f(s.dir).mul(len * 0.5F), tail = new Vector3f(s.dir).mul(-len * 0.5F);
        Vector3f up = Math.abs(s.dir.y) > 0.95F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0);
        Vector3f side1 = new Vector3f(s.dir).cross(up).normalize().mul(w), side2 = new Vector3f(s.dir).cross(side1).normalize().mul(w);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, soul ? 0.5F : 0.22F, 0, FxDraw.col(SOUL, soul ? 0.8F : 0.5F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                float tw = soul ? 0.22F : 0.06F;
                FxDraw.ribbon(b, p, cam, a, c, tw * k0, tw * k1, 0, 1, FxDraw.col(PALE, 0.6F * k0), FxDraw.col(SOUL, 0.5F * k1));
            }
        });
        if (soul) out.submitCustomGeometry(ps, FxDraw.additive(SOUL_ARROW), (p, b) -> arrow(b, p, tip, tail, side1, side2, FxDraw.col(0xFFFFFF, 1.0F)));
        else out.submitCustomGeometry(ps, FxDraw.translucent(s.kind == BoneShotEntity.FEATHER ? FEATHER : ARROW),
                (p, b) -> arrow(b, p, tip, tail, side1, side2, 0xFFFFFFFF));
        super.submit(s, ps, out, camera);
    }

    /** Glob de venin : boule gluante qui tremblote, halo vert, trainee de gouttes. */
    private void venom(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float wob = 1.0F + 0.08F * (float) Math.sin(s.ageInTicks * 1.7F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.55F, 0, FxDraw.col(VENOM_DARK, 0.6F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.18F * k0, 0.18F * k1, 0, 1, FxDraw.col(VENOM_LIGHT, 0.5F * k0), FxDraw.col(VENOM_DARK, 0.4F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(VENOM), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F * wob, s.ageInTicks * 0.2F, 0xFFFFFFFF));
    }

    /** Deux quads croises de la pointe (u = 0) a l'empennage (u = 1). */
    static void arrow(VertexConsumer b, PoseStack.Pose p, Vector3f tip, Vector3f tail, Vector3f s1, Vector3f s2, int col) {
        for (Vector3f s : new Vector3f[]{s1, s2})
            FxDraw.quad(b, p, new Vector3f(tip).sub(s), new Vector3f(tail).sub(s), new Vector3f(tail).add(s), new Vector3f(tip).add(s), 0, 0, 1, 1, col);
    }
}
