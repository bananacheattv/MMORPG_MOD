package com.mmorpg.client.model.donjonmob;

import com.mmorpg.entity.donjonmob.MobHazard;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;

/** Zones des mobs de donjon : dessinees par le peintre de leur style ({@link MobFxStyles}). */
public class MobHazardRenderer extends EntityRenderer<MobHazard, MobHazardRenderer.State> {
    public static class State extends EntityRenderState {
        public int kind, style, life, delay, seed;
        public float radius, age, yaw;
    }

    public MobHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(MobHazard entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(MobHazard e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.style = e.style();
        s.life = e.life();
        s.delay = e.delay();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.yaw = e.getYRot();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        MobFxStyles.HazardPainter p = MobFxStyles.HAZARDS.get(s.style);
        if (p != null) p.paint(s, ps, out, camera.orientation);
        super.submit(s, ps, out, camera);
    }
}
