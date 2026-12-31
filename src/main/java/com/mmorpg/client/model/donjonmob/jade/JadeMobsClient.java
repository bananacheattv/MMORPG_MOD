package com.mmorpg.client.model.donjonmob.jade;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.jade.CarpelongAnims;
import com.mmorpg.entity.donjonmob.jade.CarpelongEntity;
import com.mmorpg.entity.donjonmob.jade.JadeMobs;
import com.mmorpg.entity.donjonmob.jade.JademoineAnims;
import com.mmorpg.entity.donjonmob.jade.JademoineEntity;
import com.mmorpg.entity.donjonmob.jade.LampionAnims;
import com.mmorpg.entity.donjonmob.jade.LampionEntity;
import com.mmorpg.entity.donjonmob.jade.LionjadeAnims;
import com.mmorpg.entity.donjonmob.jade.LionjadeEntity;
import com.mmorpg.entity.donjonmob.jade.VulpenneAnims;
import com.mmorpg.entity.donjonmob.jade.VulpenneEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Temple de Jade : rendus, couches de modele et peintres des tirs et des zones. */
public final class JadeMobsClient {
    private static final Identifier ECLATS = tex("eclats"), PAPIER = tex("papier"), PIERRE = tex("pierre"), SCEAU = tex("sceau"),
            PERLE = tex("perle"), EAU = tex("eau"), FLAQUE = tex("flaque");

