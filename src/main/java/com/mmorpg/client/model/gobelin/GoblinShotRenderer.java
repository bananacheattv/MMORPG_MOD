package com.mmorpg.client.model.gobelin;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.gobelin.GoblinShotEntity;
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

/** Projectiles des gobelins : sprite pixel art face a la camera (qui tournoie pour les dagues), halo et trainee colores. */
public class GoblinShotRenderer extends EntityRenderer<GoblinShotEntity, GoblinShotRenderer.State> {
    private static final Identifier[] SPRITE = {MMORPG.id("textures/entity/gobelin_surineur/dague_tir.png")};
    private static final int[] GLOW = {0x9A5CF0};
    private static final int[] DEEP = {0x4A1A80};
    private static final float[] SIZE = {0.34F};

    public static class State extends EntityRenderState {
        int kind;
        float age;
        final List<Vector3f> trail = new ArrayList<>();
    }

    public GoblinShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(GoblinShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(GoblinShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = Math.min(e.kind(), SPRITE.length - 1);
        s.age = e.tickCount + partial;
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        float size = SIZE[s.kind];
        int glow = GLOW[s.kind], deep = DEEP[s.kind];
        ps.pushPose();
        ps.translate(0, 0.1F, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.8F, 0, FxDraw.col(deep, 0.5F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, size * 0.4F * k0, size * 0.4F * k1, 0, 1, FxDraw.col(glow, 0.55F * k0), FxDraw.col(deep, 0.4F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SPRITE[s.kind]), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, size, -s.age * 0.9F, 0xFFFFFFFF));
        ps.popPose();
        super.submit(s, ps, out, camera);
    }
}
