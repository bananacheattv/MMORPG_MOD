package com.mmorpg.client.model.acide;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.acide.AcidShotEntity;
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

/** Projectiles de la famille du Pallastre : sprite pixel art qui tourne face a la camera, halo et trainee. */
public class AcidShotRenderer extends EntityRenderer<AcidShotEntity, AcidShotRenderer.State> {
    private static final Identifier[] SPRITE = {MMORPG.id("textures/entity/veneflore/graine.png"),
            MMORPG.id("textures/entity/ailestre/ecaille_tir.png"), MMORPG.id("textures/entity/bourdastre/dard.png"),
            MMORPG.id("textures/entity/bourdastre/goutte_miel.png"), MMORPG.id("textures/entity/scolastre/glaviot.png")};
    private static final int LIME = 0xB4F03C, DEEP = 0x5CA01A;

    public static class State extends EntityRenderState {
        int kind;
        float age;
        final List<Vector3f> trail = new ArrayList<>();
    }

    public AcidShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(AcidShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(AcidShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.age = e.tickCount + partial;
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        float size = switch (s.kind) {
            case AcidShotEntity.SCALE -> 0.2F;
            case AcidShotEntity.HONEY -> 0.3F;
            case AcidShotEntity.SPIT -> 0.24F;
            default -> 0.16F;
        };
        ps.pushPose();
        ps.translate(0, 0.1F, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 2.2F, 0, FxDraw.col(DEEP, 0.5F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, size * 0.5F * k0, size * 0.5F * k1, 0, 1, FxDraw.col(LIME, 0.5F * k0), FxDraw.col(DEEP, 0.5F * k1));
            }
        });
        Identifier tex = SPRITE[Math.min(s.kind, SPRITE.length - 1)];
        out.submitCustomGeometry(ps, FxDraw.translucent(tex), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, size,
                s.kind == AcidShotEntity.STINGER || s.kind == AcidShotEntity.HONEY ? 0.0F : s.age * 0.6F, 0xFFFFFFFF));
        ps.popPose();
        super.submit(s, ps, out, camera);
    }
}
