package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.glace.FrostShotEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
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

/** Projectiles de la famille des glaces : bloc de glace qui tournoie (cube translucide coiffe de neige), halo et trainee de givre. */
public class FrostShotRenderer extends EntityRenderer<FrostShotEntity, FrostShotRenderer.State> {
    private static final Identifier BLOCK = MMORPG.id("textures/entity/yetigel/bloc.png");
    private static final Identifier SPIKE = MMORPG.id("textures/entity/cervigel/pic.png");
    private static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF;

    public static class State extends EntityRenderState {
        int kind, seed;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public FrostShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(FrostShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(FrostShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.seed = e.getId();
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y + 0.35), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        if (s.kind == FrostShotEntity.SHARD) {
            shard(s, ps, out, cam);
            super.submit(s, ps, out, camera);
            return;
        }
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0.35F, 0, 0.75F, 0, FxDraw.col(FROST, 0.45F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.32F * k0, 0.32F * k1, 0, 1, FxDraw.col(PALE, 0.45F * k0), FxDraw.col(FROST, 0.3F * k1));
            }
        });
        ps.pushPose();
        ps.translate(0, 0.35, 0);
        float t = s.ageInTicks;
        ps.rotateDegrees(Axis.YP, t * 9.0F + s.seed * 37);
        ps.rotateDegrees(Axis.XP, t * 17.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BLOCK), (p, b) -> cube(b, p, 0.34F, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(BLOCK), (p, b) -> cube(b, p, 0.345F, FxDraw.col(0xFFFFFF, 0.22F)));
        ps.popPose();
        super.submit(s, ps, out, camera);
    }

    /** Glacon : pointe de glace (deux quads croises) orientee selon la vitesse, halo et fine trainee de givre. */
    private void shard(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float len = 0.95F, w = 0.13F;
        Vector3f tip = new Vector3f(s.dir).mul(len * 0.5F), tail = new Vector3f(s.dir).mul(-len * 0.5F);
        tip.y += 0.12F;
        tail.y += 0.12F;
        Vector3f up = Math.abs(s.dir.y) > 0.95F ? new Vector3f(1, 0, 0) : new Vector3f(0, 1, 0);
        Vector3f s1 = new Vector3f(s.dir).cross(up).normalize().mul(w), s2 = new Vector3f(s.dir).cross(s1).normalize().mul(w);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.3F, 0, FxDraw.col(FROST, 0.6F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = new Vector3f(s.trail.get(i - 1)).add(0, -0.23F, 0), c = new Vector3f(s.trail.get(i)).add(0, -0.23F, 0);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.08F * k0, 0.08F * k1, 0, 1, FxDraw.col(PALE, 0.6F * k0), FxDraw.col(FROST, 0.4F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            for (Vector3f sd : new Vector3f[]{s1, s2})                 // pointe en haut de la texture = avant du glacon
                FxDraw.quad(b, p, new Vector3f(tail).sub(sd), new Vector3f(tail).add(sd), new Vector3f(tip), new Vector3f(tip), 0, 0, 1, 1, 0xFFFFFFFF);
        });
    }

    /** Cube centre de demi-cote h ; la texture (16x32) donne la face (haut) et le dessus enneige (bas). */
    private static void cube(VertexConsumer b, PoseStack.Pose p, float h, int col) {
        Vector3f[] c = new Vector3f[8];
        for (int i = 0; i < 8; i++) c[i] = new Vector3f((i & 1) == 0 ? -h : h, (i & 2) == 0 ? -h : h, (i & 4) == 0 ? -h : h);
        int[][] faces = {{0, 1, 3, 2}, {5, 4, 6, 7}, {4, 0, 2, 6}, {1, 5, 7, 3}, {4, 5, 1, 0}};
        for (int[] f : faces) FxDraw.quad(b, p, c[f[0]], c[f[1]], c[f[2]], c[f[3]], 0, 0, 1, 0.5F, col);
        FxDraw.quad(b, p, c[2], c[3], c[7], c[6], 0, 0.5F, 1, 1, col);           // dessus enneige
    }
}
