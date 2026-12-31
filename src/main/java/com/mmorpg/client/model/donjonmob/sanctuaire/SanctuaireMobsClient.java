package com.mmorpg.client.model.donjonmob.sanctuaire;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.sanctuaire.GivrelameAnims;
import com.mmorpg.entity.donjonmob.sanctuaire.GivrelameEntity;
import com.mmorpg.entity.donjonmob.sanctuaire.AurorineAnims;
import com.mmorpg.entity.donjonmob.sanctuaire.AurorineEntity;
import com.mmorpg.entity.donjonmob.sanctuaire.VitraillineAnims;
import com.mmorpg.entity.donjonmob.sanctuaire.VitraillineEntity;
import com.mmorpg.entity.donjonmob.sanctuaire.CryolitheAnims;
import com.mmorpg.entity.donjonmob.sanctuaire.CryolitheEntity;
import com.mmorpg.entity.donjonmob.sanctuaire.GlasonneurAnims;
import com.mmorpg.entity.donjonmob.sanctuaire.GlasonneurEntity;
import com.mmorpg.entity.donjonmob.sanctuaire.SanctuaireMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Sanctuaire Glace : rendus, couches de modele et peintres des tirs et des zones. */
public final class SanctuaireMobsClient {
    private static final Identifier GIVRE = tex("givre"), ROSACE = tex("rosace"), GLACON = tex("glacon"), TESSON = tex("tesson"), GLACE = tex("glace"),
            NEIGE = tex("neige"), VERRE = tex("verre"), AURORE_T = tex("aurore"), METAL = tex("metal");

