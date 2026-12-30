package com.mmorpg.client.model.donjonmob.grotte;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.entity.donjonmob.grotte.GrotteMobs;
import com.mmorpg.entity.donjonmob.grotte.SporgeonAnims;
import com.mmorpg.entity.donjonmob.grotte.SporgeonEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Grotte Mycelienne : rendus, couches de modele et peintres des tirs et des zones. */
public final class GrotteMobsClient {
    private static final Identifier FISSURES = tex("fissures_sol"), FISSURES_LUEUR = tex("fissures_lueur"), SPORES = tex("spores"),
            POUSSIERE = tex("poussiere"), POUSSES = tex("pousses"), ONDE = tex("onde_spores"), ECLAT = tex("eclat");

    private GrotteMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/grotte_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(GrotteMobs.SPORGEON.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(SporgeonModel.LAYER), SporgeonModel.animations(), SporgeonAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "sporgeon", SporgeonAnims.COUNT, 0.9F, SporgeonEntity.RENDER_SCALE));
        MobFxStyles.hazard(SporgeonEntity.STYLE_FISSURE, GrotteMobsClient::crackedGround);
        MobFxStyles.hazard(SporgeonEntity.STYLE_POUSSES, GrotteMobsClient::mushroomCrown);
        MobFxStyles.hazard(SporgeonEntity.STYLE_GALOP, GrotteMobsClient::gallopDust);
        MobFxStyles.hazard(SporgeonEntity.STYLE_CHOC, GrotteMobsClient::ramFlash);
        MobFxStyles.hazard(SporgeonEntity.STYLE_ONDE, GrotteMobsClient::sporeWave);
        MobFxStyles.hazard(SporgeonEntity.STYLE_NUAGE, GrotteMobsClient::sporeCloud);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(SporgeonModel.LAYER, SporgeonModel::createBodyLayer);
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

    // ------------------------------------------------------------------------------------------ peintres : Sporgeon

    /** Sol eclate : la terre retournee reste, les fissures luisent fort a l'impact puis palpitent en s'eteignant. */
    private static void crackedGround(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 18.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD + s.seed * 0.3F;
        out.submitCustomGeometry(ps, FxDraw.translucent(FISSURES), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.75F + 0.25F * grow), rot, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        float glow = (t < 4 ? 1.0F : 0.35F + 0.25F * Mth.sin(t * 0.5F) + 0.4F * Mth.clamp(1.0F - (t - 4) / 12.0F, 0.0F, 1.0F)) * fade;
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURES_LUEUR), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.75F + 0.25F * grow), rot, FxDraw.col(0xFFFFFF, glow));
            if (t < 8) FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * (0.6F + 1.2F * t / 8.0F), 0, FxDraw.col(GrotteMobs.SPORE, 0.5F * (1.0F - t / 8.0F)));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            Random rnd = new Random(s.seed * 23L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.06F, k = Mth.clamp(t / 14.0F, 0.0F, 1.0F);
                float r = 0.3F + sp * t * (1.0F - 0.4F * k), y = 0.15F + 0.03F * t;
                float a2 = Mth.clamp(1.0F - t / 16.0F, 0.0F, 1.0F);
                if (a2 <= 0.01F) continue;
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.5F + 0.05F * t, i % 4, a + t * 0.02F, FxDraw.colA(0xFFFFFF, 0.8F * a2));
            }
        });
    }

    /** Couronne de champignons : le cercle s'annonce (lueur qui court sous terre), puis neuf champignons jaillissent, tiennent
     *  un instant et rentrent dans le sol en lachant leurs spores. */
    private static void mushroomCrown(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, R = s.radius * 0.8F;
        if (t < d + 2) {
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.07F, 0, R + 0.35F, t * 0.05F, FxDraw.col(GrotteMobs.SPORE, 0.55F * k)));
        }
        float u = t - d;
        if (u < 0) return;
        float rise = FxDraw.ease(Mth.clamp(u / 2.5F, 0.0F, 1.0F)), sink = Mth.clamp((u - 16.0F) / 8.0F, 0.0F, 1.0F);
        float h = rise * (1.0F - sink);
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSES), (p, b) -> {
            Random rnd = new Random(s.seed * 41L);
            for (int i = 0; i < 9; i++) {
                float a = (i + rnd.nextFloat() * 0.4F) / 9.0F * Mth.TWO_PI, r = R * (0.85F + rnd.nextFloat() * 0.3F);
                float sz = 0.95F + rnd.nextFloat() * 0.55F;
                float hh = sz * 1.5F * h * (1.0F + 0.12F * Mth.sin(Mth.clamp(u / 4.0F, 0.0F, 1.0F) * Mth.PI));
                int f = rnd.nextInt(4);
                if (hh > 0.02F) upright(b, p, cam, Mth.cos(a) * r, -0.05F, Mth.sin(a) * r, sz * 0.5F, hh, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 41L);
            for (int i = 0; i < 9; i++) {
                float a = (i + rnd.nextFloat() * 0.4F) / 9.0F * Mth.TWO_PI, r = R * (0.85F + rnd.nextFloat() * 0.3F);
                float sz = 0.95F + rnd.nextFloat() * 0.55F;
                rnd.nextInt(4);
                float hh = sz * 1.5F * h;
                if (hh > 0.05F) FxDraw.billboard(b, p, cam, Mth.cos(a) * r, hh * 0.6F, Mth.sin(a) * r, sz * 0.9F, 0, FxDraw.col(GrotteMobs.SPORE, 0.35F * h));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            if (u > 8) return;
            Random rnd = new Random(s.seed * 43L);
            for (int i = 0; i < 9; i++) {
                float a = (i + rnd.nextFloat() * 0.4F) / 9.0F * Mth.TWO_PI, r = R;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F + 0.04F * u, Mth.sin(a) * r, 0.5F + 0.06F * u, i % 4, a, FxDraw.colA(0xFFFFFF, 0.75F * (1.0F - u / 8.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 47L);
            float k = Mth.clamp(u / 4.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
            for (int i = 0; i < 9; i++) {
                float a = (i + rnd.nextFloat() * 0.4F) / 9.0F * Mth.TWO_PI, r = R * (1.0F + 0.02F * u);
                frame4(b, p, cam, Mth.cos(a) * r, 0.7F + 0.03F * u, Mth.sin(a) * r, 0.6F + 0.03F * u, i % 4, a + u * 0.03F, FxDraw.col(0xFFFFFF, 0.6F * k));
            }
        });
    }

    /** Poussiere de galop : bouffee de terre qui gonfle, monte un peu et se dissipe, avec quelques spores. */
    private static void gallopDust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            Random rnd = new Random(s.seed * 29L);
            for (int i = 0; i < 4; i++) {
                float x = (rnd.nextFloat() - 0.5F) * 1.3F, z = (rnd.nextFloat() - 0.5F) * 1.3F;
                frame4(b, p, cam, x, 0.25F + 0.025F * t + rnd.nextFloat() * 0.2F, z, 0.6F + 0.06F * t, rnd.nextInt(4), rnd.nextFloat() * 6,
                        FxDraw.colA(0xFFFFFF, 0.85F * k * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) ->
                frame4(b, p, cam, 0, 0.9F + 0.03F * t, 0, 0.7F + 0.04F * t, s.seed & 3, s.seed * 0.7F, FxDraw.col(0xFFFFFF, 0.35F * k)));
    }

    /** Choc de la ruee : eclat vert qui claque, anneau de spores et poussiere. */
    private static void ramFlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.6F + 0.6F * g), s.seed * 0.9F, FxDraw.col(0xFFFFFF, k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.4F + 0.9F * g), -s.seed * 0.5F, FxDraw.col(GrotteMobs.SPORE, 0.6F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * 1.3F, 0, FxDraw.col(GrotteMobs.SPORE, 0.5F * k * k)));
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float a = i / 6.0F * Mth.TWO_PI + s.seed;
                float r = 0.2F + 0.12F * t;
                frame4(b, p, cam, Mth.cos(a) * r, Mth.sin(a) * r * 0.6F, Mth.sin(a) * r * 0.5F, 0.5F + 0.05F * t, i % 4, a, FxDraw.col(0xFFFFFF, 0.7F * k));
            }
        });
    }

    /** Onde de spores : anneau vert-jaune qui court au sol jusqu'au rayon, front de nuages bas qui roulent. */
    private static void sporeWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u);
        float fade = t < d ? 1.0F : Mth.clamp(1.0F - (t - d) / Math.max(1.0F, s.life - d), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.08F, 0, r + 0.3F, s.seed * 0.4F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, 0.25F, 0, r * 0.92F + 0.2F, -s.seed * 0.4F + 1.0F, FxDraw.col(GrotteMobs.SPORE, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            int n = 8 + (int) (s.radius * 3);
            for (int i = 0; i < n; i++) {
                float a = i / (float) n * Mth.TWO_PI + s.seed * 0.37F;
                float rr = r * (0.92F + 0.08F * Mth.sin(i * 1.7F));
                frame4(b, p, cam, Mth.cos(a) * rr, 0.3F + 0.15F * Mth.sin(i * 2.3F + t * 0.3F), Mth.sin(a) * rr, 0.75F + 0.25F * u, i % 4, a + t * 0.05F,
                        FxDraw.col(0xFFFFFF, 0.5F * fade));
            }
        });
    }

    /** Nuage de mort : quand le corps touche le sol, une grosse bouffee de spores s'eleve et retombe lentement. */
    private static void sporeCloud(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = s.age - s.delay;
        if (u < 0) return;
        float k = FxDraw.ease(Mth.clamp(u / 6.0F, 0.0F, 1.0F)) * Mth.clamp((s.life - s.age) / 16.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 53L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()) * (0.4F + 0.6F * k);
                float y = 0.2F + rnd.nextFloat() * 1.2F * k + 0.01F * u;
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.8F + 0.6F * rnd.nextFloat() + 0.02F * u, i % 4, a + u * 0.02F,
                        FxDraw.col(0xFFFFFF, 0.45F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            if (u > 14) return;
            for (int i = 0; i < 6; i++) {
                float a = i / 6.0F * Mth.TWO_PI + s.seed;
                float r = 0.5F + 0.08F * u;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F, Mth.sin(a) * r, 0.6F + 0.05F * u, i % 4, a, FxDraw.colA(0xFFFFFF, 0.7F * (1.0F - u / 14.0F)));
            }
        });
    }
}
