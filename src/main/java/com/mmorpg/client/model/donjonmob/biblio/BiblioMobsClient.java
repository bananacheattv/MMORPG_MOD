package com.mmorpg.client.model.donjonmob.biblio;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.biblio.GrimoirinAnims;
import com.mmorpg.entity.donjonmob.biblio.GrimoirinEntity;
import com.mmorpg.entity.donjonmob.biblio.EncrelinAnims;
import com.mmorpg.entity.donjonmob.biblio.EncrelinEntity;
import com.mmorpg.entity.donjonmob.biblio.RelieurAnims;
import com.mmorpg.entity.donjonmob.biblio.RelieurEntity;
import com.mmorpg.entity.donjonmob.biblio.PlumacierAnims;
import com.mmorpg.entity.donjonmob.biblio.PlumacierEntity;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.biblio.AstrolabeAnims;
import com.mmorpg.entity.donjonmob.biblio.AstrolabeEntity;
import com.mmorpg.entity.donjonmob.biblio.BiblioMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Bibliotheque Arcanique : rendus, couches de modele et peintres des tirs et des zones. */
public final class BiblioMobsClient {
    private static final Identifier PAGE = tex("page"), RUNE = tex("rune"), ENCRE = tex("encre"), GOUTTE = tex("goutte"), PLUME_T = tex("plume"),
            ETOILE = tex("etoile"), TOME = tex("tome"), PAPIER = tex("papier"), CUIR = tex("cuir"), TACHE = tex("tache"), LAITON = tex("laiton");

