package com.mmorpg.client.model.donjonmob.jardins;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.jardins.JardinsMobs;
import com.mmorpg.entity.donjonmob.jardins.TopiaireAnims;
import com.mmorpg.entity.donjonmob.jardins.TopiaireEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs des Jardins Suspendus : rendus, couches de modele et peintres des tirs et des zones. */
public final class JardinsMobsClient {
    private static final Identifier FEUILLES = tex("feuilles"), HAIES = tex("haies"), TERRE = tex("terre"), COUPE = tex("coupe"),
            TOURBILLON = tex("tourbillon"), ECLAT = tex("eclat");

    private JardinsMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/jardins_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(JardinsMobs.TOPIAIRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TopiaireModel.LAYER), TopiaireModel.animations(), TopiaireAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "topiaire", TopiaireAnims.COUNT, 0.9F, TopiaireEntity.RENDER_SCALE));
        MobFxStyles.hazard(TopiaireEntity.STYLE_COUPE, JardinsMobsClient::shearCut);
        MobFxStyles.hazard(TopiaireEntity.STYLE_FRAPPE, JardinsMobsClient::fistSlam);
        MobFxStyles.hazard(TopiaireEntity.STYLE_HAIES, JardinsMobsClient::hedgeLine);
        MobFxStyles.hazard(TopiaireEntity.STYLE_TONTE, JardinsMobsClient::leafWhirl);
        MobFxStyles.hazard(TopiaireEntity.STYLE_CHUTE, JardinsMobsClient::leafFall);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(TopiaireModel.LAYER, TopiaireModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ aides

    /** Image f (0..3) d'une bande de 4 images, en billboard. */
    static void frame4(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, int f, float roll, int col) {
        float u0 = Mth.clamp(f, 0, 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    /** Panneau vertical qui tourne autour de l'axe y pour faire face a la camera (pied en (x, y, z)), u0..u1 de la texture. */
    static void upright(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float w, float h, float u0, float u1, int col) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        float rx = l < 1e-3F ? 1 : r.x / l * w, rz = l < 1e-3F ? 0 : r.z / l * w;
        FxDraw.quad(b, p, new Vector3f(x - rx, y, z - rz), new Vector3f(x + rx, y, z + rz), new Vector3f(x + rx, y + h, z + rz),
                new Vector3f(x - rx, y + h, z - rz), u0, 0, u1, 1, col);
    }

    // ------------------------------------------------------------------------------------------ peintres : Topiaire

    /** Coup de cisaille : deux croissants d'acier qui se croisent en X devant lui, feuilles coupees projetees en avant. */
    private static void shearCut(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c = new Vector3f(fwd).mul(-0.9F);
        out.submitCustomGeometry(ps, FxDraw.additive(COUPE), (p, b) -> {
            for (int k = 0; k < 2; k++) {
                float tilt = k == 0 ? 0.55F : -0.55F;
                Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(0, 1, 0).add(new Vector3f(right).mul(tilt)).normalize();
                float a0 = k == 0 ? 1.6F : -1.6F, a1 = k == 0 ? -0.5F : 0.5F, end = a0 + (a1 - a0) * sweep;
                FxDraw.arc(b, p, c, e1, e2, s.radius * 0.6F, s.radius, Math.min(a0, end), Math.max(a0, end), 12, FxDraw.col(0xFFFFFF, fade));
                FxDraw.arc(b, p, c, e1, e2, s.radius * 0.65F, s.radius * 0.95F, Math.min(a0, end), Math.max(a0, end), 12, FxDraw.col(JardinsMobs.FEUILLE, 0.4F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            float k = Mth.clamp(1.0F - Math.abs(t - 1.5F) / 2.5F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, fwd.x * 0.4F, 0, fwd.z * 0.4F, 0.4F + 0.5F * k, s.seed, FxDraw.col(0xFFFFFF, 0.8F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 113L);
            for (int i = 0; i < 9; i++) {
                float a = (rnd.nextFloat() - 0.5F) * 1.6F, sp = 0.06F + rnd.nextFloat() * 0.08F, vy = 0.04F + rnd.nextFloat() * 0.08F;
                float dx = fwd.x * Mth.cos(a) - fwd.z * Mth.sin(a), dz = fwd.z * Mth.cos(a) + fwd.x * Mth.sin(a);
                float u = Math.max(0.0F, t - 1.0F);
                float y = (rnd.nextFloat() - 0.5F) * 0.6F + vy * u - 0.012F * u * u;
                frame4(b, p, cam, dx * (0.3F + sp * u), y, dz * (0.3F + sp * u), 0.16F + rnd.nextFloat() * 0.1F, rnd.nextInt(4), u * 0.5F + i,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Poing de buis abattu : onde de choc au sol, mottes de terre et feuilles qui giclent. */
    private static void fistSlam(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, 0.4F + s.radius * g, s.seed, FxDraw.col(JardinsMobs.FEUILLE, 0.6F * k)));
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 127L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.3F + 0.08F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F + 0.03F * t, Mth.sin(a) * r, 0.45F + 0.05F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.8F * k * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.06F, vy = 0.12F + rnd.nextFloat() * 0.12F;
                float y = vy * t - 0.014F * t * t;
                if (y < -0.1F) continue;
                frame4(b, p, cam, Mth.cos(a) * sp * t, 0.1F + y, Mth.sin(a) * sp * t, 0.14F + rnd.nextFloat() * 0.1F, rnd.nextInt(4), t * 0.4F + i, 0xFFFFFFFF);
            }
        });
    }

    /**
     * Ligne de haies : une haie taillee jaillit du sol a chaque pointe (une par tick), deborde un peu, reste dressee puis
     * rentre en terre ; motte de terre et feuilles a chaque sortie.
     */
    private static void hedgeLine(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay;
        int n = Math.max(1, (int) (s.radius / MobHazard.LINE_STEP));
        float yaw = s.yaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.translucent(HAIES), (p, b) -> {
            Random rnd = new Random(s.seed * 137L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, side = (rnd.nextFloat() - 0.5F) * 0.4F;
                float x = fx * dist - fz * side, z = fz * dist + fx * side;
                float u = t - d - i, sz = 0.75F + rnd.nextFloat() * 0.25F + 0.03F * i;
                int f = rnd.nextInt(4);
                if (u < 0) continue;
                float rise = FxDraw.ease(Mth.clamp(u / 3.0F, 0.0F, 1.0F)) * (1.0F + 0.18F * Mth.sin(Mth.clamp(u / 5.0F, 0.0F, 1.0F) * Mth.PI));
                float sink = Mth.clamp((t - (s.life - 12.0F + i * 0.6F)) / 6.0F, 0.0F, 1.0F);
                float h = sz * 1.9F * rise * (1.0F - sink);
                if (h > 0.02F) upright(b, p, cam, x, -0.1F - 0.6F * sink, z, sz * 0.62F, h, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 139L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, u = t - d - i;
                float a = rnd.nextFloat() * Mth.TWO_PI;
                if (u < 0 || u > 9) continue;
                float k = 1.0F - u / 9.0F;
                for (int j = 0; j < 2; j++) {
                    float aa = a + j * Mth.PI;
                    frame4(b, p, cam, fx * dist + Mth.cos(aa) * (0.35F + 0.05F * u), 0.15F + 0.04F * u, fz * dist + Mth.sin(aa) * (0.35F + 0.05F * u),
                            0.45F + 0.05F * u, (i + j) & 3, aa, FxDraw.colA(0xFFFFFF, 0.85F * k * k));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 149L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, u = t - d - i;
                for (int j = 0; j < 3; j++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + rnd.nextFloat() * 0.04F, vy = 0.12F + rnd.nextFloat() * 0.1F;
                    int f = rnd.nextInt(4);
                    if (u < 0 || u > 16) continue;
                    float y = 0.5F + vy * u - 0.012F * u * u;
                    if (y < 0) continue;
                    frame4(b, p, cam, fx * dist + Mth.cos(a) * sp * u, y, fz * dist + Mth.sin(a) * sp * u, 0.14F, f, u * 0.4F + j, 0xFFFFFFFF);
                }
            }
        });
    }

    /** Tonte : tourbillon de stries vertes au sol et feuilles taillees qui tournent tres vite autour de lui. */
    private static void leafWhirl(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius;
        float on = Mth.clamp(t / 3.0F, 0.0F, 1.0F), off = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F), k = on * off;
        out.submitCustomGeometry(ps, FxDraw.additive(TOURBILLON), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, R * 1.05F, -t * 0.55F, FxDraw.col(0xFFFFFF, 0.85F * k));
            FxDraw.ground(b, p, 0, 0.08F, 0, R * 0.7F, -t * 0.8F + 1.0F, FxDraw.col(JardinsMobs.FEUILLE, 0.45F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 34; i++) {
                float r = R * (0.45F + rnd.nextFloat() * 0.6F), a0 = rnd.nextFloat() * Mth.TWO_PI, w = 0.45F + rnd.nextFloat() * 0.3F;
                float y = 0.2F + rnd.nextFloat() * 1.8F + 0.15F * Mth.sin(t * 0.6F + i);
                float a = a0 - t * w;
                float sz = 0.13F + rnd.nextFloat() * 0.12F;
                int f = rnd.nextInt(4);
                float vis = Mth.clamp((t - rnd.nextFloat() * 4.0F) / 2.0F, 0.0F, 1.0F) * off;
                if (vis > 0.02F) frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, sz, f, t * 0.7F + i, FxDraw.colA(0xFFFFFF, vis));
            }
        });
    }

    /** Mort : le feuillage se defait, feuilles et petales de rose s'envolent puis retombent en voletant. */
    private static void leafFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 157L);
            for (int i = 0; i < 30; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.02F + rnd.nextFloat() * 0.04F, y0 = 0.3F + rnd.nextFloat() * 1.6F, vy = 0.03F + rnd.nextFloat() * 0.06F;
                int f = rnd.nextInt(4);
                float y = Math.max(0.03F, y0 + vy * t - 0.0025F * t * t);
                float sway = 0.15F * Mth.sin(t * 0.3F + i);
                float r = sp * t + 0.2F;
                frame4(b, p, cam, Mth.cos(a) * r + sway, y, Mth.sin(a) * r, 0.15F + rnd.nextFloat() * 0.08F, f, t * 0.15F + i, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }
}
