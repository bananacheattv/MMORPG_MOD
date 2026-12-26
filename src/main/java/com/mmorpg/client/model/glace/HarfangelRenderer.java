package com.mmorpg.client.model.glace;

import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.glace.HarfangelAnims;
import com.mmorpg.entity.glace.HarfangelEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Rendu du Harfangel : modele commun + voile d'aurore et yeux embrases du regard boreal (eclat et faisceaux au moment du
 * gel), croissants de vent de la bourrasque qui filent vers l'avant.
 */
public class HarfangelRenderer extends GlaceCreatureRenderer<HarfangelEntity> {
    private static final net.minecraft.resources.Identifier AURORA = com.mmorpg.MMORPG.id("textures/entity/harfangel/aurore.png");
    private static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF, AURORA_A = 0x6FF2C8, AURORA_B = 0x7FB8FF, AURORA_C = 0xB59BFF;

    public HarfangelRenderer(EntityRendererProvider.Context c, GlaceCreatureModel model) {
        super(c, model, "harfangel", HarfangelAnims.COUNT, 0.8F);
    }

    @Override
    public void extractRenderState(HarfangelEntity e, GlaceCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        s.bodyYaw = Mth.lerp(partial, e.yBodyRotO, e.yBodyRot);
        s.fx = s.fx2 = s.fx3 = 0.0F;
        int a = e.clientAttack();
        if (a == HarfangelAnims.REGARD) {
            float t = e.animMillis(a) / 50.0F, strike = e.strikeTick(a);
            s.fx = Mth.clamp((t - HarfangelEntity.GAZE_CHARGE + 6) / (strike - HarfangelEntity.GAZE_CHARGE + 6), 0.0F, 1.0F)
                    * Mth.clamp((strike + 10 - t) / 6.0F, 0.0F, 1.0F);
            if (t >= strike) s.fx3 = 1.0F - Mth.clamp((t - strike) / 8.0F, 0.0F, 1.0F);
        } else if (a == HarfangelAnims.BOURRASQUE) {
            float t = e.animMillis(a) / 50.0F, strike = e.strikeTick(a);
            if (t >= strike - 1 && t < strike + 12) s.fx2 = (t - strike + 1) / 13.0F;
        }
    }

