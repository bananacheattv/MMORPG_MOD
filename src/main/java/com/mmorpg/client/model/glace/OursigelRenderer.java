package com.mmorpg.client.model.glace;

import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.glace.OursigelAnims;
import com.mmorpg.entity.glace.OursigelEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;

/** Rendu de l'Oursigel : modele commun + cone de blizzard (brume lumineuse qui jaillit de la gueule et s'evase). */
public class OursigelRenderer extends GlaceCreatureRenderer<OursigelEntity> {
    private static final int FROST = 0x6CC6EC, PALE = 0xD8F4FF;

    public OursigelRenderer(EntityRendererProvider.Context c, GlaceCreatureModel model) {
        super(c, model, "oursigel", OursigelAnims.COUNT, 0.9F);
    }

    @Override
    public void extractRenderState(OursigelEntity e, GlaceCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        s.bodyYaw = Mth.lerp(partial, e.yBodyRotO, e.yBodyRot);
        float fx = 0.0F;
        if (e.clientAttack() == OursigelAnims.SOUFFLE) {
            float ms = e.animMillis(OursigelAnims.SOUFFLE), a = OursigelEntity.BREATH_START * 50.0F, b = OursigelEntity.BREATH_END * 50.0F;
            if (ms > a - 60 && ms < b + 250) fx = Mth.clamp((ms - a + 60) / 160.0F, 0.0F, 1.0F) * Mth.clamp((b + 250 - ms) / 300.0F, 0.0F, 1.0F);
        }
        s.fx = fx;
    }

    @Override
    public void submit(GlaceCreatureRenderState s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        super.submit(s, ps, out, camera);
        if (s.fx <= 0.0F || s.deathTime > 0.0F) return;
        float k = s.fx, t = s.ageInTicks;
        float yaw = s.bodyYaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        Quaternionf cam = camera.orientation;
        float ox = fx * 1.35F, oy = 0.85F, oz = fz * 1.35F;
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 14; i++) {                    // bouffees qui avancent le long du cone
                float d = ((i / 14.0F + t * 0.09F) % 1.0F) * 7.0F;
                float size = 0.35F + d * 0.42F, a = k * 0.75F * (1.0F - d / 7.5F);
                float wob = Mth.sin(t * 0.7F + i * 2.1F) * d * 0.08F;
                FxDraw.billboard(b, p, cam, ox + fx * d - fz * wob, oy - d * 0.06F, oz + fz * d + fx * wob, size, t * 0.1F + i, FxDraw.colA(i % 2 == 0 ? 0xB8E6FA : FROST, a));
            }
            FxDraw.billboard(b, p, cam, ox, oy, oz, 0.6F, 0, FxDraw.colA(PALE, 0.8F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.STREAK), (p, b) -> {
            for (int i = 0; i < 9; i++) {                     // traits de vent glace
                float ph = (i * 0.37F + t * 0.13F) % 1.0F, sp = (i - 4) * 0.09F;
                float dx = fx * Mth.cos(sp) - fz * Mth.sin(sp), dz = fz * Mth.cos(sp) + fx * Mth.sin(sp);
                float d0 = ph * 6.0F, d1 = d0 + 1.4F;
                FxDraw.ribbon(b, p, cam, new org.joml.Vector3f(ox + dx * d0, oy - d0 * 0.06F + (i % 3 - 1) * 0.15F, oz + dz * d0),
                        new org.joml.Vector3f(ox + dx * d1, oy - d1 * 0.06F + (i % 3 - 1) * 0.15F, oz + dz * d1), 0.06F, 0.12F, 0, 1,
                        FxDraw.colA(0x8FD6F5, k * 0.8F), FxDraw.colA(FROST, k * 0.1F));
            }
        });
    }
}
