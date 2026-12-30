package com.mmorpg.client.model.donjonmob.catacombes;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.catacombes.CatacombesMobs;
import com.mmorpg.entity.donjonmob.catacombes.ChantreAnims;
import com.mmorpg.entity.donjonmob.catacombes.ChantreEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs des Catacombes : rendus, couches de modele et peintres des tirs et des zones. */
public final class CatacombesMobsClient {
    private static final Identifier ONDE = tex("onde_voix"), PORTEE = tex("portee"), NEUME = tex("neume"), VISAGE = tex("visage"),
            CERCLE = tex("cercle_requiem");

    private CatacombesMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/catacombes_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(CatacombesMobs.CHANTRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChantreModel.LAYER), ChantreModel.animations(), ChantreAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "chantre", ChantreAnims.COUNT, 0.45F, ChantreEntity.RENDER_SCALE));
        MobFxStyles.hazard(ChantreEntity.STYLE_ONDE, CatacombesMobsClient::psalmWave);
        MobFxStyles.shot(ChantreEntity.STYLE_NEUME, CatacombesMobsClient::soulNote);
        MobFxStyles.hazard(ChantreEntity.STYLE_ECLAT, CatacombesMobsClient::noteBurst);
        MobFxStyles.hazard(ChantreEntity.STYLE_CHOEUR, CatacombesMobsClient::choirFace);
        MobFxStyles.hazard(ChantreEntity.STYLE_REQUIEM, CatacombesMobsClient::requiemStaves);
        MobFxStyles.hazard(ChantreEntity.STYLE_EXTINCTION, CatacombesMobsClient::chantFades);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ChantreModel.LAYER, ChantreModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ aides

    /** Image f (0..3) d'une bande de 4 images, en billboard. */
    static void frame4(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, int f, float roll, int col) {
        float u0 = Mth.clamp(f, 0, 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    /** Panneau vertical tourne vers la camera autour de l'axe vertical (bas en (x, y, z)), sous-rectangle u0..u1. */
    static void upright(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float w, float h, float u0, float u1, int col) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        float rx = l < 1e-3F ? 1 : r.x / l * w, rz = l < 1e-3F ? 0 : r.z / l * w;
        FxDraw.quad(b, p, new Vector3f(x - rx, y, z - rz), new Vector3f(x + rx, y, z + rz), new Vector3f(x + rx, y + h, z + rz),
                new Vector3f(x - rx, y + h, z - rz), u0, 0, u1, 1, col);
    }

    /** Portee qui ondule : ruban en segments le long d'une courbe, texture de portee etiree, bouts fondus. */
    static void staff(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, Vector3f[] pts, float width, float alpha, int rgb) {
        int n = pts.length - 1;
        for (int i = 0; i < n; i++) {
            float u0 = i / (float) n, u1 = (i + 1) / (float) n;
            FxDraw.ribbon(b, p, cam, pts[i], pts[i + 1], width, width, u0, u1, FxDraw.col(rgb, alpha), FxDraw.col(rgb, alpha));
        }
    }

    // ------------------------------------------------------------------------------------------ peintres : Chantre

    /** Psaume : anneaux de voix qui partent de la bouche et grandissent en avancant, trois portees qui fusent en eventail,
     *  lueur a la bouche. */
    private static void psalmWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F), open = Mth.clamp(t / 2.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float u = t / 12.0F - i * 0.16F;
                if (u <= 0 || u > 1) continue;
                float dist = u * s.radius, half = (0.25F + u * 1.7F) * open;
                float k = 0.9F * Mth.clamp(u * 8.0F, 0.0F, 1.0F) * (1.0F - u) * fade;
                Vector3f c = new Vector3f(fwd).mul(dist).add(0, -0.45F * u, 0);
                FxDraw.billboard(b, p, cam, c.x, c.y, c.z, half, t * 0.05F + i, FxDraw.col(0xFFFFFF, k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(PORTEE), (p, b) -> {
            for (int j = -1; j <= 1; j++) {
                float len = Mth.clamp(t / 8.0F, 0.0F, 1.0F) * s.radius * (j == 0 ? 1.0F : 0.85F);
                Vector3f[] pts = new Vector3f[9];
                for (int q = 0; q <= 8; q++) {
                    float d = len * q / 8.0F;
                    float wave = 0.18F * Mth.sin(q * 0.9F - t * 0.9F + j);
                    pts[q] = new Vector3f(fwd).mul(d).add(new Vector3f(right).mul(j * d * 0.32F)).add(0, wave + 0.08F * j - d * 0.08F, 0);
                }
                staff(b, p, cam, pts, 0.16F + 0.08F * open, 0.9F * fade, 0xFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float k = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.35F + 0.15F * Mth.sin(t * 1.3F), 0, FxDraw.col(CatacombesMobs.AME, 0.9F * k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F, 0, FxDraw.col(CatacombesMobs.AME, 0.35F * k));
        });
    }

    /** Note d'ame : neume carre lumineux qui tourne doucement, halo, sillage de petites lueurs. */
    private static void soulNote(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float pulse = 0.85F + 0.15F * Mth.sin(s.age * 0.6F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F * pulse, 0, FxDraw.col(CatacombesMobs.AME, 0.45F));
            for (int i = 0; i < Math.min(6, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.16F - i * 0.02F, 0, FxDraw.col(CatacombesMobs.AME, 0.4F * (1.0F - i / 6.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(NEUME), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.4F * pulse, s.seed & 3,
                Mth.sin(s.age * 0.15F) * 0.3F, FxDraw.col(0xFFFFFF, 1.0F)));
    }

    /** Une note eclate : anneau de voix, quatre petites notes qui s'eparpillent. */
    private static void noteBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.2F + 0.12F * t, 0, FxDraw.col(0xFFFFFF, 0.8F * k)));
        out.submitCustomGeometry(ps, FxDraw.additive(NEUME), (p, b) -> {
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 4; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.06F + rnd.nextFloat() * 0.04F;
                frame4(b, p, cam, Mth.cos(a) * sp * t, 0.04F * t + rnd.nextFloat() * 0.2F, Mth.sin(a) * sp * t, 0.12F, i & 3, a, FxDraw.col(0xFFFFFF, k));
            }
        });
    }

    /** Choeur des morts : cercle au sol qui s'allume, un visage de choriste qui sort du sol, ouvre la bouche, hurle
     *  (anneaux de voix, eclat) puis retombe en brume. */
    private static void choirFace(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), pre = Mth.clamp(t / d, 0.0F, 1.0F), after = Math.max(0.0F, t - d);
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float rise = FxDraw.ease(pre) * (1.0F - Mth.clamp(after / 16.0F, 0.0F, 1.0F) * 0.6F);
        out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.45F + 0.3F * FxDraw.ease(pre)), t * 0.03F + s.seed,
                        FxDraw.col(0xFFFFFF, (0.25F + 0.4F * pre) * fade * (after > 0 ? Mth.clamp(1.0F - after / 14.0F, 0.3F, 1.0F) : 1.0F))));
        out.submitCustomGeometry(ps, FxDraw.translucent(VISAGE), (p, b) -> {
            int f = after > 0 ? 3 : pre < 0.45F ? 0 : pre < 0.8F ? 1 : 2;
            float shake = after > 0 && after < 8 ? Mth.sin(t * 3.1F) * 0.03F : 0.0F;
            float h = 1.5F + 0.2F * (after > 0 ? 1 : 0), u0 = f * 0.25F;
            upright(b, p, cam, shake, -1.3F + 1.5F * rise, 0, h * 0.5F, h, u0, u0 + 0.25F, FxDraw.colA(0xFFFFFF, 0.95F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(VISAGE), (p, b) -> {
            int f = after > 0 ? 3 : pre < 0.45F ? 0 : pre < 0.8F ? 1 : 2;
            float h = 1.5F + 0.2F * (after > 0 ? 1 : 0), u0 = f * 0.25F;
            upright(b, p, cam, 0, -1.3F + 1.5F * rise, 0, h * 0.5F, h, u0, u0 + 0.25F, FxDraw.col(0xFFFFFF, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, -0.5F + 1.2F * rise, 0, 0.7F, 0, FxDraw.col(CatacombesMobs.AME, 0.35F * fade * pre));
            if (after > 0) FxDraw.billboard(b, p, cam, 0, 0.6F, 0, 0.6F + 0.2F * after, 0, FxDraw.col(CatacombesMobs.AME_VIVE, 0.7F * Mth.clamp(1.0F - after / 8.0F, 0, 1)));
        });
        if (after > 0 && after < 12) {
            out.submitCustomGeometry(ps, FxDraw.additive(ONDE), (p, b) -> {
                for (int i = 0; i < 3; i++) {
                    float u = (after / 12.0F) - i * 0.22F;
                    if (u <= 0 || u > 1) continue;
                    FxDraw.billboard(b, p, cam, 0, 0.75F, 0, 0.4F + 1.4F * u, 0, FxDraw.col(0xFFFFFF, 0.6F * (1.0F - u) * Mth.clamp(u * 4.0F, 0, 1)));
                }
            });
        }
    }

    /** Requiem : trois portees qui s'enroulent en spirale autour du Chantre et montent, lueur a ses pieds. */
    private static void requiemStaves(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, in = Mth.clamp(t / 10.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(PORTEE), (p, b) -> {
            for (int j = 0; j < 3; j++) {
                Vector3f[] pts = new Vector3f[13];
                for (int q = 0; q <= 12; q++) {
                    float a = t * 0.16F + j * Mth.TWO_PI / 3 + q * 0.32F, r = s.radius * (0.65F + 0.25F * q / 12.0F) * (0.6F + 0.4F * in);
                    pts[q] = new Vector3f(Mth.cos(a) * r, 0.25F + q * 0.17F * in + 0.1F * Mth.sin(t * 0.2F + j), Mth.sin(a) * r);
                }
                staff(b, p, cam, pts, 0.17F, 0.85F * in * fade, 0xFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.8F + 0.3F * in), -t * 0.04F, FxDraw.col(0xFFFFFF, 0.55F * in * fade)));
    }

    /** Le chant s'eteint : la brume d'ame monte en filets, quelques notes s'envolent et palissent. */
    private static void chantFades(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 211L);
            for (int i = 0; i < 16; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()) * 0.6F, y = 0.1F + rnd.nextFloat() * 0.5F + 0.03F * t;
                FxDraw.billboard(b, p, cam, Mth.cos(a + t * 0.05F) * r, y, Mth.sin(a + t * 0.05F) * r, 0.1F + rnd.nextFloat() * 0.1F, 0,
                        FxDraw.col(CatacombesMobs.AME, 0.6F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(NEUME), (p, b) -> {
            Random rnd = new Random(s.seed * 223L);
            for (int i = 0; i < 5; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, y = 0.6F + 0.04F * t + i * 0.2F;
                frame4(b, p, cam, Mth.cos(a) * 0.5F, y, Mth.sin(a) * 0.5F, 0.14F, i & 3, Mth.sin(t * 0.1F + i) * 0.4F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            }
        });
    }
}
