package com.mmorpg.client.model.donjonmob.labo;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.labo.HomonculeAnims;
import com.mmorpg.entity.donjonmob.labo.HomonculeEntity;
import com.mmorpg.entity.donjonmob.labo.CuvardAnims;
import com.mmorpg.entity.donjonmob.labo.CuvardEntity;
import com.mmorpg.entity.donjonmob.labo.AlambiqueAnims;
import com.mmorpg.entity.donjonmob.labo.AlambiqueEntity;
import com.mmorpg.entity.donjonmob.labo.ChimeratAnims;
import com.mmorpg.entity.donjonmob.labo.ChimeratEntity;
import com.mmorpg.entity.donjonmob.labo.GelatideAnims;
import com.mmorpg.entity.donjonmob.labo.GelatideEntity;
import com.mmorpg.entity.donjonmob.labo.LaboMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Laboratoire Corrompu : rendus, couches de modele et peintres des tirs et des zones. */
public final class LaboMobsClient {
    private static final Identifier GOUTTES = tex("gouttes"),
            GRAVATS = tex("gravats"),
            VERRE = tex("verre"),
            FLAQUE = tex("flaque"),
            GOUTTE = tex("goutte"),
            FIOLE = tex("fiole"),
            DARD = tex("dard"),
            BUEE = tex("buee"),
            CROIX = tex("croix");

