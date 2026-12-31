package com.mmorpg.client.model.donjonmob.forteresse;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.forteresse.DiablotinAnims;
import com.mmorpg.entity.donjonmob.forteresse.DiablotinEntity;
import com.mmorpg.entity.donjonmob.forteresse.GeolierAnims;
import com.mmorpg.entity.donjonmob.forteresse.GeolierEntity;
import com.mmorpg.entity.donjonmob.forteresse.BalistarAnims;
import com.mmorpg.entity.donjonmob.forteresse.BalistarEntity;
import com.mmorpg.entity.donjonmob.forteresse.CendrierAnims;
import com.mmorpg.entity.donjonmob.forteresse.CendrierEntity;
import com.mmorpg.entity.donjonmob.forteresse.TaurebraseAnims;
import com.mmorpg.entity.donjonmob.forteresse.TaurebraseEntity;
import com.mmorpg.entity.donjonmob.forteresse.ForteresseMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Forteresse Infernale : rendus, couches de modele et peintres des tirs et des zones. */
public final class ForteresseMobsClient {
    private static final Identifier BRAISES = tex("braises"),
            GRAVATS = tex("gravats"),
            FER = tex("fer"),
            FLAQUE = tex("flaque"),
            FEU = tex("feu"),
            CARREAU = tex("carreau"),
            CENDRE = tex("cendre"),
            MAILLON = tex("maillon"),
            BARREAU = tex("barreau");

