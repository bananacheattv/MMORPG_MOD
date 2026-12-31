package com.mmorpg.client.model.donjonmob.colisee;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.colisee.RetiaireAnims;
import com.mmorpg.entity.donjonmob.colisee.RetiaireEntity;
import com.mmorpg.entity.donjonmob.colisee.MyrmillonAnims;
import com.mmorpg.entity.donjonmob.colisee.MyrmillonEntity;
import com.mmorpg.entity.donjonmob.colisee.FauvareneAnims;
import com.mmorpg.entity.donjonmob.colisee.FauvareneEntity;
import com.mmorpg.entity.donjonmob.colisee.SagittaureAnims;
import com.mmorpg.entity.donjonmob.colisee.SagittaureEntity;
import com.mmorpg.entity.donjonmob.colisee.AquilinAnims;
import com.mmorpg.entity.donjonmob.colisee.AquilinEntity;
import com.mmorpg.entity.donjonmob.colisee.ColiseeMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Colisee des Champions : rendus, couches de modele et peintres des tirs et des zones. */
public final class ColiseeMobsClient {
    private static final Identifier FILET = tex("filet"), FLECHE = tex("fleche"), PLUME_T = tex("plume"), SCEAU = tex("sceau"),
            SABLE = tex("sable"), MARBRE = tex("marbre"), BRONZE = tex("bronze"), CRIN = tex("crin"), DUVET = tex("duvet");

