package com.mmorpg.client.model.donjonmob.forge;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.forge.EnclumierAnims;
import com.mmorpg.entity.donjonmob.forge.EnclumierEntity;
import com.mmorpg.entity.donjonmob.forge.FondeurAnims;
import com.mmorpg.entity.donjonmob.forge.FondeurEntity;
import com.mmorpg.entity.donjonmob.forge.ForgeMobs;
import com.mmorpg.entity.donjonmob.forge.RunegardeAnims;
import com.mmorpg.entity.donjonmob.forge.RunegardeEntity;
import com.mmorpg.entity.donjonmob.forge.RivetierAnims;
import com.mmorpg.entity.donjonmob.forge.RivetierEntity;
import com.mmorpg.entity.donjonmob.forge.SouffletAnims;
import com.mmorpg.entity.donjonmob.forge.SouffletEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Forge des Profondeurs : rendus, couches de modele et peintres des zones. */
public final class ForgeMobsClient {
    private static final Identifier DALLE = tex("dalle"), ANNEAU = tex("anneau_braise"), DEBRIS = tex("debris"),
            FLAMMES = tex("flammes"), FLAQUE = tex("flaque_braise"),
            RIVET = tex("rivet"),
            FONTE = tex("nappe_fonte"), RUNE_SOL = tex("cercle_rune");

