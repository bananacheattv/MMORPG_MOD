package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.end.EndShotEntity;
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

/** Projectiles de la famille de l'End : boule du neant (tourbillon texture qui tourne, double halo additif, trainee). */
public class EndShotRenderer extends EntityRenderer<EndShotEntity, EndShotRenderer.State> {
    private static final Identifier ORB = MMORPG.id("textures/entity/dracith/boule.png");
    private static final Identifier SEEKER = MMORPG.id("textures/entity/necrith/orbe.png");
    static final int VOID = 0xB04EE6, PALE = 0xF6DCFF, DEEP = 0x4F0E78;

    public static class State extends EntityRenderState {
        int kind;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public EndShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(EndShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(EndShotEntity e, State s, float partial) {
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
        if (s.kind == EndShotEntity.ORB) orb(s, ps, out, cam);
        else if (s.kind == EndShotEntity.SEEKER) seeker(s, ps, out, cam);
        super.submit(s, ps, out, camera);
    }

    private void orb(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float pulse = 1.0F + 0.12F * (float) Math.sin(s.ageInTicks * 1.3F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 1.1F * pulse, 0, FxDraw.col(DEEP, 0.7F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F * pulse, 0, FxDraw.col(VOID, 0.8F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.3F * k0, 0.3F * k1, 0, 1, FxDraw.col(VOID, 0.6F * k0), FxDraw.col(DEEP, 0.4F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(ORB), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.42F * pulse, s.ageInTicks * 0.35F, 0xFFFFFFFF);
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F, -s.ageInTicks * 0.5F + 1.0F, FxDraw.colA(0xFFFFFF, 0.7F));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.22F, 0, FxDraw.col(PALE, 0.9F)));
    }

    /** Orbe du Necrith : oeil d'etoile qui tourne, halo palpitant, longue trainee fine (on voit sa courbe). */
    private void seeker(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float pulse = 1.0F + 0.2F * (float) Math.sin(s.ageInTicks * 2.1F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.75F * pulse, 0, FxDraw.col(VOID, 0.75F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.2F * k0, 0.2F * k1, 0, 1, FxDraw.col(VOID, 0.7F * k0), FxDraw.col(DEEP, 0.4F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SEEKER), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F * pulse, s.ageInTicks * 0.25F, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.16F, 0, FxDraw.col(PALE, 0.95F)));
    }
}