    private JadeMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/jade_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(JadeMobs.LIONJADE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(LionjadeModel.LAYER), LionjadeModel.animations(), LionjadeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "lionjade", LionjadeAnims.COUNT, 0.9F, LionjadeEntity.RENDER_SCALE));
        event.registerEntityRenderer(JadeMobs.VULPENNE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(VulpenneModel.LAYER), VulpenneModel.animations(), VulpenneAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "vulpenne", VulpenneAnims.COUNT, 0.5F, VulpenneEntity.RENDER_SCALE));
        event.registerEntityRenderer(JadeMobs.CARPELONG.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CarpelongModel.LAYER), CarpelongModel.animations(), CarpelongAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "tete", 0.15F),
                "carpelong", CarpelongAnims.COUNT, 0.5F, CarpelongEntity.RENDER_SCALE));
        event.registerEntityRenderer(JadeMobs.JADEMOINE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(JademoineModel.LAYER), JademoineModel.animations(), JademoineAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "jademoine", JademoineAnims.COUNT, 0.5F, JademoineEntity.RENDER_SCALE));
        event.registerEntityRenderer(JadeMobs.LAMPION.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(LampionModel.LAYER), LampionModel.animations(), LampionAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.05F),
                "lampion", LampionAnims.COUNT, 0.5F, LampionEntity.RENDER_SCALE));

        MobFxStyles.hazard(LionjadeEntity.STYLE_CROCS, (s, ps, out, cam) -> pop(s, ps, out, cam, JadeMobs.PALE));
        MobFxStyles.hazard(LionjadeEntity.STYLE_RUGIT, (s, ps, out, cam) -> ring(s, ps, out, cam, JadeMobs.JADE, ECLATS));
        MobFxStyles.hazard(LionjadeEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, PIERRE, JadeMobs.JADE));
        MobFxStyles.hazard(LionjadeEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, JadeMobs.JADE));
        MobFxStyles.hazard(VulpenneEntity.STYLE_GRIFFES, JadeMobsClient::claws);
        MobFxStyles.shot(VulpenneEntity.STYLE_FOLLET, (s, ps, out, cam) -> orb(s, ps, out, cam, null, JadeMobs.FEU, 0.3F));
        MobFxStyles.hazard(VulpenneEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, JadeMobs.FEU));
        MobFxStyles.hazard(VulpenneEntity.STYLE_MIRAGE, (s, ps, out, cam) -> swirl(s, ps, out, cam, JadeMobs.FEU));
        MobFxStyles.hazard(VulpenneEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, JadeMobs.FEU));
        MobFxStyles.shot(CarpelongEntity.STYLE_JET, (s, ps, out, cam) -> orb(s, ps, out, cam, EAU, JadeMobs.EAU, 0.4F));
        MobFxStyles.hazard(CarpelongEntity.STYLE_FLAQUE, JadeMobsClient::pool);
        MobFxStyles.hazard(CarpelongEntity.STYLE_QUEUE, (s, ps, out, cam) -> wheel(s, ps, out, cam, JadeMobs.EAU));
        MobFxStyles.hazard(CarpelongEntity.STYLE_GEYSERS, JadeMobsClient::geysers);
        MobFxStyles.hazard(CarpelongEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, JadeMobs.EAU));
        MobFxStyles.hazard(JademoineEntity.STYLE_PAUME, JadeMobsClient::palm);
        MobFxStyles.shot(JademoineEntity.STYLE_PERLE, (s, ps, out, cam) -> orb(s, ps, out, cam, PERLE, JadeMobs.JADE, 0.3F));
        MobFxStyles.hazard(JademoineEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, JadeMobs.JADE));
        MobFxStyles.hazard(JademoineEntity.STYLE_SCEAU, JadeMobsClient::seal);
        MobFxStyles.hazard(JademoineEntity.STYLE_SOIN, (s, ps, out, cam) -> swirl(s, ps, out, cam, JadeMobs.OR));
        MobFxStyles.hazard(JademoineEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, JadeMobs.OR));
        MobFxStyles.shot(LampionEntity.STYLE_FLAMME, (s, ps, out, cam) -> orb(s, ps, out, cam, null, JadeMobs.BRAISE, 0.45F));
        MobFxStyles.hazard(LampionEntity.STYLE_BRULE, (s, ps, out, cam) -> pop(s, ps, out, cam, JadeMobs.BRAISE));
        MobFxStyles.hazard(LampionEntity.STYLE_BRAISE, JadeMobsClient::ember);
        MobFxStyles.hazard(LampionEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, JadeMobs.BRAISE, PAPIER));
        MobFxStyles.hazard(LampionEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PAPIER, JadeMobs.BRAISE));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(LionjadeModel.LAYER, LionjadeModel::createBodyLayer);
        event.registerLayerDefinition(VulpenneModel.LAYER, VulpenneModel::createBodyLayer);
        event.registerLayerDefinition(CarpelongModel.LAYER, CarpelongModel::createBodyLayer);
        event.registerLayerDefinition(JademoineModel.LAYER, JademoineModel::createBodyLayer);
        event.registerLayerDefinition(LampionModel.LAYER, LampionModel::createBodyLayer);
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

    /** Trois griffures paralleles devant la renarde (delay : sens). */
    private static void claws(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 5.0F), u = Mth.clamp(t / 3.0F, 0, 1), side = s.delay > 0 ? 1 : -1;
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int k = -1; k <= 1; k++) {
                for (int i = 0; i < 14; i++) {
                    float v = i / 13.0F;
                    if (v > u) break;
                    float x = side * (0.9F - 1.8F * v), y = 0.7F - 1.4F * v + k * 0.35F, w = 0.16F * Mth.sin(v * Mth.PI) + 0.03F;
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : JadeMobs.FEU, f));
                }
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
                FxDraw.ground(b, p, 0, 0.05F + 0.01F * k, 0, r * u, 0, FxDraw.col(JadeMobs.EAU, f * (1 - u)));
            }
        });
    }

    /** La queue balaie : anneau d'eau tournant et gouttes. */
    private static void wheel(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age, f = fade(s, 6.0F), u = Mth.clamp(t / 6.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 46; i++) {
                float v = i / 46.0F;
                if (v > u + 0.1F) break;
                float a = v * Mth.TWO_PI + s.seed, r = s.radius * 0.85F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.9F, Mth.sin(a) * r, 0.34F * (0.3F + v), 0, FxDraw.col(color, f * (0.3F + 0.7F * v)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(EAU), (p, b) -> {
            Random rnd = new Random(s.seed * 181L);
            for (int i = 0; i < 24; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.8F + (s.radius - 0.4F) * u * (0.6F + 0.4F * rnd.nextFloat());
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.4F + rnd.nextFloat(), Mth.sin(a) * r, 0.12F, 0, FxDraw.colA(0xFFFFFF, f));
            }
        });
    }

    /** Geysers en ligne : cercle d'alerte puis colonne d'eau, point par point. */
    private static void geysers(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        int n = Math.max(1, (int) (s.radius / 1.1F));
        for (int i = 0; i < n; i++) {
            float z = i * 1.1F, after = s.age - s.delay - i * 2.0F, x0 = d[0] * z, z0 = d[1] * z;
            if (after < 0) {
                if (s.age > i * 1.0F) {
                    out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, x0, 0.05F, z0, 0.65F, s.age * 0.2F, FxDraw.col(JadeMobs.EAU, 0.8F)));
                }
            } else if (after < 14) {
                float h = 2.6F * Mth.sin(Mth.PI * after / 14.0F), f = Mth.clamp((14 - after) / 5.0F, 0, 1);
                out.submitCustomGeometry(ps, FxDraw.translucent(EAU), (p, b) -> {
                    for (int k = 0; k < 9; k++) {
                        float a = k * 2.4F + after * 0.3F;
                        FxDraw.billboard(b, p, cam, x0 + 0.18F * Mth.cos(a), h * k / 8.0F, z0 + 0.18F * Mth.sin(a), 0.36F - 0.015F * k, a, FxDraw.colA(0xFFFFFF, f));
                    }
                });
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, x0, h, z0, 0.6F, 0, FxDraw.col(0xD0F4FF, 0.6F * f)));
            }
        }
    }

    /** Paume : anneaux dresses qui filent devant le moine. */
    private static void palm(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 4; k++) {
                float t = s.age - k * 1.5F;
                if (t < 0) continue;
                float z = s.radius * Mth.clamp(t / 9.0F, 0, 1);
                FxDraw.billboard(b, p, cam, d[0] * z, 0, d[1] * z, 0.5F + 0.12F * t, 0, FxDraw.col(k % 2 == 0 ? JadeMobs.JADE : JadeMobs.OR, Mth.clamp(1 - t / 11.0F, 0, 1)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLATS), (p, b) -> {
            Random rnd = new Random(s.seed * 211L);
            for (int i = 0; i < 18; i++) {
                float z = Math.min(s.radius, s.age * (0.25F + 0.2F * rnd.nextFloat())), x = (rnd.nextFloat() - 0.5F) * 0.5F * z, c = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, d[0] * z - d[1] * x, (rnd.nextFloat() - 0.5F) * 1.2F, d[1] * z + d[0] * x, 0.11F, s.age * 0.4F + i,
                        c, 0, c + 0.25F, 1, FxDraw.colA(0xFFFFFF, fade(s, 5.0F)), FxDraw.FULL);
            }
        });
    }

    /** Sceau de jade : marque au sol, le sceau tombe du ciel et s'ecrase. */
    private static void seal(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, after = t - s.delay, f = fade(s, 10.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, t * 0.08F, FxDraw.colA(0xFFFFFF, after < 0 ? 0.7F : f)));
        if (after < 0) {
            if (-after < 8) {
                float y = -after * 0.9F + 0.4F;
                out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) -> FxDraw.ground(b, p, 0, y, 0, s.radius * 0.7F, t * 0.3F, 0xFFFFFFFF));
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                    for (int i = 0; i < 8; i++) FxDraw.billboard(b, p, cam, 0, y + i * 0.45F, 0, 0.5F - 0.05F * i, 0, FxDraw.col(JadeMobs.JADE, 0.7F - 0.08F * i));
                });
            }
            return;
        }
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.6F + 0.12F * after), s.seed, FxDraw.col(0xFFFFFF, Mth.clamp(1 - after / 8.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 10; i++) {
                FxDraw.billboard(b, p, cam, 0, 0.3F + i * 0.4F, 0, 0.7F - 0.05F * i, 0, FxDraw.col(JadeMobs.JADE, Mth.clamp(1 - after / 10.0F, 0, 1)));
            }
        });
    }

    /** Braise tombante : cercle d'alerte, boule de feu qui tombe, gerbe. */
    private static void ember(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, after = t - s.delay, f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, s.seed, FxDraw.col(JadeMobs.BRAISE, after < 0 ? 0.85F : 0.5F * f));
            if (after < 0) FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * t / Math.max(1, s.delay), -s.seed, FxDraw.col(0xFFFFFF, 0.5F));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            if (after < 0) {
                float y = -after * 0.6F + 0.3F;
                if (y < 9) {
                    for (int i = 0; i < 6; i++) FxDraw.billboard(b, p, cam, 0, y + i * 0.3F, 0, 0.45F - 0.06F * i, 0, FxDraw.col(JadeMobs.BRAISE, 1.0F - 0.14F * i));
                }
            } else {
                Random rnd = new Random(s.seed * 223L);
                for (int i = 0; i < 16; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, r = rnd.nextFloat() * s.radius, y = 0.1F + after * (0.03F + 0.08F * rnd.nextFloat());
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.22F, 0, FxDraw.col(i % 3 == 0 ? 0xFFD878 : JadeMobs.BRAISE, f));
                }
            }
        });
    }
}
