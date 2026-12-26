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
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/** Projectiles des gobelins : sprite pixel art face a la camera (qui tournoie pour les dagues), halo et trainee colores. */
public class GoblinShotRenderer extends EntityRenderer<GoblinShotEntity, GoblinShotRenderer.State> {
    private static final Identifier BOMB = MMORPG.id("textures/entity/gobelin_artificier/bombe_tir.png");
    private static final Identifier ARROW = MMORPG.id("textures/entity/gobelin_archer/fleche_tir.png");
    private static final Identifier[] SPRITE = {MMORPG.id("textures/entity/gobelin_surineur/dague_tir.png"), ARROW, ARROW, ARROW, ARROW,
            MMORPG.id("textures/entity/gobelin_chaman/orbe_tir.png"), BOMB, BOMB, BOMB, MMORPG.id("textures/entity/gobelin_artificier/fiole_tir.png")};
    private static final int[] GLOW = {0x9A5CF0, 0x3CE0D0, 0x3CE0D0, 0x7AE8DC, 0x3CE0D0, 0xFFD84A, 0xFF7A1A, 0xFF7A1A, 0xFF7A1A, 0x7EE03A};
    private static final int[] DEEP = {0x4A1A80, 0x11625E, 0x11625E, 0x1C8F86, 0x11625E, 0xB07010, 0x7A2A06, 0x7A2A06, 0x7A2A06, 0x2E7410};
    private static final float[] SIZE = {0.34F, 0.34F, 0.3F, 0.4F, 0.34F, 0.45F, 0.42F, 0.26F, 0.55F, 0.32F};
    /** Longueur de la fleche dessinee (blocs). */
    private static final float ARROW_LEN = 1.25F;

    public static class State extends EntityRenderState {
        int kind;
        float age;
        final List<Vector3f> trail = new ArrayList<>();
        final Vector3f dir = new Vector3f(1, 0, 0);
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
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind >= 1 && s.kind <= 4) {
            submitArrow(s, ps, out, camera);
            return;
        }
        Quaternionf cam = camera.orientation;
        float size = SIZE[s.kind];
        int glow = GLOW[s.kind], deep = DEEP[s.kind];
        ps.pushPose();
        ps.translate(0, 0.1F, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.8F, 0, FxDraw.col(deep, 0.5F));
            if (s.kind >= GoblinShotEntity.BOMB && s.kind <= GoblinShotEntity.CLUSTER) {   // meche allumee
                float f = 0.5F + 0.5F * Mth.sin(s.age * 2.1F);
                FxDraw.billboard(b, p, cam, 0, size * 0.9F, 0, size * (0.45F + 0.25F * f), 0, FxDraw.col(0xFFC04A, 0.9F));
            }
            if (s.kind == GoblinShotEntity.ORB) FxDraw.billboard(b, p, cam, 0, 0, 0, size * (1.1F + 0.15F * Mth.sin(s.age * 0.8F)), 0, FxDraw.col(glow, 0.8F));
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

    /** Fleche : ruban texture oriente selon la vitesse (empennage a l'arriere, pointe de cristal devant), halo et trainee. */
    private void submitArrow(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        Quaternionf cam = camera.orientation;
        float size = SIZE[s.kind];
        int glow = GLOW[s.kind], deep = DEEP[s.kind];
        Vector3f head = new Vector3f(s.dir).mul(ARROW_LEN * 0.5F), tail = new Vector3f(s.dir).mul(-ARROW_LEN * 0.5F);
        ps.pushPose();
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, head.x, head.y, head.z, size * 1.4F, 0, FxDraw.col(glow, 0.75F));
            FxDraw.ribbon(b, p, cam, tail, head, size * 0.5F, size * 0.6F, 0, 1, FxDraw.col(deep, 0.25F), FxDraw.col(glow, 0.5F));
            Vector3f prev = tail;
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f c = new Vector3f(s.trail.get(i)).add(tail);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, prev, c, size * 0.3F * k0, size * 0.3F * k1, 0, 1, FxDraw.col(glow, 0.7F * k0), FxDraw.col(deep, 0.4F * k1));
                prev = c;
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SPRITE[s.kind]), (p, b) -> FxDraw.ribbon(b, p, cam, tail, head, size * 0.4F, size * 0.4F, 0, 1,
                0xFFFFFFFF, 0xFFFFFFFF));
        ps.popPose();
        super.submit(s, ps, out, camera);
    }
}
