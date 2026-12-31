package com.mmorpg.client.model.donjonmob.tempetes;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.tempetes.FoudrelinAnims;
import com.mmorpg.entity.donjonmob.tempetes.FoudrelinEntity;
import com.mmorpg.entity.donjonmob.tempetes.CumulonAnims;
import com.mmorpg.entity.donjonmob.tempetes.CumulonEntity;
import com.mmorpg.entity.donjonmob.tempetes.TonnerrolitheAnims;
import com.mmorpg.entity.donjonmob.tempetes.TonnerrolitheEntity;
import com.mmorpg.entity.donjonmob.tempetes.GriffoudreAnims;
import com.mmorpg.entity.donjonmob.tempetes.GriffoudreEntity;
import com.mmorpg.entity.donjonmob.tempetes.TempestaireAnims;
import com.mmorpg.entity.donjonmob.tempetes.TempestaireEntity;
import com.mmorpg.entity.donjonmob.tempetes.TempetesMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Temple des Tempetes : rendus, couches de modele et peintres des tirs et des zones. */
public final class TempetesMobsClient {
    private static final Identifier NUAGE = tex("nuage"), ECL = tex("eclair"), ORBE = tex("orbe"), PLUME = tex("plume_foudre"), SCEAU = tex("sceau"),
            MARBRE = tex("marbre"), ETOFFE = tex("etoffe"), OR = tex("or"), GOUTTE = tex("goutte"), PEAU = tex("peau"), TRAIT = tex("trait");

