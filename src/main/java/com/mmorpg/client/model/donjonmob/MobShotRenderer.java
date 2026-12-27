package com.mmorpg.client.model.donjonmob;

import com.mmorpg.entity.donjonmob.MobShot;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/** Tirs des mobs de donjon : dessines par le peintre de leur style ({@link MobFxStyles}). */
public class MobShotRenderer extends EntityRenderer<MobShot, MobShotRenderer.State> {
    public static class State extends EntityRenderState {
        public int style, seed;
        public float age;
        /** Direction du vol (normee). */
        public final Vector3f dir = new Vector3f(0, 0, 1);
        /** Positions precedentes, relatives au tir (la plus recente d'abord). */
        public final List<Vector3f> trail = new ArrayList<>();
    }

    public MobShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(MobShot entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(MobShot e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.style = e.style();
        s.seed = e.getId();
        s.age = e.tickCount + partial;
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        MobFxStyles.ShotPainter p = MobFxStyles.SHOTS.get(s.style);
        if (p != null) p.paint(s, ps, out, camera.orientation);
        super.submit(s, ps, out, camera);
    }
}
