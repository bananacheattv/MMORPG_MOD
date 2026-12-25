package com.mmorpg.client.model.pallastre;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.pallastre.AcidBallEntity;
import com.mojang.blaze3d.vertex.PoseStack;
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

/** Boule d'acide : coeur pixel art anime face a la camera, halo lumineux et trainee qui s'amincit. */
public class AcidBallRenderer extends EntityRenderer<AcidBallEntity, AcidBallRenderer.State> {
    private static final Identifier CORE = MMORPG.id("textures/entity/pallastre/boule_acide.png");
    private static final int LIME = 0xB4F03C, DEEP = 0x5CA01A;

    public static class State extends EntityRenderState {
        boolean big;
        float age;
        final List<Vector3f> trail = new ArrayList<>();
    }

    public AcidBallRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(AcidBallEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(AcidBallEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.big = e.big();
        s.age = e.tickCount + partial;
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        float size = s.big ? 0.42F : 0.22F;
        float pulse = 1.0F + 0.08F * (float) Math.sin(s.age * 1.3F);
        ps.pushPose();
        ps.translate(0, s.big ? 0.2F : 0.1F, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 2.3F * pulse, 0, FxDraw.col(DEEP, 0.55F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.3F, 0, FxDraw.col(LIME, 0.7F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, size * 0.8F * k0, size * 0.8F * k1, 0, 1, FxDraw.col(LIME, 0.6F * k0), FxDraw.col(DEEP, 0.6F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(CORE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, size * pulse, s.age * 0.35F, 0xFFFFFFFF));
        ps.popPose();
        super.submit(s, ps, out, camera);
    }
}