    private TempetesMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/tempetes_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(TempetesMobs.FOUDRELIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FoudrelinModel.LAYER), FoudrelinModel.animations(), FoudrelinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.25F),
                "foudrelin", FoudrelinAnims.COUNT, 0.4F, FoudrelinEntity.RENDER_SCALE));
        event.registerEntityRenderer(TempetesMobs.CUMULON.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CumulonModel.LAYER), CumulonModel.animations(), CumulonAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.1F),
                "cumulon", CumulonAnims.COUNT, 0.6F, CumulonEntity.RENDER_SCALE));
        event.registerEntityRenderer(TempetesMobs.TONNERROLITHE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TonnerrolitheModel.LAYER), TonnerrolitheModel.animations(), TonnerrolitheAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "tonnerrolithe", TonnerrolitheAnims.COUNT, 1.0F, TonnerrolitheEntity.RENDER_SCALE));
        event.registerEntityRenderer(TempetesMobs.GRIFFOUDRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GriffoudreModel.LAYER), GriffoudreModel.animations(), GriffoudreAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "tete", 0.1F),
                "griffoudre", GriffoudreAnims.COUNT, 0.7F, GriffoudreEntity.RENDER_SCALE));
        event.registerEntityRenderer(TempetesMobs.TEMPESTAIRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TempestaireModel.LAYER), TempestaireModel.animations(), TempestaireAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "tempestaire", TempestaireAnims.COUNT, 0.6F, TempestaireEntity.RENDER_SCALE));

        MobFxStyles.hazard(FoudrelinEntity.STYLE_GRIFFES, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.ECLAIR));
        MobFxStyles.shot(FoudrelinEntity.STYLE_TRAIT, (s, ps, out, cam) -> orb(s, ps, out, cam, ECL, TempetesMobs.ECLAIR, 0.55F));
        MobFxStyles.hazard(FoudrelinEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.BLANC));
        MobFxStyles.hazard(FoudrelinEntity.STYLE_BOND, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.AZUR));
        MobFxStyles.hazard(FoudrelinEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PEAU, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(CumulonEntity.STYLE_PLUIE, TempetesMobsClient::rain);
        MobFxStyles.hazard(CumulonEntity.STYLE_FOUDRE, TempetesMobsClient::seal);
        MobFxStyles.hazard(CumulonEntity.STYLE_ARC, TempetesMobsClient::bolt);
        MobFxStyles.hazard(CumulonEntity.STYLE_RAFALE, (s, ps, out, cam) -> ring(s, ps, out, cam, TempetesMobs.BLANC, GOUTTE));
        MobFxStyles.hazard(CumulonEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(CumulonEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GOUTTE, TempetesMobs.NUAGE));
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_POING, (s, ps, out, cam) -> slam(s, ps, out, cam, MARBRE, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_CIBLE, TempetesMobsClient::seal);
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_ARC, TempetesMobsClient::bolt);
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_DECHARGE, (s, ps, out, cam) -> surge(s, ps, out, cam, MARBRE, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(TonnerrolitheEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, MARBRE, TempetesMobs.ECLAIR));
        MobFxStyles.shot(GriffoudreEntity.STYLE_PLUME, (s, ps, out, cam) -> orb(s, ps, out, cam, PLUME, TempetesMobs.ECLAIR, 0.6F));
        MobFxStyles.hazard(GriffoudreEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.BLANC));
        MobFxStyles.hazard(GriffoudreEntity.STYLE_TRAIT, TempetesMobsClient::trail);
        MobFxStyles.hazard(GriffoudreEntity.STYLE_TORNADE, TempetesMobsClient::tornado);
        MobFxStyles.hazard(GriffoudreEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, MARBRE, TempetesMobs.BLANC));
        MobFxStyles.shot(TempestaireEntity.STYLE_ORBE, (s, ps, out, cam) -> orb(s, ps, out, cam, ORBE, TempetesMobs.AZUR, 0.65F));
        MobFxStyles.hazard(TempestaireEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, TempetesMobs.ECLAIR));
        MobFxStyles.hazard(TempestaireEntity.STYLE_CIBLE, TempetesMobsClient::seal);
        MobFxStyles.hazard(TempestaireEntity.STYLE_ARC, TempetesMobsClient::bolt);
        MobFxStyles.hazard(TempestaireEntity.STYLE_TEMPETE, (s, ps, out, cam) -> surge(s, ps, out, cam, ETOFFE, TempetesMobs.OR));
        MobFxStyles.hazard(TempestaireEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, OR, TempetesMobs.OR));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(FoudrelinModel.LAYER, FoudrelinModel::createBodyLayer);
        event.registerLayerDefinition(CumulonModel.LAYER, CumulonModel::createBodyLayer);
        event.registerLayerDefinition(TonnerrolitheModel.LAYER, TonnerrolitheModel::createBodyLayer);
        event.registerLayerDefinition(GriffoudreModel.LAYER, GriffoudreModel::createBodyLayer);
        event.registerLayerDefinition(TempestaireModel.LAYER, TempestaireModel::createBodyLayer);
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
                        FxDraw.col(i % 3 == 0 ? TempetesMobs.BLANC : TempetesMobs.ECLAIR, 0.8F * (1 - t / 9.0F)));
            }
        });
    }

    /** Cercle qui annonce le point de chute. */
    private static void mark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.life), 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(TempetesMobs.ECLAIR, 0.9F));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, s.age * 0.1F, FxDraw.col(TempetesMobs.BLANC, 0.8F));
        });
    }

    /** Foudre : trait brise qui tombe du ciel (rebrise a chaque tick), eclat et etincelles au sol. */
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
                    FxDraw.billboard(b, p, cam, px, y, pz, 0.26F, 0, FxDraw.col(TempetesMobs.ECLAIR, 0.55F * f));
                    FxDraw.billboard(b, p, cam, px, y, pz, 0.1F, 0, FxDraw.col(0xFFFFFF, f));
                }
                x = nx;
                z = nz;
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * Mth.clamp(0.4F + t / 6.0F, 0, 1), s.seed, FxDraw.col(0xFFFFFF, f)));
    }

    /** Annonce au sol : sceau de foudre qui se charge. */
    private static void seal(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.delay), 0, 1), f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(SCEAU), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, s.age * 0.12F, FxDraw.colA(0xFFFFFF, (0.45F + 0.45F * u) * f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, 0, FxDraw.col(TempetesMobs.BLANC, 0.8F * f)));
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

    /** Averse : nuee de nuages au-dessus de la zone, gouttes qui tombent et ronds dans l'eau. */
    private static void rain(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), r = s.radius * Mth.clamp(0.3F + t / 12.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r, 0, FxDraw.col(TempetesMobs.AZUR, 0.8F * f));
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), u = (t * 0.07F + rnd.nextFloat()) % 1.0F;
                FxDraw.ground(b, p, Mth.cos(a) * d, 0.06F, Mth.sin(a) * d, 0.15F + 0.4F * u, 0, FxDraw.col(TempetesMobs.ECLAIR, 0.7F * f * (1 - u)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(NUAGE), (p, b) -> {
            Random rnd = new Random(s.seed * 67L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat());
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 3.4F + 0.15F * Mth.sin(t * 0.1F + i), Mth.sin(a) * d, 0.55F, 0, FxDraw.colA(0xFFFFFF, 0.6F * f));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 71L);
            for (int i = 0; i < 70; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), u = (t * 0.09F + rnd.nextFloat()) % 1.0F;
                for (int k = 0; k < 3; k++)
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 3.1F * (1 - u) + k * 0.11F, Mth.sin(a) * d, 0.05F, 0, FxDraw.col(TempetesMobs.ECLAIR, f * (1 - 0.25F * k)));
            }
        });
    }

    /** Trombe : spirale de nuages qui s'evase, anneau et arcs au sol. */
    private static void tornado(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), grow = Mth.clamp(t / 10.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius, t * 0.3F, FxDraw.col(TempetesMobs.ECLAIR, 0.8F * f)));
        out.submitCustomGeometry(ps, FxDraw.translucent(NUAGE), (p, b) -> {
            for (int i = 0; i < 48; i++) {
                float v = i / 48.0F, a = t * 0.45F + i * 1.1F, d = (0.1F + v * v * s.radius * 0.6F) * grow;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 0.15F + v * 4.2F * grow, Mth.sin(a) * d, 0.14F + 0.34F * v, 0, FxDraw.colA(0xFFFFFF, 0.9F * f));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 24; i++) {
                float v = (i / 24.0F + t * 0.03F) % 1.0F, a = -t * 0.6F + i * 2.4F, d = (0.3F + v * s.radius * 0.9F) * grow;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 0.2F + v * 3.0F * grow, Mth.sin(a) * d, 0.11F, 0, FxDraw.col(i % 3 == 0 ? 0xFFFFFF : TempetesMobs.ECLAIR, f));
            }
        });
    }
}