    private SanctuaireMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/sanctuaire_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(SanctuaireMobs.GIVRELAME.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GivrelameModel.LAYER), GivrelameModel.animations(), GivrelameAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.25F),
                "givrelame", GivrelameAnims.COUNT, 0.6F, GivrelameEntity.RENDER_SCALE));
        event.registerEntityRenderer(SanctuaireMobs.AURORINE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(AurorineModel.LAYER), AurorineModel.animations(), AurorineAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.1F),
                "aurorine", AurorineAnims.COUNT, 0.4F, AurorineEntity.RENDER_SCALE));
        event.registerEntityRenderer(SanctuaireMobs.VITRAILLINE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(VitraillineModel.LAYER), VitraillineModel.animations(), VitraillineAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "vitrailline", VitraillineAnims.COUNT, 0.6F, VitraillineEntity.RENDER_SCALE));
        event.registerEntityRenderer(SanctuaireMobs.CRYOLITHE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CryolitheModel.LAYER), CryolitheModel.animations(), CryolitheAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "cryolithe", CryolitheAnims.COUNT, 0.9F, CryolitheEntity.RENDER_SCALE));
        event.registerEntityRenderer(SanctuaireMobs.GLASONNEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GlasonneurModel.LAYER), GlasonneurModel.animations(), GlasonneurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "glasonneur", GlasonneurAnims.COUNT, 0.8F, GlasonneurEntity.RENDER_SCALE));

        MobFxStyles.hazard(GivrelameEntity.STYLE_TAILLE, SanctuaireMobsClient::claws);
        MobFxStyles.hazard(GivrelameEntity.STYLE_TRAIT, SanctuaireMobsClient::trail);
        MobFxStyles.hazard(GivrelameEntity.STYLE_CROCS, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(GivrelameEntity.STYLE_PIC, SanctuaireMobsClient::spike);
        MobFxStyles.hazard(GivrelameEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.BLANC));
        MobFxStyles.hazard(GivrelameEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, GLACE, SanctuaireMobs.GIVRE));
        MobFxStyles.shot(AurorineEntity.STYLE_LUEUR, (s, ps, out, cam) -> orb(s, ps, out, cam, null, SanctuaireMobs.AURORE, 0.45F));
        MobFxStyles.hazard(AurorineEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.AURORE));
        MobFxStyles.hazard(AurorineEntity.STYLE_COLONNE, (s, ps, out, cam) -> fall(s, ps, out, cam, GIVRE, null, AURORE_T, SanctuaireMobs.AURORE));
        MobFxStyles.hazard(AurorineEntity.STYLE_VOILE, (s, ps, out, cam) -> ring(s, ps, out, cam, SanctuaireMobs.AURORE, AURORE_T));
        MobFxStyles.hazard(AurorineEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, AURORE_T, SanctuaireMobs.AURORE));
        MobFxStyles.shot(VitraillineEntity.STYLE_ECLATS, (s, ps, out, cam) -> orb(s, ps, out, cam, TESSON, SanctuaireMobs.ROSE, 0.55F));
        MobFxStyles.hazard(VitraillineEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.ROSE));
        MobFxStyles.hazard(VitraillineEntity.STYLE_ROSACE, (s, ps, out, cam) -> fall(s, ps, out, cam, ROSACE, TESSON, VERRE, SanctuaireMobs.AMBRE));
        MobFxStyles.hazard(VitraillineEntity.STYLE_TOURNOI, (s, ps, out, cam) -> sweep(s, ps, out, cam, SanctuaireMobs.ROSE));
        MobFxStyles.hazard(VitraillineEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, VERRE, SanctuaireMobs.ROSE));
        MobFxStyles.hazard(CryolitheEntity.STYLE_CROCS, SanctuaireMobsClient::claws);
        MobFxStyles.shot(CryolitheEntity.STYLE_JET, (s, ps, out, cam) -> orb(s, ps, out, cam, GLACON, SanctuaireMobs.GIVRE, 0.7F));
        MobFxStyles.hazard(CryolitheEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(CryolitheEntity.STYLE_FLAQUE, SanctuaireMobsClient::frost);
        MobFxStyles.hazard(CryolitheEntity.STYLE_CIBLE, SanctuaireMobsClient::mark);
        MobFxStyles.hazard(CryolitheEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, GLACE, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(CryolitheEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, NEIGE, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(GlasonneurEntity.STYLE_BATTANT, (s, ps, out, cam) -> slam(s, ps, out, cam, METAL, SanctuaireMobs.BLANC));
        MobFxStyles.hazard(GlasonneurEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, SanctuaireMobs.GIVRE, NEIGE));
        MobFxStyles.hazard(GlasonneurEntity.STYLE_CARILLON, (s, ps, out, cam) -> fall(s, ps, out, cam, GIVRE, GLACON, GLACE, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(GlasonneurEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, SanctuaireMobs.GIVRE));
        MobFxStyles.hazard(GlasonneurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, METAL, SanctuaireMobs.AZUR));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(GivrelameModel.LAYER, GivrelameModel::createBodyLayer);
        event.registerLayerDefinition(AurorineModel.LAYER, AurorineModel::createBodyLayer);
        event.registerLayerDefinition(VitraillineModel.LAYER, VitraillineModel::createBodyLayer);
        event.registerLayerDefinition(CryolitheModel.LAYER, CryolitheModel::createBodyLayer);
        event.registerLayerDefinition(GlasonneurModel.LAYER, GlasonneurModel::createBodyLayer);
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
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : SanctuaireMobs.GIVRE, f));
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
                        FxDraw.col(i % 3 == 0 ? SanctuaireMobs.BLANC : SanctuaireMobs.GIVRE, 0.8F * (1 - t / 9.0F)));
            }
        });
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

    /** Flaque gelee : etoile de givre et brume qui monte. */
    private static void frost(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), r = s.radius * Mth.clamp(0.3F + t / 9.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(GIVRE), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), u = ((t * 0.03F + rnd.nextFloat()) % 1.0F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 0.1F + 0.9F * u, Mth.sin(a) * d, 0.1F, 0, FxDraw.col(SanctuaireMobs.GIVRE, 0.6F * f * (1 - u)));
            }
        });
    }

    /** Pic de glace : bouquet d'aiguilles qui jaillit puis fond. */
    private static void spike(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 8.0F), h = Mth.clamp(t / 3.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(GLACON), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 6; i++) {
                float x = (rnd.nextFloat() - 0.5F) * 0.8F, z = (rnd.nextFloat() - 0.5F) * 0.8F, size = (i == 0 ? 0.6F : 0.34F) * h;
                FxDraw.billboard(b, p, cam, x, size * 0.8F, z, size, -0.785F + (rnd.nextFloat() - 0.5F) * 0.5F, FxDraw.col(SanctuaireMobs.AZUR, f));
            }
        });
        pop(s, ps, out, cam, SanctuaireMobs.GIVRE);
    }

    /** Annonce au sol puis chute (sprite) et eclatement ; sigil : sceau dessine au sol. */
    private static void fall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier sigil, Identifier sprite,
                             Identifier debris, int color) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), after = t - s.delay, f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(sigil), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * (0.4F + 0.6F * u), t * 0.05F, FxDraw.colA(0xFFFFFF, after < 0 ? 0.85F : 0.85F * f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius, 0, FxDraw.col(color, 0.9F * f)));
        if (sprite != null && after < 0 && after > -7) {
            out.submitCustomGeometry(ps, FxDraw.translucent(sprite), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0.6F - after * 0.8F, 0, 0.9F, 2.356F, 0xFFFFFFFF));
        }
        if (after < 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float k = Mth.clamp(1 - after / 10.0F, 0, 1);
            for (int i = 0; i < 16; i++) FxDraw.billboard(b, p, cam, 0, i * 0.4F, 0, s.radius * 0.45F * k, 0, FxDraw.col(color, 0.55F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(debris), (p, b) -> {
            Random rnd = new Random(s.seed * 167L);
            for (int i = 0; i < 24; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.08F + 0.12F * rnd.nextFloat(), vy = 0.14F + 0.22F * rnd.nextFloat();
                float y = vy * after - 0.026F * after * after, r = 0.3F + sp * Math.min(after, vy / 0.026F), c = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, Math.max(0.08F, y), Mth.sin(a) * r, 0.18F, y > 0 ? after * 0.4F + i : i,
                        c, 0, c + 0.25F, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    /** Cercle qui annonce le point de chute. */
    private static void mark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.life), 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(SanctuaireMobs.AZUR, 0.9F));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, s.age * 0.1F, FxDraw.col(SanctuaireMobs.BLANC, 0.8F));
        });
    }
}
