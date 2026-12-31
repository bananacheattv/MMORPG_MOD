package com.mmorpg.client.model.donjonmob.silence;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.silence.EcouteurAnims;
import com.mmorpg.entity.donjonmob.silence.EcouteurEntity;
import com.mmorpg.entity.donjonmob.silence.ChuchoteurAnims;
import com.mmorpg.entity.donjonmob.silence.ChuchoteurEntity;
import com.mmorpg.entity.donjonmob.silence.AmeporteurAnims;
import com.mmorpg.entity.donjonmob.silence.AmeporteurEntity;
import com.mmorpg.entity.donjonmob.silence.TisselaineAnims;
import com.mmorpg.entity.donjonmob.silence.TisselaineEntity;
import com.mmorpg.entity.donjonmob.silence.TaciturneAnims;
import com.mmorpg.entity.donjonmob.silence.TaciturneEntity;
import com.mmorpg.entity.donjonmob.silence.SilenceMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Cite du Silence : rendus, couches de modele et peintres des tirs et des zones. */
public final class SilenceMobsClient {
    private static final Identifier BRUME = tex("brume"), AME = tex("ame"), PELOTE = tex("pelote"), TOILE = tex("toile"), SCEAU = tex("sceau"), TRAIT = tex("trait"),
            SCULK = tex("sculk"), ARDOISE = tex("ardoise"), VOILE = tex("voile"), LAINE = tex("laine"), BRONZE = tex("bronze");

