package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.feu.FireShotEntity;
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

/** Projectiles de la famille de feu : orbe de flammes qui tourbillonne (deux couches a contresens), halo et trainee de feu. */
public class FireShotRenderer extends EntityRenderer<FireShotEntity, FireShotRenderer.State> {
    private static final Identifier ORB = MMORPG.id("textures/entity/djinnar/orbe.png");
    private static final int HOT = 0xFFD86A, FIRE = 0xF06A12, DEEP = 0xC83508;

    private static final Identifier FEATHER = MMORPG.id("textures/entity/corbrase/plume.png");
    private static final Identifier LAVA = MMORPG.id("textures/entity/magmasaure/lave.png");

    public static class State extends EntityRenderState {
        int kind;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public FireShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(FireShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(FireShotEntity e, State s, float partial) {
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
        if (s.kind == FireShotEntity.FEATHER) {
            feather(s, ps, out, cam);
            super.submit(s, ps, out, camera);
            return;
        }
        if (s.kind == FireShotEntity.METEOR) {
            meteor(s, ps, out, cam);
            super.submit(s, ps, out, camera);
            return;
        }
        if (s.kind == FireShotEntity.LAVA) {
            lava(s, ps, out, cam);
            super.submit(s, ps, out, camera);
            return;
        }
        float t = s.ageInTicks, pulse = 1.0F + 0.1F * (float) Math.sin(t * 1.9F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F * pulse, 0, FxDraw.col(FIRE, 0.55F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.4F, 0, FxDraw.col(HOT, 0.8F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.28F * k0, 0.28F * k1, 0, 1, FxDraw.col(HOT, 0.7F * k0), FxDraw.col(DEEP, 0.5F * k1));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ORB), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.42F * pulse, t * 0.35F, FxDraw.col(0xFFFFFF, 1.0F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F, -t * 0.5F + 1.0F, FxDraw.col(0xFFFFFF, 0.8F));
        });
        super.submit(s, ps, out, camera);
    }

    /** Boule de lave : sphere de croute qui roule sur elle-meme, halo rouge, trainee de lave qui goutte et fume. */
    /** Meteore : grosse boule de lave en fusion, halo, et une colonne de flammes qui la suit vers le haut. */
    private void meteor(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.ageInTicks;
        out.submitCustomGeometry(ps, FxDraw.translucent(LAVA), (p, b) -> FxDraw.sphere(b, p, 0, 0, 0, 0.85F, 8, 10, t * 0.4F, FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 3.0F, t * 0.1F, FxDraw.col(DEEP, 0.6F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 1.8F, -t * 0.15F, FxDraw.col(FIRE, 0.6F));
            for (int i = 1; i <= 6; i++)
                FxDraw.billboard(b, p, cam, 0, 0.75F * i, 0, 1.7F - 0.2F * i, t * 0.2F + i, FxDraw.col(i < 3 ? FIRE : DEEP, 0.5F - 0.06F * i));
        });
    }

    private void lava(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.ageInTicks;
        out.submitCustomGeometry(ps, FxDraw.translucent(LAVA), (p, b) -> FxDraw.sphere(b, p, 0, 0, 0, 0.32F, 6, 8, t * 0.3F, FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 1.1F, 0, FxDraw.col(DEEP, 0.55F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F, 0, FxDraw.col(FIRE, 0.5F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.4F * k0, 0.4F * k1, 0, 1, FxDraw.col(FIRE, 0.6F * k0), FxDraw.col(DEEP, 0.35F * k1));
            }
        });
    }

    /** Plume de braise : ruban oriente le long du vol (pointe devant), lueur et courte trainee de braise. */
    private void feather(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f tip = new Vector3f(s.dir).mul(0.32F), tail = new Vector3f(s.dir).mul(-0.32F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FEATHER), (p, b) ->
                FxDraw.ribbon(b, p, cam, tip, tail, 0.16F, 0.16F, 0, 1, FxDraw.col(0xFFFFFF, 1.0F), FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.35F, 0, FxDraw.col(FIRE, 0.6F));
            for (int i = 1; i < Math.min(5, s.trail.size()); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / 5.0F, k1 = 1.0F - i / 5.0F;
                FxDraw.ribbon(b, p, cam, a, c, 0.12F * k0, 0.12F * k1, 0, 1, FxDraw.col(HOT, 0.5F * k0), FxDraw.col(DEEP, 0.3F * k1));
            }
        });
    }
}
