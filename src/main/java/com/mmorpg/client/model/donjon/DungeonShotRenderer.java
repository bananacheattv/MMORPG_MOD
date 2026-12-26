package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.donjon.DungeonShotEntity;
import com.mmorpg.entity.donjon.GeodraxEntity;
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

/** Tirs des boss de donjon, dessines selon leur aspect ({@link DungeonShotEntity#style()}). */
public class DungeonShotRenderer extends EntityRenderer<DungeonShotEntity, DungeonShotRenderer.State> {
    private static final Identifier GEO_SHARD = MMORPG.id("textures/entity/geodrax/eclat_tir.png");

    public static class State extends EntityRenderState {
        int style;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public DungeonShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(DungeonShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(DungeonShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.style = e.style();
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.style == DungeonShotEntity.GEODE_SHARD) geodeShard(s, ps, out, camera.orientation);
        super.submit(s, ps, out, camera);
    }

    /** Eclat d'amethyste : prisme a deux quads croises pointe en avant, halo, fine trainee lilas. */
    private void geodeShard(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f d = new Vector3f(s.dir);
        Vector3f side = new Vector3f(d).cross(0, 1, 0);
        if (side.lengthSquared() < 1.0E-4F) side.set(1, 0, 0);
        side.normalize();
        Vector3f up = new Vector3f(side).cross(d).normalize();
        float len = 0.75F, w = 0.17F;
        Vector3f tip = new Vector3f(d).mul(len * 0.5F), tail = new Vector3f(d).mul(-len * 0.5F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_SHARD), (p, b) -> {
            for (Vector3f n : new Vector3f[]{side, up}) {
                Vector3f o = new Vector3f(n).mul(w);
                FxDraw.quad(b, p, new Vector3f(tail).sub(o), new Vector3f(tail).add(o), new Vector3f(tip).add(o), new Vector3f(tip).sub(o), 0, 0, 1, 1, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(GeodraxEntity.AME, 0.55F));
            FxDraw.billboard(b, p, cam, d.x * 0.25F, d.y * 0.25F, d.z * 0.25F, 0.18F, 0, FxDraw.col(GeodraxEntity.PALE, 0.9F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.11F * k0, 0.11F * k1, 0, 1, FxDraw.col(GeodraxEntity.PALE, 0.5F * k0), FxDraw.col(GeodraxEntity.DEEP, 0.3F * k1));
            }
        });
    }
}