    private ColiseeMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/colisee_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ColiseeMobs.RETIAIRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RetiaireModel.LAYER), RetiaireModel.animations(), RetiaireAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "retiaire", RetiaireAnims.COUNT, 0.5F, RetiaireEntity.RENDER_SCALE));
        event.registerEntityRenderer(ColiseeMobs.MYRMILLON.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MyrmillonModel.LAYER), MyrmillonModel.animations(), MyrmillonAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "myrmillon", MyrmillonAnims.COUNT, 0.9F, MyrmillonEntity.RENDER_SCALE));
        event.registerEntityRenderer(ColiseeMobs.FAUVARENE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FauvareneModel.LAYER), FauvareneModel.animations(), FauvareneAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "fauvarene", FauvareneAnims.COUNT, 0.9F, FauvareneEntity.RENDER_SCALE));
        event.registerEntityRenderer(ColiseeMobs.SAGITTAURE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(SagittaureModel.LAYER), SagittaureModel.animations(), SagittaureAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.25F),
                "sagittaure", SagittaureAnims.COUNT, 1.0F, SagittaureEntity.RENDER_SCALE));
        event.registerEntityRenderer(ColiseeMobs.AQUILIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(AquilinModel.LAYER), AquilinModel.animations(), AquilinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.1F),
                "aquilin", AquilinAnims.COUNT, 0.6F, AquilinEntity.RENDER_SCALE));

        MobFxStyles.hazard(RetiaireEntity.STYLE_ESTOC, (s, ps, out, cam) -> pop(s, ps, out, cam, ColiseeMobs.MARBRE));
        MobFxStyles.shot(RetiaireEntity.STYLE_FILET, (s, ps, out, cam) -> orb(s, ps, out, cam, FILET, ColiseeMobs.SABLE, 0.9F));
        MobFxStyles.hazard(RetiaireEntity.STYLE_ECLAT, ColiseeMobsClient::net);
        MobFxStyles.hazard(RetiaireEntity.STYLE_FAUCHE, (s, ps, out, cam) -> sweep(s, ps, out, cam, ColiseeMobs.OR));
        MobFxStyles.hazard(RetiaireEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, SABLE, ColiseeMobs.POURPRE));
        MobFxStyles.hazard(MyrmillonEntity.STYLE_TAILLE, ColiseeMobsClient::claws);
        MobFxStyles.hazard(MyrmillonEntity.STYLE_TRAIT, ColiseeMobsClient::trail);
        MobFxStyles.hazard(MyrmillonEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, BRONZE, ColiseeMobs.OR));
        MobFxStyles.hazard(MyrmillonEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, ColiseeMobs.BRONZE, MARBRE));
        MobFxStyles.hazard(MyrmillonEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, BRONZE, ColiseeMobs.OR));
        MobFxStyles.hazard(FauvareneEntity.STYLE_GRIFFES, ColiseeMobsClient::claws);
        MobFxStyles.hazard(FauvareneEntity.STYLE_CIBLE, ColiseeMobsClient::mark);
        MobFxStyles.hazard(FauvareneEntity.STYLE_RECEPTION, (s, ps, out, cam) -> slam(s, ps, out, cam, SABLE, ColiseeMobs.SABLE));
        MobFxStyles.hazard(FauvareneEntity.STYLE_RUGIT, (s, ps, out, cam) -> ring(s, ps, out, cam, ColiseeMobs.OR, SABLE));
        MobFxStyles.hazard(FauvareneEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, CRIN, ColiseeMobs.SABLE));
        MobFxStyles.shot(SagittaureEntity.STYLE_FLECHE, (s, ps, out, cam) -> orb(s, ps, out, cam, FLECHE, ColiseeMobs.OR, 0.55F));
        MobFxStyles.hazard(SagittaureEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, ColiseeMobs.OR));
        MobFxStyles.hazard(SagittaureEntity.STYLE_PLUIE, ColiseeMobsClient::rain);
        MobFxStyles.hazard(SagittaureEntity.STYLE_TIR, (s, ps, out, cam) -> pop(s, ps, out, cam, ColiseeMobs.OR));
        MobFxStyles.hazard(SagittaureEntity.STYLE_RUADE, (s, ps, out, cam) -> slam(s, ps, out, cam, SABLE, ColiseeMobs.SABLE));
        MobFxStyles.hazard(SagittaureEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, CRIN, ColiseeMobs.OR));
        MobFxStyles.hazard(AquilinEntity.STYLE_SERRES, ColiseeMobsClient::claws);
        MobFxStyles.shot(AquilinEntity.STYLE_PLUME, (s, ps, out, cam) -> orb(s, ps, out, cam, PLUME_T, ColiseeMobs.MARBRE, 0.45F));
        MobFxStyles.hazard(AquilinEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, ColiseeMobs.MARBRE));
        MobFxStyles.hazard(AquilinEntity.STYLE_VENT, ColiseeMobsClient::gale);
        MobFxStyles.hazard(AquilinEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, DUVET, ColiseeMobs.MARBRE));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(RetiaireModel.LAYER, RetiaireModel::createBodyLayer);
        event.registerLayerDefinition(MyrmillonModel.LAYER, MyrmillonModel::createBodyLayer);
        event.registerLayerDefinition(FauvareneModel.LAYER, FauvareneModel::createBodyLayer);
        event.registerLayerDefinition(SagittaureModel.LAYER, SagittaureModel::createBodyLayer);
        event.registerLayerDefinition(AquilinModel.LAYER, AquilinModel::createBodyLayer);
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
        out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float u = ((t + k * 8) % 24) / 24.0F;
                FxDraw.ground(b, p, 0, 0.05F + 0.01F * k, 0, r * u, 0, FxDraw.col(ColiseeMobs.BRONZE, f * (1 - u)));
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
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : ColiseeMobs.BRONZE, f));
                }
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
                        FxDraw.col(i % 3 == 0 ? ColiseeMobs.OR : ColiseeMobs.BRONZE, 0.8F * (1 - t / 9.0F)));
            }
        });
    }

    /** Filet retombe : la maille s'etale au sol. */
    private static void net(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, r = s.radius * Mth.clamp(0.4F + t / 6.0F, 0, 1), f = fade(s, 6.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FILET), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, f)));
        pop(s, ps, out, cam, ColiseeMobs.SABLE);
    }

    /** Arc de lame tournant autour du mob. */
    private static void sweep(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age, f = fade(s, 6.0F), head = s.yaw * Mth.DEG_TO_RAD - 1.6F + t * 0.75F;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 40; i++) {
                float a = head - i * 0.1F, k = 1.0F - i / 40.0F;
                FxDraw.billboard(b, p, cam, -Mth.sin(a) * s.radius * 0.9F, 0, Mth.cos(a) * s.radius * 0.9F, 0.3F * k + 0.05F, 0, FxDraw.col(i < 4 ? 0xFFFFFF : color, f * k));
            }
        });
    }

    /** Cercle qui annonce le point de chute. */
    private static void mark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.life), 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(ColiseeMobs.POURPRE, 0.9F));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, s.age * 0.1F, FxDraw.col(ColiseeMobs.OR, 0.8F));
        });
    }

    /** Pluie de fleches : sceau d'annonce, les fleches tombent puis restent plantees. */
    private static void rain(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), after = t - s.delay, f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(SCEAU), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, t * 0.06F, FxDraw.col(ColiseeMobs.POURPRE, after < 0 ? 0.9F : 0.4F * f));
            FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * u, -t * 0.1F, FxDraw.col(ColiseeMobs.OR, 0.8F * f));
        });
        if (after < -4) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(FLECHE), (p, b) -> {
            Random rnd = new Random(s.seed * 277L);
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.85F * Mth.sqrt(rnd.nextFloat()), lag = rnd.nextFloat() * 3.0F;
                float y = Mth.clamp((-after + lag) * 0.8F, 0.25F, 3.5F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.3F, -2.36F, FxDraw.colA(0xFFFFFF, f));
            }
        });
        if (after < 0) return;
        slam(s, ps, out, cam, SABLE, ColiseeMobs.SABLE);
    }

    /** Coup de vent : onde blanche et plumes emportees en spirale. */
    private static void gale(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        ring(s, ps, out, cam, ColiseeMobs.MARBRE, DUVET);
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), f = fade(s, 10.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 90; i++) {
                float k = i / 90.0F, a = i * 0.55F + t * 0.4F, r = 0.6F + s.radius * u * k;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.2F + 2.2F * (1 - k) * u, Mth.sin(a) * r, 0.14F, 0, FxDraw.col(ColiseeMobs.MARBRE, 0.6F * f));
            }
        });
    }
}
