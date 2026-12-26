package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.feu.SerpyreAnims;
import com.mmorpg.entity.feu.SerpyreEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Rendu du Serpyre : le modele commun, plus le jet du souffle de flammes. Le jet part de la gueule et suit le corps :
 * un flot de boules de feu qui grossissent et palissent en s'eloignant (coeur blanc, bord orange), sur 6 blocs.
 */
public class SerpyreRenderer extends FireCreatureRenderer<SerpyreEntity> {
    private static final Identifier ORB = MMORPG.id("textures/entity/djinnar/orbe.png");
    private static final int HOT = 0xFFD86A, FIRE = 0xF06A12, DEEP = 0xC83508;
    private static final double K = SerpyreEntity.RENDER_SCALE / 0.5;

    public SerpyreRenderer(EntityRendererProvider.Context c, FireCreatureModel model) {
        super(c, model, "serpyre", SerpyreAnims.COUNT, 0.8F, SerpyreEntity.RENDER_SCALE);
    }

    @Override
    public void submit(FireCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        super.submit(s, ps, out, camera);
        if (!s.anims[SerpyreAnims.SOUFFLE].isStarted() || s.deathTime > 0) return;
        float ms = s.anims[SerpyreAnims.SOUFFLE].getTimeInMillis(s.ageInTicks);
        if (ms < 600 || ms > 1650) return;
        float k = Mth.clamp((ms - 600) / 120.0F, 0.0F, 1.0F) * Mth.clamp((1650 - ms) / 150.0F, 0.0F, 1.0F);
        float yaw = s.bodyRot * Mth.DEG_TO_RAD;
        Vector3f f = new Vector3f(-Mth.sin(yaw), -0.12F, Mth.cos(yaw)).normalize();
        Vector3f o = new Vector3f(-Mth.sin(yaw) * (float) (0.78 * K), (float) (0.68 * K), Mth.cos(yaw) * (float) (0.78 * K));
        Quaternionf cam = camera.orientation;
        float t = s.ageInTicks;
        int n = 14;
        out.submitCustomGeometry(ps, FxDraw.additive(ORB), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float u = ((t * 0.09F) + i / (float) n) % 1.0F;              // 0 = gueule, 1 = bout du jet
                float d = u * 6.0F, size = 0.25F + u * 1.3F;
                float wob = Mth.sin(i * 2.3F + t * 0.4F) * 0.15F * u;
                Vector3f c = new Vector3f(f).mul(d).add(o).add(wob, wob * 0.5F, -wob);
                float a = k * (u < 0.1F ? u / 0.1F : 1.0F - (u - 0.1F) / 0.9F);
                FxDraw.billboard(b, p, cam, c.x, c.y, c.z, size, t * 0.3F + i, FxDraw.col(0xFFFFFF, 0.9F * a));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float u = (i + 0.5F) / 6.0F;
                Vector3f c = new Vector3f(f).mul(u * 5.5F).add(o);
                FxDraw.billboard(b, p, cam, c.x, c.y, c.z, 0.6F + u * 1.8F, 0, FxDraw.col(i < 2 ? HOT : i < 4 ? FIRE : DEEP, 0.45F * k * (1.0F - u * 0.6F)));
            }
            FxDraw.ground(b, p, f.x * 3.0F, 0.05F, f.z * 3.0F, 2.6F, 0, FxDraw.col(FIRE, 0.3F * k));
        });
    }
}