    private ForgeMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/forge_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ForgeMobs.ENCLUMIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(EnclumierModel.LAYER), EnclumierModel.animations(), EnclumierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "enclumier", EnclumierAnims.COUNT, 0.9F, EnclumierEntity.RENDER_SCALE));
        MobFxStyles.hazard(EnclumierEntity.STYLE_DALLE, ForgeMobsClient::slab);
        MobFxStyles.hazard(EnclumierEntity.STYLE_ANNEAU, ForgeMobsClient::emberRing);
        MobFxStyles.hazard(EnclumierEntity.STYLE_GERBE, ForgeMobsClient::sparkBurst);
        MobFxStyles.hazard(EnclumierEntity.STYLE_TRAINEE, ForgeMobsClient::emberTrail);
        MobFxStyles.hazard(EnclumierEntity.STYLE_FERRAILLE, ForgeMobsClient::scrap);
        event.registerEntityRenderer(ForgeMobs.SOUFFLET.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(SouffletModel.LAYER), SouffletModel.animations(), SouffletAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "soufflet", SouffletAnims.COUNT, 0.6F, SouffletEntity.RENDER_SCALE));
        MobFxStyles.hazard(SouffletEntity.STYLE_FEU, ForgeMobsClient::fireCone);
        MobFxStyles.hazard(SouffletEntity.STYLE_RAFALE, ForgeMobsClient::gust);
        MobFxStyles.shot(SouffletEntity.STYLE_BRAISE, ForgeMobsClient::ember);
        MobFxStyles.hazard(SouffletEntity.STYLE_FLAQUE, ForgeMobsClient::emberPool);
        MobFxStyles.hazard(SouffletEntity.STYLE_CENDRES, ForgeMobsClient::ashes);
        event.registerEntityRenderer(ForgeMobs.RIVETIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RivetierModel.LAYER), RivetierModel.animations(), RivetierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "rivetier", RivetierAnims.COUNT, 0.5F, RivetierEntity.RENDER_SCALE));
        MobFxStyles.shot(RivetierEntity.STYLE_RIVET, ForgeMobsClient::rivet);
        MobFxStyles.hazard(RivetierEntity.STYLE_IMPACT, ForgeMobsClient::rivetHit);
        MobFxStyles.hazard(RivetierEntity.STYLE_ECLAIR, ForgeMobsClient::muzzleFlash);
        MobFxStyles.hazard(RivetierEntity.STYLE_LIGNE, ForgeMobsClient::rivetLine);
        MobFxStyles.hazard(RivetierEntity.STYLE_PIECES, ForgeMobsClient::parts);
        event.registerEntityRenderer(ForgeMobs.FONDEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FondeurModel.LAYER), FondeurModel.animations(), FondeurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "fondeur", FondeurAnims.COUNT, 0.8F, FondeurEntity.RENDER_SCALE));
        event.registerEntityRenderer(ForgeMobs.RUNEGARDE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RunegardeModel.LAYER), RunegardeModel.animations(), RunegardeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "runegarde", RunegardeAnims.COUNT, 0.6F, RunegardeEntity.RENDER_SCALE));
        MobFxStyles.hazard(FondeurEntity.STYLE_NAPPE, ForgeMobsClient::ladleWave);
        MobFxStyles.hazard(FondeurEntity.STYLE_RIVIERE, ForgeMobsClient::moltenRiver);
        MobFxStyles.hazard(FondeurEntity.STYLE_FLAQUE, ForgeMobsClient::moltenPool);
        MobFxStyles.hazard(FondeurEntity.STYLE_BOUILLON, ForgeMobsClient::boiling);
        MobFxStyles.hazard(FondeurEntity.STYLE_ERUPTION, ForgeMobsClient::eruption);
        MobFxStyles.hazard(FondeurEntity.STYLE_CROUTE, ForgeMobsClient::crust);
        MobFxStyles.hazard(RunegardeEntity.STYLE_ARC, ForgeMobsClient::runeCleave);
        MobFxStyles.hazard(RunegardeEntity.STYLE_RUNE, ForgeMobsClient::runeBlast);
        MobFxStyles.hazard(RunegardeEntity.STYLE_SERMENT, ForgeMobsClient::oathCircle);
        MobFxStyles.hazard(RunegardeEntity.STYLE_AME, ForgeMobsClient::soulLeaves);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(EnclumierModel.LAYER, EnclumierModel::createBodyLayer);
        event.registerLayerDefinition(SouffletModel.LAYER, SouffletModel::createBodyLayer);
        event.registerLayerDefinition(RivetierModel.LAYER, RivetierModel::createBodyLayer);
        event.registerLayerDefinition(FondeurModel.LAYER, FondeurModel::createBodyLayer);
        event.registerLayerDefinition(RunegardeModel.LAYER, RunegardeModel::createBodyLayer);
    }

    /** Debris (image 0..3 : deux fers, deux pierres) projetes en couronne depuis le centre. */
    private static void debris(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, MobHazardRenderer.State s, int n, float speed, float fade) {
        Random rnd = new Random(s.seed * 113L);
        float t = s.age;
        for (int i = 0; i < n; i++) {
            float a = rnd.nextFloat() * Mth.TWO_PI, sp = speed * (0.5F + rnd.nextFloat()), vy = 0.16F + rnd.nextFloat() * 0.16F;
            float y = vy * t - 0.022F * t * t, r = sp * Math.min(t, vy / 0.022F);
            float u = (i & 3) * 0.25F;
            FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, Math.max(0.07F, y), Mth.sin(a) * r, 0.09F + rnd.nextFloat() * 0.09F, y > 0 ? t * 0.5F + i : i,
                    u, 0, u + 0.25F, 1, FxDraw.colA(0xFFFFFF, fade), FxDraw.FULL);
        }
    }

    /** La dalle eclate : fissures incandescentes qui s'eteignent, choc, debris. */
    private static void slab(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(DALLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.7F + 0.3F * FxDraw.ease(Mth.clamp(t / 4.0F, 0, 1))), s.seed, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * (0.3F + 0.2F * t), s.seed, FxDraw.col(0xFFC070, 0.8F * Mth.clamp(1 - t / 7.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.3F, 0, 1.0F + 0.15F * t, 0, FxDraw.col(ForgeMobs.BRAISE, 0.7F * Mth.clamp(1 - t / 8.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.translucent(DEBRIS), (p, b) -> debris(b, p, cam, s, 14, 0.1F, fade));
    }

    /** Couronne d'etincelles : anneau de braise au sol qui court jusqu'au rayon, langues d'etincelles a son front. */
    private static void emberRing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F), r = 0.8F + (s.radius - 0.8F) * u;
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ANNEAU), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r / 0.86F, s.seed, FxDraw.col(0xFFFFFF, fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, r * 0.82F, -s.seed, FxDraw.col(ForgeMobs.BRAISE, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 127L);
            for (int i = 0; i < 48; i++) {
                float a = (i + rnd.nextFloat()) / 48.0F * Mth.TWO_PI, h = 0.2F + 0.5F * rnd.nextFloat();
                float y = 0.1F + h * Math.abs(Mth.sin(t * 0.5F + i));
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.08F + 0.07F * rnd.nextFloat(), 0,
                        FxDraw.col(i % 3 == 0 ? ForgeMobs.BRAISE_VIVE : ForgeMobs.BRAISE, fade));
            }
        });
    }

    /** Coup sur l'enclume : eclair blanc et traits d'etincelles qui retombent. */
    private static void sparkBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F, 0, FxDraw.col(0xFFD090, Mth.clamp(1 - t / 5.0F, 0, 1)));
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 26; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.06F + rnd.nextFloat() * 0.12F, vy = 0.05F + rnd.nextFloat() * 0.18F;
                for (int k = 0; k < 4; k++) {
                    float tk = Math.max(0, t - k * 0.6F);
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * sp * tk, vy * tk - 0.018F * tk * tk, Mth.sin(a) * sp * tk, 0.09F - k * 0.018F, 0,
                            FxDraw.col(k == 0 ? ForgeMobs.BRAISE_VIVE : ForgeMobs.BRAISE, fade * (1.0F - k * 0.22F)));
                }
            }
        });
    }

    /** Charge : braises et dalle rayee laissees derriere. */
    private static void emberTrail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float fade = Mth.clamp((s.life - s.age) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, 0.9F, 0, FxDraw.col(ForgeMobs.BRAISE, 0.5F * fade));
            Random rnd = new Random(s.seed * 137L);
            for (int i = 0; i < 6; i++) {
                FxDraw.billboard(b, p, cam, rnd.nextFloat() - 0.5F, 0.1F + rnd.nextFloat() * 0.3F + 0.03F * s.age, rnd.nextFloat() - 0.5F, 0.08F, 0,
                        FxDraw.col(ForgeMobs.BRAISE_VIVE, fade));
            }
        });
    }

    /** Mort : la ferraille s'eparpille sur une dalle noircie, le feu du foyer s'eteint. */
    private static void scrap(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(DALLE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.5F + 0.5F * FxDraw.ease(Mth.clamp(t / 12.0F, 0, 1))), s.seed, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(DEBRIS), (p, b) -> debris(b, p, cam, s, 20, 0.08F, fade));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.9F + 0.03F * t, 0, 0.6F, 0, FxDraw.col(ForgeMobs.BRAISE, 0.7F * Mth.clamp(1.0F - t / 34.0F, 0, 1))));
    }

    // ------------------------------------------------------------------------------------------ peintres : Soufflet

    /** Direction du regard (lacet) en repere local de la zone. */
    private static float[] ahead(float yaw) {
        return new float[]{-Mth.sin(yaw * Mth.DEG_TO_RAD), Mth.cos(yaw * Mth.DEG_TO_RAD)};
    }

    /** Cone de flammes : bouffees qui grossissent en s'eloignant de la tuyere (radius = portee, delay = duree du jet). */
    private static void fireCone(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, d = Math.max(1, s.delay);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            Random rnd = new Random(s.seed * 139L);
            for (int i = 0; i < 90; i++) {
                float born = rnd.nextFloat() * d, age = t - born, side = rnd.nextFloat() - 0.5F, up = rnd.nextFloat() - 0.6F;
                if (age < 0 || age > 8) continue;
                float u = age / 8.0F, dist = s.radius * u, sp = dist * 0.5F;
                int frame = Math.min(3, (int) (u * 4));
                FxDraw.billboardUV(b, p, cam, f[0] * dist - f[1] * side * sp, up * sp * 0.6F - 0.15F * dist / s.radius,
                        f[1] * dist + f[0] * side * sp, 0.14F + 0.5F * u, born + age * 0.2F, frame * 0.25F, 0, frame * 0.25F + 0.25F, 1,
                        FxDraw.col(0xFFFFFF, 0.85F * (1.0F - u * u)), FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, f[0] * 0.2F, 0, f[1] * 0.2F, 0.8F, 0,
                FxDraw.col(ForgeMobs.BRAISE, 0.7F * Mth.clamp((s.delay - t) / 4.0F, 0, 1))));
    }

    /** Rafale : anneaux d'air verticaux qui s'elargissent en avancant et traits de vent. */
    private static void gust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int i = 0; i < 4; i++) {
                float u = (t - i * 1.6F) / 8.0F;
                if (u < 0 || u > 1) continue;
                FxDraw.billboard(b, p, cam, f[0] * s.radius * u, -0.2F * u, f[1] * s.radius * u, 0.3F + 1.2F * u, i, FxDraw.col(0xE8E4DC, 0.75F * (1 - u)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 149L);
            for (int i = 0; i < 40; i++) {
                float side = rnd.nextFloat() - 0.5F, up = rnd.nextFloat() - 0.6F, dist = (0.3F + 0.5F * rnd.nextFloat()) * t;
                if (dist > s.radius) continue;
                for (int k = 0; k < 4; k++) {
                    float dk = Math.max(0, dist - k * 0.18F), sp = dk * 0.6F;
                    FxDraw.billboard(b, p, cam, f[0] * dk - f[1] * side * sp, up * sp * 0.6F, f[1] * dk + f[0] * side * sp, 0.09F, 0,
                            FxDraw.col(0xF2EEE6, fade * (0.6F - k * 0.13F)));
                }
            }
        });
    }

    /** Braise en vol : boule de charbon ardent et traine. */
    private static void ember(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) ->
                FxDraw.billboardUV(b, p, cam, 0, 0, 0, 0.32F, s.age * 0.5F, 0, 0, 0.25F, 1, 0xFFFFFFFF, FxDraw.FULL));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 1; i < Math.min(8, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.22F - i * 0.022F, 0, FxDraw.col(ForgeMobs.BRAISE, 0.8F * (1.0F - i / 8.0F)));
            }
        });
    }

    /** Flaque ardente : visee pendant le vol, puis charbons rougeoyants et flammeches. */
    private static void emberPool(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, after = t - s.delay, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (after < 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, s.seed, FxDraw.col(ForgeMobs.BRAISE, 0.25F + 0.4F * t / Math.max(1, s.delay))));
            return;
        }
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * FxDraw.ease(Mth.clamp(after / 4.0F, 0.3F, 1.0F)), s.seed, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.75F * rnd.nextFloat(), k = (after / 14.0F + rnd.nextFloat()) % 1.0F;
                int frame = Math.min(3, (int) (k * 4));
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, 0.1F + 0.7F * k, Mth.sin(a) * r, 0.28F * (1.0F - 0.5F * k), 0,
                        frame * 0.25F, 0, frame * 0.25F + 0.25F, 1, FxDraw.col(0xFFFFFF, fade * (1.0F - k)), FxDraw.FULL);
            }
        });
    }

    /** Mort : le dernier souffle, nuage de cendres et pieces de bronze. */
    private static void ashes(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(DEBRIS), (p, b) -> debris(b, p, cam, s, 12, 0.07F, fade));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.3F + 0.08F * t), s.seed, FxDraw.col(0xD8D2CC, 0.7F * Mth.clamp(1 - t / 14.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 157L);
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.2F + 0.04F * t * rnd.nextFloat();
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.4F + 0.05F * t * rnd.nextFloat(), Mth.sin(a) * r, 0.2F + 0.01F * t, 0,
                        FxDraw.col(0x6A625C, 0.4F * fade * Mth.clamp(1 - t / 36.0F, 0, 1)));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Rivetier

    /** Rivet en vol : le rivet oriente selon sa trajectoire et une trainee chaude. */
    private static void rivet(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        if (s.trail.size() < 2) return;
        Vector3f back = new Vector3f(s.trail.get(1));
        if (back.lengthSquared() < 1e-6F) return;
        Vector3f dir = new Vector3f(back).negate().normalize();
        out.submitCustomGeometry(ps, FxDraw.translucent(RIVET), (p, b) ->
                FxDraw.ribbon(b, p, cam, new Vector3f(dir).mul(-0.3F), new Vector3f(dir).mul(0.3F), 0.1F, 0.1F, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.2F, 0, FxDraw.col(ForgeMobs.BRAISE, 0.8F));
            for (int i = 1; i < 12; i++) {
                Vector3f q = new Vector3f(dir).mul(-0.2F * i - 0.2F);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.12F - i * 0.008F, 0, FxDraw.col(0xFFC070, 0.7F * (1.0F - i / 12.0F)));
            }
        });
    }

    private static void rivetHit(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F + 0.08F * t, 0, FxDraw.col(0xFFD090, 0.9F * Mth.clamp(1 - t / 6.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.2F + 0.12F * t, 0, FxDraw.col(0xFFFFFF, 0.8F * Mth.clamp(1 - t / 8.0F, 0, 1))));
    }

    private static void muzzleFlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float k = Mth.clamp(1.0F - s.age / 5.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F * k + 0.1F, 0, FxDraw.col(0xFFE6B0, k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 1.0F, 0, FxDraw.col(ForgeMobs.BRAISE, 0.5F * k));
        });
    }

    /** Clouage : rivets geants qui jaillissent l'un apres l'autre le long de la ligne. */
    private static void rivetLine(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        int n = Math.max(1, (int) (s.radius / 1.1F));
        out.submitCustomGeometry(ps, FxDraw.translucent(RIVET), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float rise = FxDraw.ease(Mth.clamp(age / 2.0F, 0.0F, 1.0F)) * fade, d = (i + 1) * 1.1F;
                for (int k = -1; k <= 1; k++) {
                    float side = k * 0.34F, h = (k == 0 ? 1.15F : 0.75F) * rise;
                    Vector3f base = new Vector3f(f[0] * d - f[1] * side, -0.1F, f[1] * d + f[0] * side);
                    FxDraw.ribbon(b, p, cam, base, new Vector3f(base.x + k * 0.1F * rise, h, base.z), 0.14F, 0.14F, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF);
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float d = (i + 1) * 1.1F;
                FxDraw.ground(b, p, f[0] * d, 0.04F + i * 0.001F, f[1] * d, 0.8F, i, FxDraw.col(ForgeMobs.BRAISE, fade * Mth.clamp(1 - age / 18.0F, 0.25F, 1)));
            }
        });
    }

    private static void parts(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float fade = Mth.clamp((s.life - s.age) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(DEBRIS), (p, b) -> debris(b, p, cam, s, 18, 0.07F, fade));
    }

    // ------------------------------------------------------------------------------------------ peintres : Fondeur

    /** Bulles et eclaboussures de fonte, sur un disque de rayon r. */
    private static void splashes(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, int seed, float age, float r, int n, float height, float fade) {
        Random rnd = new Random(seed * 163L);
        for (int i = 0; i < n; i++) {
            float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), k = (age / (8.0F + 8.0F * rnd.nextFloat()) + rnd.nextFloat()) % 1.0F;
            int frame = Math.min(3, (int) (k * 4));
            FxDraw.billboardUV(b, p, cam, Mth.cos(a) * d, 0.08F + height * Mth.sin(k * Mth.PI), Mth.sin(a) * d, 0.2F * (1.0F - 0.5F * k), 0,
                    frame * 0.25F, 0, frame * 0.25F + 0.25F, 1, FxDraw.col(0xFFFFFF, fade * (1.0F - k * k)), FxDraw.FULL);
        }
    }

    /** Louche : un arc de fonte projete devant lui, qui retombe et fige. */
    private static void ladleWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            Random rnd = new Random(s.seed * 167L);
            for (int i = 0; i < 60; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 2.2F, sp = s.radius * (0.4F + 0.6F * rnd.nextFloat());
                float born = (side + 1.1F) * 1.4F, age = t - born;
                if (age < 0) continue;
                float u = Mth.clamp(age / 9.0F, 0.0F, 1.0F), d = sp * u, y = 0.7F * Mth.sin(u * Mth.PI) - 0.8F * u;
                float cos = Mth.cos(side), sin = Mth.sin(side), dx = f[0] * cos - f[1] * sin, dz = f[1] * cos + f[0] * sin;
                FxDraw.billboardUV(b, p, cam, dx * d, y, dz * d, 0.24F - 0.1F * u, born, 0.25F, 0, 0.5F, 1, FxDraw.col(0xFFFFFF, fade), FxDraw.FULL);
            }
        });
    }

    /** Coulee : la riviere de fonte avance dalle par dalle, bouillonne, puis s'eteint. */
    private static void moltenRiver(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        int n = Math.max(1, (int) (s.radius / 1.1F));
        out.submitCustomGeometry(ps, FxDraw.translucent(FONTE), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float d = (i + 0.7F) * 1.1F;
                FxDraw.ground(b, p, f[0] * d, 0.03F + i * 0.002F, f[1] * d, 0.95F * FxDraw.ease(Mth.clamp(age / 4.0F, 0.2F, 1)), i * 1.7F, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float d = (i + 0.7F) * 1.1F;
                Random rnd = new Random(s.seed * 173L + i);
                for (int k = 0; k < 4; k++) {
                    float u = (age / 12.0F + rnd.nextFloat()) % 1.0F;
                    int frame = Math.min(3, (int) (u * 4));
                    FxDraw.billboardUV(b, p, cam, f[0] * d + rnd.nextFloat() - 0.5F, 0.1F + 0.6F * u, f[1] * d + rnd.nextFloat() - 0.5F, 0.22F, 0,
                            frame * 0.25F, 0, frame * 0.25F + 0.25F, 1, FxDraw.col(0xFFFFFF, fade * (1 - u)), FxDraw.FULL);
                }
            }
        });
    }

    private static void moltenPool(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F), grow = FxDraw.ease(Mth.clamp(t / Math.max(1.0F, s.delay), 0.1F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.translucent(FONTE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, s.radius * grow, s.seed, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> splashes(b, p, cam, s.seed, t, s.radius * 0.8F, 7, 0.5F, fade * grow));
    }

    /** Pendant qu'il est sous terre : la marmite bouillonne et un anneau annonce l'explosion. */
    private static void boiling(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.life), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FONTE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.5F + 0.5F * u), s.seed + t * 0.02F, FxDraw.colA(0xFFFFFF, 0.9F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * 1.9F, s.seed, FxDraw.col(ForgeMobs.BRAISE, 0.2F + 0.45F * u));
            FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * 1.9F * (1.0F - u), -s.seed, FxDraw.col(0xFFE6B0, 0.4F * u));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> splashes(b, p, cam, s.seed, t * (1.0F + u), s.radius * 0.8F, 14, 0.4F + u, 1.0F));
    }

    private static void eruption(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age;
        emberRing(s, ps, out, cam);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            Random rnd = new Random(s.seed * 179L);
            for (int i = 0; i < 50; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + rnd.nextFloat() * 0.11F, vy = 0.2F + rnd.nextFloat() * 0.3F;
                float y = vy * t - 0.022F * t * t;
                if (y < 0) continue;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * sp * t, y, Mth.sin(a) * sp * t, 0.22F, t * 0.3F + i, 0.25F, 0, 0.5F, 1, 0xFFFFFFFF, FxDraw.FULL);
            }
        });
    }

    /** Mort : la fonte s'etale et se fige en croute noire. */
    private static void crust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F), cool = Mth.clamp(t / 36.0F, 0.0F, 1.0F);
        int shade = (int) (255 - 190 * cool);
        out.submitCustomGeometry(ps, FxDraw.translucent(FONTE), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0,
                s.radius * (0.4F + 0.6F * FxDraw.ease(Mth.clamp(t / 30.0F, 0, 1))), s.seed, FxDraw.colA(shade << 16 | shade << 8 | shade, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> splashes(b, p, cam, s.seed, t, s.radius * 0.6F, 8, 0.4F, fade * (1.0F - cool)));
    }

    // ------------------------------------------------------------------------------------------ peintres : Runegarde

    /** Taille : grand arc bleu a hauteur de hache. */
    private static void runeCleave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, sweep = Mth.clamp(t / 4.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 7.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 60; i++) {
                float u = i / 59.0F;
                if (u > sweep) break;
                float a = -1.35F + 2.7F * u, cos = Mth.cos(a), sin = Mth.sin(a), dx = f[0] * cos - f[1] * sin, dz = f[1] * cos + f[0] * sin;
                for (int k = 0; k < 3; k++) {
                    float r = s.radius - 0.35F - k * 0.3F;
                    FxDraw.billboard(b, p, cam, dx * r, 0.05F * k, dz * r, (0.24F - k * 0.05F) * (0.4F + 0.6F * u), 0,
                            FxDraw.col(k == 0 ? 0xE0F8FF : ForgeMobs.RUNE, fade * (0.85F - k * 0.22F)));
                }
            }
        });
    }

    /** Rune : le sceau se trace sous la cible, puis une colonne de lumiere bleue en jaillit. */
    private static void runeBlast(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), pre = Mth.clamp(t / d, 0.0F, 1.0F), after = t - d, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(RUNE_SOL), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0,
                s.radius * (0.55F + 0.45F * FxDraw.ease(pre)), t * 0.06F, FxDraw.col(0xFFFFFF, (0.35F + 0.65F * pre) * fade)));
        if (after < 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float k = Mth.clamp(1.0F - after / 14.0F, 0.0F, 1.0F);
            for (int i = 0; i < 14; i++) {
                FxDraw.billboard(b, p, cam, 0, 0.2F + i * 0.3F * Mth.clamp(after / 3.0F, 0, 1), 0, s.radius * 0.6F * (1.0F - i / 18.0F) * k, 0,
                        FxDraw.col(i < 3 ? 0xE0F8FF : ForgeMobs.RUNE, 0.6F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.5F + 0.12F * after), s.seed,
                FxDraw.col(0xFFFFFF, Mth.clamp(1.0F - after / 10.0F, 0, 1))));
    }

    /** Serment : grand cercle de runes qui tourne, flammeches bleues qui montent sur son pourtour. */
    private static void oathCircle(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F), open = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(RUNE_SOL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, t * 0.02F, FxDraw.col(0xFFFFFF, 0.8F * fade));
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 0.45F * open, -t * 0.05F, FxDraw.col(0xFFFFFF, 0.55F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 181L);
            for (int i = 0; i < 50; i++) {
                float a = i / 50.0F * Mth.TWO_PI, k = (t / 22.0F + rnd.nextFloat()) % 1.0F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * s.radius * open, 0.1F + 1.4F * k, Mth.sin(a) * s.radius * open, 0.11F * (1.0F - k), 0,
                        FxDraw.col(ForgeMobs.RUNE, fade * (1.0F - k)));
            }
        });
    }

    /** Mort : l'ame du gardien monte, les runes s'eteignent. */
    private static void soulLeaves(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(RUNE_SOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, t * 0.03F, FxDraw.col(0xFFFFFF, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 10; i++) {
                float y = 0.8F + 0.06F * t - i * 0.14F;
                FxDraw.billboard(b, p, cam, Mth.sin(t * 0.2F + i * 0.7F) * 0.15F, y, 0, 0.45F - i * 0.04F, 0,
                        FxDraw.col(i == 0 ? 0xE0F8FF : ForgeMobs.RUNE, 0.7F * fade * (1.0F - i / 11.0F)));
            }
        });
    }
}