    private BiblioMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/biblio_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(BiblioMobs.GRIMOIRIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GrimoirinModel.LAYER), GrimoirinModel.animations(), GrimoirinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.2F),
                "grimoirin", GrimoirinAnims.COUNT, 0.5F, GrimoirinEntity.RENDER_SCALE));
        event.registerEntityRenderer(BiblioMobs.ENCRELIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(EncrelinModel.LAYER), EncrelinModel.animations(), EncrelinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "encrelin", EncrelinAnims.COUNT, 0.7F, EncrelinEntity.RENDER_SCALE));
        event.registerEntityRenderer(BiblioMobs.RELIEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RelieurModel.LAYER), RelieurModel.animations(), RelieurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "relieur", RelieurAnims.COUNT, 1.2F, RelieurEntity.RENDER_SCALE));
        event.registerEntityRenderer(BiblioMobs.PLUMACIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(PlumacierModel.LAYER), PlumacierModel.animations(), PlumacierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "plumacier", PlumacierAnims.COUNT, 0.4F, PlumacierEntity.RENDER_SCALE));
        event.registerEntityRenderer(BiblioMobs.ASTROLABE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(AstrolabeModel.LAYER), AstrolabeModel.animations(), AstrolabeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.1F),
                "astrolabe", AstrolabeAnims.COUNT, 0.6F, AstrolabeEntity.RENDER_SCALE));

        MobFxStyles.hazard(GrimoirinEntity.STYLE_CLAQUE, BiblioMobsClient::claws);
        MobFxStyles.shot(GrimoirinEntity.STYLE_PAGE, (s, ps, out, cam) -> orb(s, ps, out, cam, PAGE, BiblioMobs.ARCANE, 0.45F));
        MobFxStyles.hazard(GrimoirinEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, BiblioMobs.PARCH));
        MobFxStyles.hazard(GrimoirinEntity.STYLE_RUNE, BiblioMobsClient::sigil);
        MobFxStyles.hazard(GrimoirinEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PAPIER, BiblioMobs.PARCH));
        MobFxStyles.hazard(EncrelinEntity.STYLE_GIFLE, BiblioMobsClient::claws);
        MobFxStyles.shot(EncrelinEntity.STYLE_GOUTTE, (s, ps, out, cam) -> orb(s, ps, out, cam, GOUTTE, BiblioMobs.ENCRE, 0.6F));
        MobFxStyles.hazard(EncrelinEntity.STYLE_ECLAT, (s, ps, out, cam) -> slam(s, ps, out, cam, TACHE, BiblioMobs.ENCRE));
        MobFxStyles.hazard(EncrelinEntity.STYLE_FLAQUE, BiblioMobsClient::pool);
        MobFxStyles.hazard(EncrelinEntity.STYLE_ONDE, (s, ps, out, cam) -> ring(s, ps, out, cam, BiblioMobs.BLEU, GOUTTE));
        MobFxStyles.hazard(EncrelinEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, TACHE, BiblioMobs.ENCRE));
        MobFxStyles.hazard(RelieurEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, CUIR, BiblioMobs.ARCANE));
        MobFxStyles.shot(RelieurEntity.STYLE_TOME, (s, ps, out, cam) -> orb(s, ps, out, cam, TOME, BiblioMobs.OR, 0.9F));
        MobFxStyles.hazard(RelieurEntity.STYLE_ECLAT, (s, ps, out, cam) -> slam(s, ps, out, cam, PAPIER, BiblioMobs.PARCH));
        MobFxStyles.hazard(RelieurEntity.STYLE_RAYON, BiblioMobsClient::shelves);
        MobFxStyles.hazard(RelieurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, CUIR, BiblioMobs.ARCANE));
        MobFxStyles.hazard(PlumacierEntity.STYLE_ESTOC, (s, ps, out, cam) -> pop(s, ps, out, cam, BiblioMobs.ARCANE));
        MobFxStyles.shot(PlumacierEntity.STYLE_PENNE, (s, ps, out, cam) -> orb(s, ps, out, cam, PLUME_T, BiblioMobs.PLUME, 0.45F));
        MobFxStyles.hazard(PlumacierEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, BiblioMobs.PLUME));
        MobFxStyles.hazard(PlumacierEntity.STYLE_TRAIT, BiblioMobsClient::trail);
        MobFxStyles.hazard(PlumacierEntity.STYLE_COURONNE, (s, ps, out, cam) -> pop(s, ps, out, cam, BiblioMobs.PLUME));
        MobFxStyles.hazard(PlumacierEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PAPIER, BiblioMobs.PLUME));
        MobFxStyles.hazard(AstrolabeEntity.STYLE_ORBITE, BiblioMobsClient::orbits);
        MobFxStyles.shot(AstrolabeEntity.STYLE_COMETE, (s, ps, out, cam) -> orb(s, ps, out, cam, ETOILE, BiblioMobs.OR, 0.6F));
        MobFxStyles.hazard(AstrolabeEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, BiblioMobs.OR));
        MobFxStyles.hazard(AstrolabeEntity.STYLE_COLONNE, BiblioMobsClient::bolt);
        MobFxStyles.hazard(AstrolabeEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, LAITON, BiblioMobs.OR));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(GrimoirinModel.LAYER, GrimoirinModel::createBodyLayer);
        event.registerLayerDefinition(EncrelinModel.LAYER, EncrelinModel::createBodyLayer);
        event.registerLayerDefinition(RelieurModel.LAYER, RelieurModel::createBodyLayer);
        event.registerLayerDefinition(PlumacierModel.LAYER, PlumacierModel::createBodyLayer);
        event.registerLayerDefinition(AstrolabeModel.LAYER, AstrolabeModel::createBodyLayer);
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
        out.submitCustomGeometry(ps, FxDraw.translucent(ENCRE), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, r, s.seed, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float u = ((t + k * 8) % 24) / 24.0F;
                FxDraw.ground(b, p, 0, 0.05F + 0.01F * k, 0, r * u, 0, FxDraw.col(BiblioMobs.BLEU, f * (1 - u)));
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
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : BiblioMobs.BLEU, f));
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
                        FxDraw.col(i % 3 == 0 ? BiblioMobs.ARCANE : BiblioMobs.BLEU, 0.8F * (1 - t / 9.0F)));
            }
        });
    }

    /** Foudre : cercle d'annonce, puis un eclair brise tombe du plafond. */
    private static void bolt(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), after = t - s.delay;
        if (after < 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(BiblioMobs.ENCRE, 0.9F));
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, t * 0.1F, FxDraw.col(BiblioMobs.ARCANE, 0.8F));
            });
            return;
        }
        float f = Mth.clamp(1 - after / 10.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 251L + (int) after / 2);
            float x = 0, z = 0;
            for (int i = 0; i < 40; i++) {
                if (i % 5 == 0) {
                    x = (rnd.nextFloat() - 0.5F) * 0.9F;
                    z = (rnd.nextFloat() - 0.5F) * 0.9F;
                }
                float k = (i % 5) / 5.0F, px = x * k, pz = z * k, y = i * 0.16F;
                FxDraw.billboard(b, p, cam, px, y, pz, 0.22F, 0, FxDraw.col(0xFFFFFF, f));
                FxDraw.billboard(b, p, cam, px, y, pz, 0.45F, 0, FxDraw.col(BiblioMobs.BLEU, 0.6F * f));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, s.radius * (1.0F + after * 0.08F), s.seed, FxDraw.col(BiblioMobs.ARCANE, f)));
    }

    /** Rune : le sceau se trace au sol, puis une colonne de lettres en jaillit. */
    private static void sigil(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), after = t - s.delay, f = fade(s, 10.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(RUNE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.35F + 0.65F * u), t * 0.08F, FxDraw.col(0xFFFFFF, f));
            FxDraw.ground(b, p, 0, 0.09F, 0, s.radius * 0.6F * u, -t * 0.14F, FxDraw.col(BiblioMobs.ARCANE, f));
        });
        if (after < 0) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(PAPIER), (p, b) -> {
            Random rnd = new Random(s.seed * 263L);
            for (int i = 0; i < 44; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + after * 0.2F, r = s.radius * 0.8F * rnd.nextFloat(), y = after * (0.12F + 0.2F * rnd.nextFloat()), c = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, 0.1F + y, Mth.sin(a) * r, 0.17F, after * 0.3F + i, c, 0, c + 0.25F, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 10; i++)
                FxDraw.billboard(b, p, cam, 0, 0.2F + i * 0.35F, 0, s.radius * 0.55F * (1 - i / 12.0F), 0, FxDraw.col(BiblioMobs.BLEU, Mth.clamp(1 - after / 12.0F, 0, 1)));
        });
    }

    /** Rayonnages : des tomes geants surgissent l'un apres l'autre le long de la ligne. */
    private static void shelves(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        float front = Math.min(s.radius, Math.max(0.0F, s.age - s.delay) * (float) MobHazard.LINE_STEP), f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(TOME), (p, b) -> {
            Random rnd = new Random(s.seed * 269L);
            for (float z = 1.2F; z <= front; z += 0.8F) {
                float t = s.age - s.delay - z / (float) MobHazard.LINE_STEP, h = Mth.clamp(t / 3.0F, 0, 1) * Mth.clamp((14 - t) / 5.0F, 0, 1);
                for (int i = 0; i < 4; i++) {
                    float x = (rnd.nextFloat() - 0.5F) * 1.4F, y = (0.3F + 0.45F * i) * h, rot = (rnd.nextFloat() - 0.5F) * 0.8F;
                    if (h > 0.05F) FxDraw.billboard(b, p, cam, d[0] * z - d[1] * x, y, d[1] * z + d[0] * x, 0.34F, rot, FxDraw.colA(0xFFFFFF, f));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (float z = 1.2F; z <= front; z += 0.6F) FxDraw.billboard(b, p, cam, d[0] * z, 0.2F, d[1] * z, 0.5F, 0, FxDraw.col(BiblioMobs.ARCANE, 0.45F * f));
        });
    }

    /** Balayage des anneaux : trois orbites inclinees qui s'elargissent. */
    private static void orbits(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / 8.0F, 0, 1), f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float r = s.radius * u * (1.0F - 0.18F * k), tilt = (k - 1) * 0.3F;
                for (int i = 0; i < 48; i++) {
                    float a = i / 48.0F * Mth.TWO_PI + t * (0.35F + 0.1F * k);
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * r, Mth.sin(a + k * 2.1F) * r * tilt, Mth.sin(a) * r, 0.2F, 0, FxDraw.col(k == 1 ? BiblioMobs.ARCANE : BiblioMobs.OR, 0.85F * f));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(ETOILE), (p, b) -> {
            for (int i = 0; i < 16; i++) {
                float a = i / 16.0F * Mth.TWO_PI - t * 0.2F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * s.radius * u, Mth.sin(i * 2.0F) * 0.6F, Mth.sin(a) * s.radius * u, 0.22F, t * 0.4F + i, FxDraw.colA(0xFFFFFF, f));
            }
        });
    }
}