    private LaboMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/labo_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(LaboMobs.HOMONCULE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(HomonculeModel.LAYER), HomonculeModel.animations(), HomonculeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "homoncule", HomonculeAnims.COUNT, 0.4F, HomonculeEntity.RENDER_SCALE));
        event.registerEntityRenderer(LaboMobs.CUVARD.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CuvardModel.LAYER), CuvardModel.animations(), CuvardAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "cuvard", CuvardAnims.COUNT, 1.2F, CuvardEntity.RENDER_SCALE));
        event.registerEntityRenderer(LaboMobs.ALAMBIQUE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(AlambiqueModel.LAYER), AlambiqueModel.animations(), AlambiqueAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "alambique", AlambiqueAnims.COUNT, 0.9F, AlambiqueEntity.RENDER_SCALE));
        event.registerEntityRenderer(LaboMobs.CHIMERAT.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChimeratModel.LAYER), ChimeratModel.animations(), ChimeratAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete_d", 0.2F),
                "chimerat", ChimeratAnims.COUNT, 0.8F, ChimeratEntity.RENDER_SCALE));
        event.registerEntityRenderer(LaboMobs.GELATIDE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GelatideModel.LAYER), GelatideModel.animations(), GelatideAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "noyau", 0.0F),
                "gelatide", GelatideAnims.COUNT, 0.9F, GelatideEntity.RENDER_SCALE));

        MobFxStyles.hazard(HomonculeEntity.STYLE_GRIFFES, LaboMobsClient::claws);
        MobFxStyles.hazard(HomonculeEntity.STYLE_CRI, LaboMobsClient::scream);
        MobFxStyles.hazard(HomonculeEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, GOUTTES, LaboMobs.ACIDE));
        MobFxStyles.hazard(HomonculeEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GOUTTES, LaboMobs.ACIDE));
        MobFxStyles.hazard(CuvardEntity.STYLE_ECRASE, (s, ps, out, cam) -> slam(s, ps, out, cam, GRAVATS, LaboMobs.ACIDE));
        MobFxStyles.hazard(CuvardEntity.STYLE_JET, LaboMobsClient::jet);
        MobFxStyles.hazard(CuvardEntity.STYLE_FLAQUE, LaboMobsClient::pool);
        MobFxStyles.hazard(CuvardEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, LaboMobs.ACIDE, GOUTTES));
        MobFxStyles.hazard(CuvardEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, VERRE, LaboMobs.ACIDE));
        MobFxStyles.shot(AlambiqueEntity.STYLE_FIOLE, (s, ps, out, cam) -> orb(s, ps, out, cam, FIOLE, LaboMobs.ACIDE, 0.45F));
        MobFxStyles.hazard(AlambiqueEntity.STYLE_BRIS, (s, ps, out, cam) -> slam(s, ps, out, cam, VERRE, LaboMobs.ACIDE));
        MobFxStyles.hazard(AlambiqueEntity.STYLE_FLAQUE, LaboMobsClient::pool);
        MobFxStyles.hazard(AlambiqueEntity.STYLE_VAPEUR, LaboMobsClient::steam);
        MobFxStyles.hazard(AlambiqueEntity.STYLE_SOIN, LaboMobsClient::heal);
        MobFxStyles.hazard(AlambiqueEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, VERRE, LaboMobs.CUIVRE));
        MobFxStyles.hazard(ChimeratEntity.STYLE_CROCS, (s, ps, out, cam) -> pop(s, ps, out, cam, LaboMobs.PALE));
        MobFxStyles.shot(ChimeratEntity.STYLE_DARD, (s, ps, out, cam) -> orb(s, ps, out, cam, DARD, LaboMobs.TOXIQUE, 0.3F));
        MobFxStyles.hazard(ChimeratEntity.STYLE_PIQUE, (s, ps, out, cam) -> pop(s, ps, out, cam, LaboMobs.TOXIQUE));
        MobFxStyles.hazard(ChimeratEntity.STYLE_CHARGE, LaboMobsClient::trail);
        MobFxStyles.hazard(ChimeratEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GRAVATS, LaboMobs.SANG));
        MobFxStyles.hazard(GelatideEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, GOUTTES, LaboMobs.ACIDE));
        MobFxStyles.shot(GelatideEntity.STYLE_GLU, (s, ps, out, cam) -> orb(s, ps, out, cam, GOUTTE, LaboMobs.ACIDE, 0.55F));
        MobFxStyles.hazard(GelatideEntity.STYLE_ECLAT, (s, ps, out, cam) -> slam(s, ps, out, cam, GOUTTES, LaboMobs.ACIDE));
        MobFxStyles.hazard(GelatideEntity.STYLE_FLAQUE, LaboMobsClient::pool);
        MobFxStyles.shot(GelatideEntity.STYLE_GOUTTE, (s, ps, out, cam) -> orb(s, ps, out, cam, GOUTTE, LaboMobs.TOXIQUE, 0.4F));
        MobFxStyles.hazard(GelatideEntity.STYLE_DIVISE, (s, ps, out, cam) -> slam(s, ps, out, cam, GOUTTES, LaboMobs.PALE));
        MobFxStyles.hazard(GelatideEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GOUTTES, LaboMobs.ACIDE));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(HomonculeModel.LAYER, HomonculeModel::createBodyLayer);
        event.registerLayerDefinition(CuvardModel.LAYER, CuvardModel::createBodyLayer);
        event.registerLayerDefinition(AlambiqueModel.LAYER, AlambiqueModel::createBodyLayer);
        event.registerLayerDefinition(ChimeratModel.LAYER, ChimeratModel::createBodyLayer);
        event.registerLayerDefinition(GelatideModel.LAYER, GelatideModel::createBodyLayer);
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
                FxDraw.ground(b, p, 0, 0.05F + 0.01F * k, 0, r * u, 0, FxDraw.col(LaboMobs.ACIDE, f * (1 - u)));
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
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : LaboMobs.ACIDE, f));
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
                FxDraw.billboard(b, p, cam, d[0] * z, 0, d[1] * z, 0.3F + 0.11F * t, k, FxDraw.col(k % 2 == 0 ? LaboMobs.PALE : LaboMobs.ACIDE, 1.0F - t / 12.0F));
            }
        });
    }

    /** Jet d'acide : gouttes et lueur qui partent en cloche de la gueule vers le sol. */
    private static void jet(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        spray(s, ps, out, cam, GOUTTE, LaboMobs.ACIDE, 90, 2.0F, 0.18F);
    }

    /** Vapeur : bouffees blanches qui enflent. */
    private static void steam(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        spray(s, ps, out, cam, BUEE, LaboMobs.VAPEUR, 60, 0.2F, 0.5F);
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

    /** Distillation : colonne d'elixir et croix de soin qui montent. */
    private static void heal(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        swirl(s, ps, out, cam, LaboMobs.TOXIQUE);
        float f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(CROIX), (p, b) -> {
            Random rnd = new Random(s.seed * 229L);
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.6F + rnd.nextFloat() * (s.radius - 0.6F), y = 0.3F + (s.age * 0.07F + rnd.nextFloat() * 2.0F) % 2.6F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.2F, 0, 0, 0, 1, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    /** Charge : poussiere et eclairs d'acide le long de la trajectoire. */
    private static void trail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 233L);
            for (int i = 0; i < 36; i++) {
                float z = s.radius * i / 36.0F, t = s.age - 10.0F * i / 36.0F;
                if (t < 0 || t > 9) continue;
                float x = (rnd.nextFloat() - 0.5F) * 0.8F;
                FxDraw.billboard(b, p, cam, d[0] * z - d[1] * x, 0.15F + 0.05F * t + rnd.nextFloat() * 0.3F, d[1] * z + d[0] * x, 0.18F + 0.03F * t, 0,
                        FxDraw.col(i % 3 == 0 ? LaboMobs.PALE : LaboMobs.ACIDE, 0.8F * (1 - t / 9.0F)));
            }
        });
    }
}