    @Override
    public void submit(GlaceCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        super.submit(s, ps, out, camera);
        if (s.deathTime > 0.0F) return;
        float yaw = s.bodyYaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw), sx = -fz, sz = fx;
        Quaternionf cam = camera.orientation;
        float t = s.ageInTicks;
        if (s.fx > 0.0F) aurora(s.fx, t, fx, fz, sx, sz, ps, out, cam);
        if (s.fx > 0.0F || s.fx3 > 0.0F) eyes(s.fx, s.fx3, t, fx, fz, sx, sz, ps, out, cam);
        if (s.fx2 > 0.0F) gust(s.fx2, fx, fz, sx, sz, ps, out, cam);
    }

    /** Voile d'aurore : rideaux verticaux ondulants derriere et au-dessus du harfang. */
    private static void aurora(float k, float t, float fx, float fz, float sx, float sz, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(AURORA), (p, b) -> {
            int n = 26;
            for (int i = 0; i < n; i++) {                       // colonne d'aurore tout autour du harfang
                float ang = Mth.TWO_PI * i / n + t * 0.02F, wave = Mth.sin(t * 0.18F + i * 0.9F) * 0.22F;
                float rad = 1.7F + wave, x = Mth.cos(ang) * rad, z = Mth.sin(ang) * rad;
                float y0 = 0.1F + 0.25F * Mth.sin(i * 1.7F), y1 = y0 + (2.0F + 0.7F * Mth.sin(t * 0.11F + i * 1.3F)) * (0.35F + 0.65F * k);
                int c0 = i % 3 == 0 ? AURORA_A : i % 3 == 1 ? AURORA_B : AURORA_A;
                float a = k * (0.6F + 0.3F * Mth.sin(t * 0.3F + i));
                float tw = Mth.cos(ang) * wave, tz = Mth.sin(ang) * wave;
                FxDraw.ribbon(b, p, cam, new Vector3f(x, y0, z), new Vector3f(x + tw, y1, z + tz), 0.5F, 0.75F, 0, 1,
                        FxDraw.col(c0, Math.min(1.0F, a * 1.4F)), FxDraw.col(AURORA_C, 0.2F * a));
                FxDraw.ribbon(b, p, cam, new Vector3f(x, y0 + 0.1F, z), new Vector3f(x + tw, (y0 + y1) * 0.55F, z + tz), 0.16F, 0.22F, 0, 1,
                        FxDraw.col(PALE, a), FxDraw.col(c0, 0.0F));
            }
        });
    }

    /** Yeux embrases ; a l'eclat, halo blanc et deux faisceaux de givre vers l'avant. */
    private static void eyes(float k, float flash, float t, float fx, float fz, float sx, float sz, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float ex = fx * 0.36F, ey = 1.05F, ez = fz * 0.36F;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float pulse = 0.8F + 0.2F * Mth.sin(t * (0.8F + k));
            for (int side = -1; side <= 1; side += 2)
                FxDraw.billboard(b, p, cam, ex + sx * 0.13F * side, ey, ez + sz * 0.13F * side, 0.18F + 0.25F * k + 0.5F * flash, 0,
                        FxDraw.col(PALE, Math.min(1.0F, k * pulse + flash)));
            if (flash > 0.0F) FxDraw.billboard(b, p, cam, ex, ey, ez, 2.6F * flash + 0.6F, t * 0.05F, FxDraw.col(FROST, 0.8F * flash));
        });
        if (flash <= 0.0F) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.STREAK), (p, b) -> {
            for (int side = -1; side <= 1; side += 2) {
                Vector3f from = new Vector3f(ex + sx * 0.13F * side, ey, ez + sz * 0.13F * side);
                Vector3f to = new Vector3f(from.x + fx * 9.0F, ey - 1.6F, from.z + fz * 9.0F);
                FxDraw.ribbon(b, p, cam, from, to, 0.16F * flash, 0.9F * flash, 0, 1, FxDraw.col(PALE, flash), FxDraw.col(FROST, 0.0F));
            }
        });
    }

    /** Bourrasque : croissants de vent glace qui filent vers l'avant en s'elargissant. */
    private static void gust(float k, float fx, float fz, float sx, float sz, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) -> {
            Vector3f e1 = new Vector3f(sx, 0, sz), e2 = new Vector3f(0, 1, 0);
            for (int w = 0; w < 4; w++) {                    // anneaux de vent qui filent vers l'avant et vers le bas
                float q = k - w * 0.1F;
                if (q <= 0.0F || q >= 1.0F) continue;
                float d = 0.6F + q * 6.5F, r = 0.45F + q * 1.3F, a = (1.0F - q) * 0.9F;
                Vector3f c = new Vector3f(fx * d, 0.7F - q * 1.6F, fz * d);
                Vector3f up = new Vector3f(fx * 0.35F, 1.0F, fz * 0.35F).normalize();
                FxDraw.arc(b, p, c, e1, up, r - 0.22F, r + 0.22F, 0, Mth.TWO_PI, 28, FxDraw.colA(w % 2 == 0 ? 0x7CC4EA : 0x9AD6F2, a));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(AURORA), (p, b) -> {
            for (int i = 0; i < 12; i++) {                   // traits de vent
                float q = (k * 1.2F + i * 0.083F) % 1.0F, side = (i - 5.5F) * 0.32F, h = 0.9F - (i % 4) * 0.35F;
                float d0 = 0.5F + q * 7.5F, d1 = d0 + 1.6F, a = (1.0F - q) * Math.min(1.0F, (1.0F - k) * 3.0F);
                Vector3f from = new Vector3f(fx * d0 + sx * side * (1 + q), h - q * 1.3F, fz * d0 + sz * side * (1 + q));
                Vector3f to = new Vector3f(fx * d1 + sx * side * (1 + q), h - q * 1.3F - 0.25F, fz * d1 + sz * side * (1 + q));
                FxDraw.ribbon(b, p, cam, to, from, 0.1F, 0.22F, 0, 1, FxDraw.colA(0x8FD0F0, a), FxDraw.colA(PALE, a));
            }
        });
    }
}