    private ForteresseMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/forteresse_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ForteresseMobs.DIABLOTIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(DiablotinModel.LAYER), DiablotinModel.animations(), DiablotinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "diablotin", DiablotinAnims.COUNT, 0.4F, DiablotinEntity.RENDER_SCALE));
        event.registerEntityRenderer(ForteresseMobs.GEOLIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GeolierModel.LAYER), GeolierModel.animations(), GeolierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "geolier", GeolierAnims.COUNT, 1.1F, GeolierEntity.RENDER_SCALE));
        event.registerEntityRenderer(ForteresseMobs.BALISTAR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(BalistarModel.LAYER), BalistarModel.animations(), BalistarAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "balistar", BalistarAnims.COUNT, 1.0F, BalistarEntity.RENDER_SCALE));
        event.registerEntityRenderer(ForteresseMobs.CENDRIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CendrierModel.LAYER), CendrierModel.animations(), CendrierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "cendrier", CendrierAnims.COUNT, 0.5F, CendrierEntity.RENDER_SCALE));
        event.registerEntityRenderer(ForteresseMobs.TAUREBRASE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TaurebraseModel.LAYER), TaurebraseModel.animations(), TaurebraseAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "taurebrase", TaurebraseAnims.COUNT, 1.3F, TaurebraseEntity.RENDER_SCALE));

        MobFxStyles.hazard(DiablotinEntity.STYLE_ESTOC, ForteresseMobsClient::claws);
        MobFxStyles.shot(DiablotinEntity.STYLE_BOULE, (s, ps, out, cam) -> orb(s, ps, out, cam, FEU, ForteresseMobs.FEU, 0.5F));
        MobFxStyles.hazard(DiablotinEntity.STYLE_ECLAT, (s, ps, out, cam) -> slam(s, ps, out, cam, BRAISES, ForteresseMobs.FEU));
        MobFxStyles.hazard(DiablotinEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, BRAISES, ForteresseMobs.OR));
        MobFxStyles.hazard(DiablotinEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, BRAISES, ForteresseMobs.FEU));
        MobFxStyles.hazard(GeolierEntity.STYLE_BOULET, (s, ps, out, cam) -> slam(s, ps, out, cam, GRAVATS, ForteresseMobs.FEU));
        MobFxStyles.hazard(GeolierEntity.STYLE_CHAINE, ForteresseMobsClient::chain);
        MobFxStyles.hazard(GeolierEntity.STYLE_CAGE, ForteresseMobsClient::cage);
        MobFxStyles.hazard(GeolierEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, FER, ForteresseMobs.FER));
        MobFxStyles.shot(BalistarEntity.STYLE_CARREAU, (s, ps, out, cam) -> orb(s, ps, out, cam, CARREAU, ForteresseMobs.FEU, 0.5F));
        MobFxStyles.hazard(BalistarEntity.STYLE_IMPACT, (s, ps, out, cam) -> slam(s, ps, out, cam, BRAISES, ForteresseMobs.FEU));
        MobFxStyles.hazard(BalistarEntity.STYLE_TIR, (s, ps, out, cam) -> pop(s, ps, out, cam, ForteresseMobs.OR));
        MobFxStyles.hazard(BalistarEntity.STYLE_RUADE, (s, ps, out, cam) -> slam(s, ps, out, cam, GRAVATS, ForteresseMobs.OR));
        MobFxStyles.hazard(BalistarEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, FER, ForteresseMobs.OR));
        MobFxStyles.hazard(CendrierEntity.STYLE_SOUFFLE, ForteresseMobsClient::breath);
        MobFxStyles.hazard(CendrierEntity.STYLE_BRAISE, ForteresseMobsClient::meteor);
        MobFxStyles.hazard(CendrierEntity.STYLE_ANNEAU, (s, ps, out, cam) -> ring(s, ps, out, cam, ForteresseMobs.FEU, FEU));
        MobFxStyles.hazard(CendrierEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, CENDRE, ForteresseMobs.CENDRE));
        MobFxStyles.hazard(TaurebraseEntity.STYLE_CORNES, (s, ps, out, cam) -> pop(s, ps, out, cam, ForteresseMobs.OR));
        MobFxStyles.hazard(TaurebraseEntity.STYLE_CHARGE, ForteresseMobsClient::trail);
        MobFxStyles.hazard(TaurebraseEntity.STYLE_FEU, ForteresseMobsClient::pool);
        MobFxStyles.hazard(TaurebraseEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, ForteresseMobs.ROUGE, BRAISES));
        MobFxStyles.hazard(TaurebraseEntity.STYLE_SOL, (s, ps, out, cam) -> slam(s, ps, out, cam, GRAVATS, ForteresseMobs.FEU));
        MobFxStyles.hazard(TaurebraseEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GRAVATS, ForteresseMobs.FEU));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(DiablotinModel.LAYER, DiablotinModel::createBodyLayer);
        event.registerLayerDefinition(GeolierModel.LAYER, GeolierModel::createBodyLayer);
        event.registerLayerDefinition(BalistarModel.LAYER, BalistarModel::createBodyLayer);
        event.registerLayerDefinition(CendrierModel.LAYER, CendrierModel::createBodyLayer);
        event.registerLayerDefinition(TaurebraseModel.LAYER, TaurebraseModel::createBodyLayer);
    }

    private static float[] ahead(float yaw) {
        return new float[]{-Mth.sin(yaw * Mth.DEG_TO_RAD), Mth.cos(yaw * Mth.DEG_TO_RAD)};
    }

    private static float fade(MobHazardRenderer.State s, float ticks) {
        return Mth.clamp((s.life - s.age) / ticks, 0.0F, 1.0F);
    }

    private static void pop(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.4F + 0.1F * t), 0, FxDraw.col(color, 0.9F * Mth.clamp(1 - t / 8.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.2F + 0.16F * t), 0, FxDraw.col(0xFFFFFF, 0.8F * Mth.clamp(1 - t / 10.0F, 0, 1))));
    }

    /** Onde au sol (a sauter) portant des eclats. */
    private static void ring(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color, Identifier debris) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), r = 0.8F + (s.radius - 0.8F) * u, f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r / 0.86F, s.seed, FxDraw.col(color, f));
            FxDraw.ground(b, p, 0, 0.06F, 0, r / 0.95F, -s.seed, FxDraw.col(0xFFFFFF, 0.6F * f));
            FxDraw.ground(b, p, 0, 0.3F, 0, r / 0.9F, s.seed, FxDraw.col(color, 0.6F * f));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(debris), (p, b) -> {
            Random rnd = new Random(s.seed * 191L);
            for (int i = 0; i < 40; i++) {
                float a = (i + rnd.nextFloat()) / 40.0F * Mth.TWO_PI, y = 0.15F + 0.7F * rnd.nextFloat() * Math.abs(Mth.sin(t * 0.25F + i)), c = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.15F, t * 0.3F + i, c, 0, c + 0.25F, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    /** Ecrasement : onde breve, fissure lumineuse et gerbe de debris. */
    private static void slam(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier debris, int color) {
        float t = s.age, f = fade(s, 12.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * Mth.clamp(0.3F + t / 7.0F, 0, 1), s.seed, FxDraw.col(0xFFFFFF, Mth.clamp(1 - t / 10.0F, 0, 1)));
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 0.8F, -s.seed, FxDraw.col(color, 0.6F * f));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(debris), (p, b) -> {
            Random rnd = new Random(s.seed * 199L);
            for (int i = 0; i < 34; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.1F + 0.14F * rnd.nextFloat(), vy = 0.16F + 0.26F * rnd.nextFloat();
                float y = vy * t - 0.026F * t * t, r = 0.8F + sp * Math.min(t, vy / 0.026F), c = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, Math.max(0.08F, y), Mth.sin(a) * r, 0.17F, y > 0 ? t * 0.4F + i : i,
                        c, 0, c + 0.25F, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    private static void farewell(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier debris, int color) {
        float t = s.age, f = fade(s, 14.0F);
        slam(s, ps, out, cam, debris, color);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 10; i++) {
                float y = 0.8F + 0.06F * t - i * 0.14F;
                FxDraw.billboard(b, p, cam, 0.25F * Mth.sin(t * 0.2F + i * 0.5F), y, 0.25F * Mth.cos(t * 0.2F + i * 0.5F), 0.3F - i * 0.025F, 0,
                        FxDraw.col(color, 0.7F * f * (1.0F - i / 10.0F)));
            }
        });
    }

    /** Colonne tournoyante (mirage, soin). */
    private static void swirl(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age, f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 40; i++) {
                float a = i * 0.7F + t * 0.45F, y = (i / 40.0F) * 2.2F + 0.02F * t, r = s.radius * (0.9F - 0.3F * i / 40.0F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.14F, 0, FxDraw.col(color, f * (0.5F + 0.5F * (i % 3) / 2.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, t * 0.2F, FxDraw.col(color, f)));
    }

    /** Projectile : sprite (ou noyau lumineux), halo et trainee. */
    private static void orb(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier sprite, int color, float size) {
        if (sprite != null) {
            out.submitCustomGeometry(ps, FxDraw.translucent(sprite), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0, 0, size * 0.75F, s.age * 0.5F, 0xFFFFFFFF));
        }
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size, 0, FxDraw.col(color, sprite != null ? 0.5F : 0.95F));
            if (sprite == null) FxDraw.billboard(b, p, cam, 0, 0, 0, size * 0.45F, 0, 0xFFFFFFFF);
            int n = Math.min(10, s.trail.size());
            for (int i = 1; i < n; i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, size * (0.8F - 0.07F * i), 0, FxDraw.col(color, 0.6F * (1.0F - i / (float) n)));
            }
        });
    }

    private static void pool(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), r = s.radius * Mth.clamp(0.3F + t / 9.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float u = ((t + k * 8) % 24) / 24.0F;
                FxDraw.ground(b, p, 0, 0.05F + 0.01F * k, 0, r * u, 0, FxDraw.col(ForteresseMobs.FEU, f * (1 - u)));
            }
        });
    }

    /** Trois griffures paralleles devant la bete (delay : sens). */
    private static void claws(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 5.0F), u = Mth.clamp(t / 3.0F, 0, 1), side = s.delay > 0 ? 1 : -1;
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int k = -1; k <= 1; k++) {
                for (int i = 0; i < 14; i++) {
                    float v = i / 13.0F;
                    if (v > u) break;
                    float x = side * (0.9F - 1.8F * v), y = 0.7F - 1.4F * v + k * 0.35F, w = 0.16F * Mth.sin(v * Mth.PI) + 0.03F;
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : ForteresseMobs.FEU, f));
                }
            }
        });
    }


    /** Cri strident : arcs qui s'elargissent devant la gueule. */
    private static void scream(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 5; k++) {
                float t = s.age - k * 2.5F;
                if (t < 0 || t > 12) continue;
                float z = s.radius * t / 12.0F;
                FxDraw.billboard(b, p, cam, d[0] * z, 0, d[1] * z, 0.3F + 0.11F * t, k, FxDraw.col(k % 2 == 0 ? ForteresseMobs.OR : ForteresseMobs.FEU, 1.0F - t / 12.0F));
            }
        });
    }

    /** Souffle de cendres : nuee grise piquee de braises. */
    private static void breath(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        spray(s, ps, out, cam, CENDRE, ForteresseMobs.FEU, 80, 0.5F, 0.4F);
    }

    private static void spray(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier sprite, int color, int n, float drop, float size) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.translucent(sprite), (p, b) -> {
            Random rnd = new Random(s.seed * 227L);
            for (int i = 0; i < n; i++) {
                float t = s.age - 14.0F * i / n, side = (rnd.nextFloat() - 0.5F), up = rnd.nextFloat() - 0.5F;
                if (t < 0 || t > 10) continue;
                float u = t / 10.0F, z = s.radius * u, x = side * 0.5F * z;
                FxDraw.billboardUV(b, p, cam, d[0] * z - d[1] * x, up * 0.5F * u - drop * u * u, d[1] * z + d[0] * x, size * (0.5F + u), i,
                        0, 0, 1, 1, FxDraw.colA(0xFFFFFF, 1.0F - u * 0.7F), FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float u = ((s.age * 0.1F + i / 12.0F) % 1.0F), z = s.radius * u;
                FxDraw.billboard(b, p, cam, d[0] * z, -drop * u * u, d[1] * z, 0.2F + 0.3F * u, 0, FxDraw.col(color, 0.45F * fade(s, 8.0F) * (1 - u)));
            }
        });
    }

    /** Chaine et crochet : les maillons filent devant lui puis reviennent. */
    private static void chain(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        float t = s.age, len = s.radius * Mth.clamp(t < 5 ? t / 4.0F : (s.life - t) / 10.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(MAILLON), (p, b) -> {
            for (float z = 0; z < len; z += 0.24F) {
                float y = -0.5F * z / s.radius + 0.05F * Mth.sin(z * 5 + t);
                FxDraw.billboardUV(b, p, cam, d[0] * z, y, d[1] * z, 0.17F, ((int) (z / 0.24F) & 1) * 1.57F, 0, 0, 1, 1, 0xFFFFFFFF, FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, d[0] * len, -0.5F * len / s.radius, d[1] * len, 0.35F, 0, FxDraw.col(ForteresseMobs.OR, 0.8F)));
    }

    /** Cage : cercle d'annonce, puis des barreaux ardents jaillissent autour de la proie. */
    private static void cage(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 8.0F), warn = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), up = Mth.clamp((t - s.delay) / 4.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, t * 0.05F, FxDraw.col(ForteresseMobs.ROUGE, 0.8F * f));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * warn, -t * 0.05F, FxDraw.col(ForteresseMobs.OR, 0.8F * f));
        });
        if (up <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(BARREAU), (p, b) -> {
            for (int i = 0; i < 16; i++) {
                float a = i / 16.0F * Mth.TWO_PI;
                for (int k = 0; k < 4; k++)
                    FxDraw.billboardUV(b, p, cam, Mth.cos(a) * s.radius, up * (0.3F + k * 0.6F) - 0.3F, Mth.sin(a) * s.radius, 0.32F, 0,
                            0, k == 3 ? 0 : 0.3F, 1, k == 3 ? 0.7F : 1.0F, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    /** Braise qui tombe : cercle d'annonce, chute, puis eclat. */
    private static void meteor(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), after = t - s.delay;
        if (after < 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(ForteresseMobs.ROUGE, 0.9F));
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, t * 0.1F, FxDraw.col(ForteresseMobs.OR, 0.7F));
            });
            float y = 7.0F * (1 - u * u) + 0.3F;
            out.submitCustomGeometry(ps, FxDraw.translucent(FEU), (p, b) -> FxDraw.billboard(b, p, cam, 0, y, 0, 0.55F, 0, 0xFFFFFFFF));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                for (int i = 0; i < 6; i++) FxDraw.billboard(b, p, cam, 0, y + i * 0.3F, 0, 0.5F - i * 0.06F, 0, FxDraw.col(ForteresseMobs.FEU, 0.8F - i * 0.12F));
            });
            return;
        }
        float f = Mth.clamp(1 - after / 14.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float a = i / 12.0F * Mth.TWO_PI, r = after * 0.14F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.2F + after * 0.06F * (i % 3), Mth.sin(a) * r, 0.3F, 0, FxDraw.col(i % 2 == 0 ? ForteresseMobs.OR : ForteresseMobs.FEU, f));
            }
        });
    }

    /** Charge : poussiere et eclairs de feu le long de la trajectoire. */
    private static void trail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 233L);
            for (int i = 0; i < 36; i++) {
                float z = s.radius * i / 36.0F, t = s.age - 10.0F * i / 36.0F;
                if (t < 0 || t > 9) continue;
                float x = (rnd.nextFloat() - 0.5F) * 0.8F;
                FxDraw.billboard(b, p, cam, d[0] * z - d[1] * x, 0.15F + 0.05F * t + rnd.nextFloat() * 0.3F, d[1] * z + d[0] * x, 0.18F + 0.03F * t, 0,
                        FxDraw.col(i % 3 == 0 ? ForteresseMobs.OR : ForteresseMobs.FEU, 0.8F * (1 - t / 9.0F)));
            }
        });
    }
}
