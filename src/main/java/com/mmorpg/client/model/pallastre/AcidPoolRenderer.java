package com.mmorpg.client.model.pallastre;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.pallastre.AcidPoolEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

/**
 * Flaque d'acide : decal pose au sol dont la texture est un flipbook 4 x 4 (16 images de remous pixel art),
 * un second calque plus petit qui tourne en sens inverse, et un lisere lumineux qui pulse.
 */
public class AcidPoolRenderer extends EntityRenderer<AcidPoolEntity, AcidPoolRenderer.State> {
    private static final Identifier FLIPBOOK = MMORPG.id("textures/entity/pallastre/flaque_acide.png");
    private static final int LIME = 0x9EE636;

    public static class State extends EntityRenderState {
        float radius, age, rot;
    }

    public AcidPoolRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(AcidPoolEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(AcidPoolEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.radius = e.radius(partial);
        s.age = e.tickCount + partial;
        s.rot = (e.getId() * 0.618F) % 1.0F * Mth.TWO_PI;
    }

    /** Quad horizontal tourne, avec une image du flipbook. */
    private static void decal(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float y, float h, float rot, int frame, int col) {
        float c = Mth.cos(rot) * h, sn = Mth.sin(rot) * h;
        float u0 = (frame % 4) / 4.0F, v0 = (frame / 4) / 4.0F;
        FxDraw.quad(b, p, new Vector3f(-c + sn, y, -sn - c), new Vector3f(c + sn, y, sn - c), new Vector3f(c - sn, y, sn + c),
                new Vector3f(-c - sn, y, -sn + c), u0, v0, u0 + 0.25F, v0 + 0.25F, col);
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.radius < 0.05F) return;
        int frame = ((int) (s.age / 2.0F)) % 16;
        int frame2 = ((int) (s.age / 2.0F) + 7) % 16;
        float h = s.radius * 1.12F;                 // la texture garde une marge autour de la flaque
        out.submitCustomGeometry(ps, FxDraw.translucent(FLIPBOOK), (p, b) -> {
            decal(b, p, 0.03F, h, s.rot, frame, 0xFFFFFFFF);
            decal(b, p, 0.035F, h * 0.62F, -s.rot - s.age * 0.01F, frame2, 0xB0FFFFFF);
        });
        float pulse = 0.35F + 0.15F * Mth.sin(s.age * 0.25F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.ground(b, p, 0, 0.045F, 0, s.radius * 1.25F, 0, FxDraw.col(LIME, pulse)));
        super.submit(s, ps, out, camera);
    }
}