    private SilenceMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/silence_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(SilenceMobs.ECOUTEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(EcouteurModel.LAYER), EcouteurModel.animations(), EcouteurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "ecouteur", EcouteurAnims.COUNT, 1.0F, EcouteurEntity.RENDER_SCALE));
        event.registerEntityRenderer(SilenceMobs.CHUCHOTEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChuchoteurModel.LAYER), ChuchoteurModel.animations(), ChuchoteurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "tete", 0.1F),
                "chuchoteur", ChuchoteurAnims.COUNT, 0.5F, ChuchoteurEntity.RENDER_SCALE));
        event.registerEntityRenderer(SilenceMobs.AMEPORTEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(AmeporteurModel.LAYER), AmeporteurModel.animations(), AmeporteurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "ameporteur", AmeporteurAnims.COUNT, 0.6F, AmeporteurEntity.RENDER_SCALE));
        event.registerEntityRenderer(SilenceMobs.TISSELAINE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TisselaineModel.LAYER), TisselaineModel.animations(), TisselaineAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.1F),
                "tisselaine", TisselaineAnims.COUNT, 1.0F, TisselaineEntity.RENDER_SCALE));
        event.registerEntityRenderer(SilenceMobs.TACITURNE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TaciturneModel.LAYER), TaciturneModel.animations(), TaciturneAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "taciturne", TaciturneAnims.COUNT, 0.7F, TaciturneEntity.RENDER_SCALE));

        MobFxStyles.hazard(EcouteurEntity.STYLE_FRAPPE, (s, ps, out, cam) -> slam(s, ps, out, cam, SCULK, SilenceMobs.AME));
        MobFxStyles.hazard(EcouteurEntity.STYLE_ECHO, SilenceMobsClient::echo);
        MobFxStyles.hazard(EcouteurEntity.STYLE_SECOUSSE, (s, ps, out, cam) -> surge(s, ps, out, cam, ARDOISE, SilenceMobs.AME));
        MobFxStyles.hazard(EcouteurEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SilenceMobs.AME));
        MobFxStyles.hazard(EcouteurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, SCULK, SilenceMobs.AME));
        MobFxStyles.shot(ChuchoteurEntity.STYLE_AME, (s, ps, out, cam) -> orb(s, ps, out, cam, AME, SilenceMobs.VOILE, 0.5F));
        MobFxStyles.hazard(ChuchoteurEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SilenceMobs.VOILE));
        MobFxStyles.hazard(ChuchoteurEntity.STYLE_PLAINTE, (s, ps, out, cam) -> ring(s, ps, out, cam, SilenceMobs.BLANC, VOILE));
        MobFxStyles.hazard(ChuchoteurEntity.STYLE_SUAIRE, SilenceMobsClient::mist);
        MobFxStyles.hazard(ChuchoteurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, VOILE, SilenceMobs.VOILE));
        MobFxStyles.hazard(AmeporteurEntity.STYLE_BALANCIER, (s, ps, out, cam) -> pop(s, ps, out, cam, SilenceMobs.AME));
        MobFxStyles.shot(AmeporteurEntity.STYLE_AME, (s, ps, out, cam) -> orb(s, ps, out, cam, AME, SilenceMobs.AME, 0.6F));
        MobFxStyles.hazard(AmeporteurEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SilenceMobs.AME));
        MobFxStyles.hazard(AmeporteurEntity.STYLE_CIBLE, SilenceMobsClient::seal);
        MobFxStyles.hazard(AmeporteurEntity.STYLE_COLONNE, SilenceMobsClient::bolt);
        MobFxStyles.hazard(AmeporteurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, BRONZE, SilenceMobs.AME));
        MobFxStyles.hazard(TisselaineEntity.STYLE_MORSURE, (s, ps, out, cam) -> pop(s, ps, out, cam, SilenceMobs.BLANC));
        MobFxStyles.shot(TisselaineEntity.STYLE_PELOTE, (s, ps, out, cam) -> orb(s, ps, out, cam, PELOTE, SilenceMobs.BLANC, 0.45F));
        MobFxStyles.hazard(TisselaineEntity.STYLE_ECLAT, (s, ps, out, cam) -> slam(s, ps, out, cam, LAINE, SilenceMobs.LAINE));
        MobFxStyles.hazard(TisselaineEntity.STYLE_TOILE, SilenceMobsClient::web);
        MobFxStyles.hazard(TisselaineEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, LAINE, SilenceMobs.LAINE));
        MobFxStyles.hazard(TaciturneEntity.STYLE_TAILLE, SilenceMobsClient::arc);
        MobFxStyles.hazard(TaciturneEntity.STYLE_TRAIT, SilenceMobsClient::trail);
        MobFxStyles.hazard(TaciturneEntity.STYLE_BAILLON, (s, ps, out, cam) -> surge(s, ps, out, cam, ARDOISE, SilenceMobs.BLANC));
        MobFxStyles.hazard(TaciturneEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ARDOISE, SilenceMobs.AME));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(EcouteurModel.LAYER, EcouteurModel::createBodyLayer);
        event.registerLayerDefinition(ChuchoteurModel.LAYER, ChuchoteurModel::createBodyLayer);
        event.registerLayerDefinition(AmeporteurModel.LAYER, AmeporteurModel::createBodyLayer);
        event.registerLayerDefinition(TisselaineModel.LAYER, TisselaineModel::createBodyLayer);
        event.registerLayerDefinition(TaciturneModel.LAYER, TaciturneModel::createBodyLayer);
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


    /** Charge : etincelles le long de la trajectoire. */
    private static void trail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 233L);
            for (int i = 0; i < 36; i++) {
                float z = s.radius * i / 36.0F, t = s.age - 10.0F * i / 36.0F;
                if (t < 0 || t > 9) continue;
                float x = (rnd.nextFloat() - 0.5F) * 0.8F;
                FxDraw.billboard(b, p, cam, d[0] * z - d[1] * x, 0.15F + 0.05F * t + rnd.nextFloat() * 0.3F, d[1] * z + d[0] * x, 0.18F + 0.03F * t, 0,
                        FxDraw.col(i % 3 == 0 ? SilenceMobs.BLANC : SilenceMobs.AME, 0.8F * (1 - t / 9.0F)));
            }
        });
    }

    /** Cercle qui annonce le point de chute. */
    private static void mark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.life), 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(SilenceMobs.AME, 0.9F));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, s.age * 0.1F, FxDraw.col(SilenceMobs.BLANC, 0.8F));
        });
    }

    /** Colonne d'ame : trait brise qui tombe du ciel (rebrise a chaque tick), eclat et etincelles au sol. */
    private static void bolt(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = Mth.clamp(1 - t / 12.0F, 0, 1);
        // coeur opaque (visible aussi contre un ciel clair), puis halo
        out.submitCustomGeometry(ps, FxDraw.translucent(TRAIT), (p, b) -> {
            Random rnd = new Random(s.seed * 97L + (long) t);
            float x = 0, z = 0;
            for (int k = 0; k < 9; k++) {
                float nx = (rnd.nextFloat() - 0.5F) * 0.9F, nz = (rnd.nextFloat() - 0.5F) * 0.9F;
                if (k == 8) { nx = 0; nz = 0; }
                for (int i = 0; i < 8; i++) {
                    float v = i / 8.0F;
                    FxDraw.billboard(b, p, cam, Mth.lerp(v, x, nx), k * 0.8F + v * 0.8F, Mth.lerp(v, z, nz), 0.11F, 0, FxDraw.colA(0xFFFFFF, f));
                }
                x = nx;
                z = nz;
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 97L + (long) t);
            float x = 0, z = 0;
            for (int k = 0; k < 9; k++) {
                float y0 = k * 0.8F, nx = (rnd.nextFloat() - 0.5F) * 0.9F, nz = (rnd.nextFloat() - 0.5F) * 0.9F;
                if (k == 8) { nx = 0; nz = 0; }
                for (int i = 0; i < 6; i++) {
                    float v = i / 6.0F, px = Mth.lerp(v, x, nx), pz = Mth.lerp(v, z, nz), y = y0 + v * 0.8F;
                    FxDraw.billboard(b, p, cam, px, y, pz, 0.26F, 0, FxDraw.col(SilenceMobs.AME, 0.55F * f));
                    FxDraw.billboard(b, p, cam, px, y, pz, 0.1F, 0, FxDraw.col(0xFFFFFF, f));
                }
                x = nx;
                z = nz;
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * Mth.clamp(0.4F + t / 6.0F, 0, 1), s.seed, FxDraw.col(0xFFFFFF, f)));
    }

    /** Annonce au sol : sceau qui se charge. */
    private static void seal(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.delay), 0, 1), f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, s.age * 0.12F, FxDraw.colA(0xFFFFFF, (0.45F + 0.45F * u) * f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, 0, FxDraw.col(SilenceMobs.BLANC, 0.8F * f)));
    }

    /** Onde portee par un grand sceau et des arcs qui jaillissent du front. */
    private static void surge(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier debris, int color) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.delay), 0, 1), f = fade(s, 9.0F), r = 0.8F + (s.radius - 0.8F) * u;
        out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, s.age * 0.2F, FxDraw.colA(0xFFFFFF, 0.6F * f)));
        ring(s, ps, out, cam, color, debris);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 53L + (long) s.age);
            for (int k = 0; k < 10; k++) {
                float a = k * Mth.TWO_PI / 10.0F + rnd.nextFloat() * 0.3F;
                for (int i = 0; i < 7; i++) {
                    float j = (rnd.nextFloat() - 0.5F) * 0.35F;
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * r + j, 0.1F + i * 0.22F, Mth.sin(a) * r - j, 0.09F, 0, FxDraw.col(i % 2 == 0 ? 0xFFFFFF : color, f));
                }
            }
        });
    }

    /** Echo : anneaux sonores dresses qui filent le long de la ligne. */
    private static void echo(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            int n = Math.max(1, (int) (s.radius / 1.1F));
            for (int i = 0; i < n; i++) {
                float t = s.age - s.delay - i;
                if (t < 0 || t > 7) continue;
                float z = 1.2F + i * 1.1F, f = 1 - t / 7.0F;
                FxDraw.billboard(b, p, cam, d[0] * z, 1.1F, d[1] * z, 0.5F + 0.14F * t, 0, FxDraw.col(SilenceMobs.AME, f));
                FxDraw.billboard(b, p, cam, d[0] * z, 1.1F, d[1] * z, 0.3F + 0.08F * t, 0, FxDraw.col(SilenceMobs.BLANC, 0.7F * f));
                FxDraw.ground(b, p, d[0] * z, 0.06F, d[1] * z, 0.5F + 0.1F * t, 0, FxDraw.col(SilenceMobs.AME, 0.8F * f));
            }
        });
    }

    /** Suaire : brume basse qui tourne et ames qui en montent. */
    private static void mist(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), r = s.radius * Mth.clamp(0.3F + t / 12.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.05F, FxDraw.col(SilenceMobs.AME, 0.8F * f)));
        out.submitCustomGeometry(ps, FxDraw.translucent(BRUME), (p, b) -> {
            Random rnd = new Random(s.seed * 67L);
            for (int i = 0; i < 28; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.03F, d = r * Mth.sqrt(rnd.nextFloat());
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 0.25F + 0.4F * rnd.nextFloat(), Mth.sin(a) * d, 0.55F, 0, FxDraw.colA(0xFFFFFF, 0.55F * f));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 71L);
            for (int i = 0; i < 30; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), u = (t * 0.03F + rnd.nextFloat()) % 1.0F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 2.0F * u, Mth.sin(a) * d, 0.09F, 0, FxDraw.col(SilenceMobs.AME, f * (1 - u)));
            }
        });
    }

    /** Toile : grande toile au sol et fils qui luisent. */
    private static void web(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float f = fade(s, 14.0F), r = s.radius * Mth.clamp(s.age / 12.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(TOILE), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, 0.95F * f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.05F, 0, FxDraw.col(SilenceMobs.LAINE, 0.5F * f)));
    }

    /** Taille : croissant de lueurs qui balaie de droite a gauche. */
    private static void arc(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = Mth.clamp(1 - t / 12.0F, 0, 1);
        float base = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 40; i++) {
                float v = i / 39.0F;
                if (v > t / 5.0F) continue;
                float a = base + 1.4F - 2.8F * v, x = -Mth.sin(a) * s.radius * 0.9F, z = Mth.cos(a) * s.radius * 0.9F;
                float cx = Mth.sin(base) * 1.8F, cz = -Mth.cos(base) * 1.8F;
                FxDraw.billboard(b, p, cam, cx + x, 0.25F * Mth.sin(v * 3.14F), cz + z, 0.1F + 0.22F * Mth.sin(v * 3.14F), 0, FxDraw.col(i % 3 == 0 ? 0xFFFFFF : SilenceMobs.AME, f));
            }
        });
    }
}
