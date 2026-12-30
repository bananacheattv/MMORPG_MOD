package com.mmorpg.client.model.donjonmob.grotte;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.grotte.GrotteMobs;
import com.mmorpg.entity.donjonmob.grotte.SporgeonAnims;
import com.mmorpg.entity.donjonmob.grotte.FilandreAnims;
import com.mmorpg.entity.donjonmob.grotte.FilandreEntity;
import com.mmorpg.entity.donjonmob.grotte.MorillonAnims;
import com.mmorpg.entity.donjonmob.grotte.MorillonEntity;
import com.mmorpg.entity.donjonmob.grotte.SporelinAnims;
import com.mmorpg.entity.donjonmob.grotte.SporelinEntity;
import com.mmorpg.entity.donjonmob.grotte.SporgeonEntity;
import com.mmorpg.entity.donjonmob.grotte.TruffardAnims;
import com.mmorpg.entity.donjonmob.grotte.TruffardEntity;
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
            POUSSIERE = tex("poussiere"), POUSSES = tex("pousses"), ONDE = tex("onde_spores"), ECLAT = tex("eclat"),
            ARC_DEFENSE = tex("arc_defense"), TRUFFE = tex("truffe"), PUANTEUR = tex("puanteur"), SOIE = tex("soie"), MOTTES = tex("mottes"),
            VESSE = tex("vesse"), BOUFFEE = tex("bouffee"),
            TOILE = tex("toile"), BOULE_SOIE = tex("boule_soie"), FIL = tex("fil"),
            ROND = tex("rond"), MORILLES = tex("morilles"), FOLLET = tex("follet");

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
        event.registerEntityRenderer(GrotteMobs.TRUFFARD.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TruffardModel.LAYER), TruffardModel.animations(), TruffardAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "truffard", TruffardAnims.COUNT, 0.6F, TruffardEntity.RENDER_SCALE));
        MobFxStyles.hazard(TruffardEntity.STYLE_BOUTOIR, GrotteMobsClient::tuskArc);
        MobFxStyles.hazard(TruffardEntity.STYLE_MOTTES, GrotteMobsClient::dirtClods);
        MobFxStyles.shot(TruffardEntity.STYLE_TRUFFE, GrotteMobsClient::truffle);
        MobFxStyles.hazard(TruffardEntity.STYLE_PUANTEUR, GrotteMobsClient::stinkCloud);
        MobFxStyles.shot(TruffardEntity.STYLE_SOIE, GrotteMobsClient::quill);
        MobFxStyles.hazard(TruffardEntity.STYLE_HERISSE, GrotteMobsClient::bristleBurst);
        event.registerEntityRenderer(GrotteMobs.SPORELIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(SporelinModel.LAYER), SporelinModel.animations(), SporelinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "corps", 0.0F),
                "sporelin", SporelinAnims.COUNT, 0.5F, SporelinEntity.RENDER_SCALE));
        MobFxStyles.hazard(SporelinEntity.STYLE_JET, GrotteMobsClient::sporeJet);
        MobFxStyles.shot(SporelinEntity.STYLE_VESSE, GrotteMobsClient::flyingPuffball);
        MobFxStyles.hazard(SporelinEntity.STYLE_GERME, GrotteMobsClient::sproutingPuffball);
        MobFxStyles.hazard(SporelinEntity.STYLE_ONDE, GrotteMobsClient::slamWave);
        MobFxStyles.hazard(SporelinEntity.STYLE_NUAGE, GrotteMobsClient::deathPuff);
        event.registerEntityRenderer(GrotteMobs.FILANDRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FilandreModel.LAYER), FilandreModel.animations(), FilandreAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "filandre", FilandreAnims.COUNT, 0.8F, FilandreEntity.RENDER_SCALE));
        MobFxStyles.hazard(FilandreEntity.STYLE_MORSURE, GrotteMobsClient::fangSnap);
        MobFxStyles.shot(FilandreEntity.STYLE_BOULE, GrotteMobsClient::silkGlob);
        MobFxStyles.hazard(FilandreEntity.STYLE_TOILE, GrotteMobsClient::groundWeb);
        MobFxStyles.hazard(FilandreEntity.STYLE_FILS, GrotteMobsClient::threadBurst);
        MobFxStyles.hazard(FilandreEntity.STYLE_ENVOL, GrotteMobsClient::leapDust);
        event.registerEntityRenderer(GrotteMobs.MORILLON.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MorillonModel.LAYER), MorillonModel.animations(), MorillonAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "morillon", MorillonAnims.COUNT, 0.55F, MorillonEntity.RENDER_SCALE));
        MobFxStyles.hazard(MorillonEntity.STYLE_BALAYE, GrotteMobsClient::staffSweep);
        MobFxStyles.hazard(MorillonEntity.STYLE_PLANTE, GrotteMobsClient::staffPlant);
        MobFxStyles.hazard(MorillonEntity.STYLE_ROND, GrotteMobsClient::fairyRing);
        MobFxStyles.shot(MorillonEntity.STYLE_FOLLET, GrotteMobsClient::wisp);
        MobFxStyles.hazard(MorillonEntity.STYLE_ECLAT, GrotteMobsClient::wispBurst);
        MobFxStyles.hazard(MorillonEntity.STYLE_APPEL, GrotteMobsClient::wispCall);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(SporgeonModel.LAYER, SporgeonModel::createBodyLayer);
        event.registerLayerDefinition(TruffardModel.LAYER, TruffardModel::createBodyLayer);
        event.registerLayerDefinition(SporelinModel.LAYER, SporelinModel::createBodyLayer);
        event.registerLayerDefinition(FilandreModel.LAYER, FilandreModel::createBodyLayer);
        event.registerLayerDefinition(MorillonModel.LAYER, MorillonModel::createBodyLayer);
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


    // ------------------------------------------------------------------------------------------ peintres : Truffard

    /** Bande entre a et b, tournee vers la camera (u le long de a -> b). */
    static void strip(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, Vector3f a, Vector3f c, float w, float u0, float u1, int col) {
        Vector3f view = cam.transform(new Vector3f(0, 0, 1));
        Vector3f side = new Vector3f(c).sub(a).cross(view);
        if (side.lengthSquared() < 1e-6F) side.set(0, 1, 0);
        side.normalize(w);
        FxDraw.quad(b, p, new Vector3f(a).sub(side), new Vector3f(c).sub(side), new Vector3f(c).add(side), new Vector3f(a).add(side), u0, 0, u1, 1, col);
    }

    /** Coup de defenses : croissant ivoire qui monte du sol devant lui, un peu incline du cote du coup. */
    private static void tuskArc(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.5F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        float tilt = s.delay == 0 ? 0.35F : -0.35F;
        Vector3f c = new Vector3f(fwd).mul(-0.35F).add(0, -0.2F, 0);
        Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(0, 1, 0).add(new Vector3f(right).mul(tilt)).normalize();
        float a0 = -0.6F, a1 = 1.9F, end = a0 + (a1 - a0) * sweep;
        out.submitCustomGeometry(ps, FxDraw.additive(ARC_DEFENSE), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.55F, s.radius, a0, end, 12, FxDraw.col(0xFFFFFF, fade));
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.6F, s.radius * 0.95F, a0, end, 12, FxDraw.col(GrotteMobs.SPORE, 0.35F * fade));
        });
    }

    /** Terre fouie : mottes qui sautent du groin et retombent, bouffee de poussiere. */
    private static void dirtClods(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.translucent(MOTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 9; i++) {
                float a = (rnd.nextFloat() - 0.5F) * 2.4F, sp = 0.05F + rnd.nextFloat() * 0.07F, vy = 0.16F + rnd.nextFloat() * 0.14F;
                float dx = fx * Mth.cos(a) - fz * Mth.sin(a), dz = fz * Mth.cos(a) + fx * Mth.sin(a);
                float y = vy * t - 0.03F * t * t;
                if (y < -0.05F) continue;
                frame4(b, p, cam, -dx * sp * t, y, -dz * sp * t, 0.14F + rnd.nextFloat() * 0.1F, i % 4, t * 0.4F + i, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) ->
                frame4(b, p, cam, 0, 0.15F + 0.02F * t, 0, 0.5F + 0.05F * t, s.seed & 3, s.seed, FxDraw.colA(0xFFFFFF, 0.7F * k * k)));
    }

    /** Truffe en vol : boule noire qui tourne, fine traine de terre et de spores. */
    private static void truffle(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(TRUFFE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F, s.age * 0.45F, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            int n = Math.min(s.trail.size(), 7);
            for (int i = 1; i < n; i++) {
                Vector3f q = s.trail.get(i);
                frame4(b, p, cam, q.x, q.y, q.z, 0.18F + 0.04F * i, i % 4, i * 1.3F, FxDraw.colA(0xFFFFFF, 0.5F * (1.0F - i / (float) n)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) ->
                frame4(b, p, cam, 0, 0, 0, 0.45F, (int) (s.age / 3) & 3, s.age * 0.2F, FxDraw.col(0xFFFFFF, 0.35F)));
    }

    /** Nuage puant : ombre qui grandit la ou la truffe va tomber, puis bouffees brun-vert epaisses qui roulent et s'eteignent. */
    private static void stinkCloud(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay;
        if (t < d + 1) {
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, 0.3F + 0.5F * k, 0, FxDraw.colA(0x000000, 0.45F * k)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (1.2F - 0.2F * k), t * 0.08F, FxDraw.col(GrotteMobs.SPORE_SOMBRE, 0.5F * k)));
            return;
        }
        float u = t - d, rise = FxDraw.ease(Mth.clamp(u / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F), k = rise * fade;
        out.submitCustomGeometry(ps, FxDraw.translucent(PUANTEUR), (p, b) -> {
            Random rnd = new Random(s.seed * 67L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + u * 0.01F * (i % 2 == 0 ? 1 : -1), r = s.radius * Mth.sqrt(rnd.nextFloat()) * 0.8F * (0.4F + 0.6F * rise);
                float y = 0.25F + rnd.nextFloat() * 0.6F * rise + 0.05F * Mth.sin(u * 0.1F + i);
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.8F + 0.5F * rnd.nextFloat(), i % 4, rnd.nextFloat() * 6 + u * 0.015F,
                        FxDraw.colA(0xFFFFFF, 0.7F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 71L);
            for (int i = 0; i < 5; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.7F * rnd.nextFloat();
                frame4(b, p, cam, Mth.cos(a) * r, 0.4F + 0.5F * rnd.nextFloat(), Mth.sin(a) * r, 0.6F, i % 4, u * 0.03F + i, FxDraw.col(0xFFFFFF, 0.3F * k));
            }
        });
        if (u < 6) out.submitCustomGeometry(ps, FxDraw.translucent(MOTTES), (p, b) -> {
            for (int i = 0; i < 7; i++) {
                float a = i / 7.0F * Mth.TWO_PI + s.seed, y = 0.22F * u - 0.035F * u * u;
                if (y > -0.05F) frame4(b, p, cam, Mth.cos(a) * 0.09F * u, y + 0.1F, Mth.sin(a) * 0.09F * u, 0.14F, i % 4, u * 0.5F + i, 0xFFFFFFFF);
            }
        });
    }

    /** Soie de mycelium en vol : aiguille pale a pointe verte, alignee sur sa trajectoire. */
    private static void quill(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f tip = new Vector3f(s.dir).mul(0.35F), tail = new Vector3f(s.dir).mul(-0.75F);
        out.submitCustomGeometry(ps, FxDraw.additive(SOIE), (p, b) -> strip(b, p, cam, tail, tip, 0.12F, 0, 1, FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.25F, 0, FxDraw.col(GrotteMobs.SPORE, 0.6F)));
    }

    /** Herissement : eclair de la crete qui se vide, anneau pale qui file au ras du sol. */
    private static void bristleBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / s.life, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.5F, 0, 0.6F + s.radius * 2.2F * g, s.seed, FxDraw.col(GrotteMobs.MYCELIUM, 0.6F * k));
            FxDraw.ground(b, p, 0, 0.1F, 0, 0.4F + s.radius * 1.6F * g, -s.seed, FxDraw.col(GrotteMobs.SPORE, 0.5F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.95F, 0, 1.0F + 0.8F * g, s.seed, FxDraw.col(0xFFFFFF, 0.8F * k)));
    }


    // ------------------------------------------------------------------------------------------ peintres : Sporelin

    /** Bouffees de spores qui roulent les unes derriere les autres le long du jet, en grossissant et en retombant. */
    private static void puffTrain(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float t, float life, float len, float fx, float fz, int seed, int col, float alpha) {
        for (int j = 0; j < 11; j++) {
            float aj = t - j * 0.7F;
            if (aj <= 0) continue;
            float u = Mth.clamp(aj / 11.0F, 0.0F, 1.0F), d = 0.3F + len * FxDraw.ease(u) * (0.55F + 0.45F * ((j * 7 + seed) % 5) / 4.0F);
            float side = 0.25F * Mth.sin(j * 2.1F + seed) * u * len / 3;
            float fade = Mth.clamp(1.0F - aj / (life - j * 0.7F + 0.01F), 0.0F, 1.0F);
            float x = fx * d - fz * side, z = fz * d + fx * side, y = -0.22F * d + 0.15F * u;
            frame4(b, p, cam, x, y, z, 0.35F + 0.75F * u, (j + seed) & 3, j * 1.3F + aj * 0.03F, FxDraw.colA(col, alpha * fade * Mth.clamp(aj / 1.5F, 0, 1)));
        }
    }

    /** Jet de la bouffee : un train de bouffees creme-olive qui jaillit vers l'avant et s'etale. */
    private static void sporeJet(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.translucent(BOUFFEE), (p, b) -> puffTrain(b, p, cam, t, s.life, s.radius, fx, fz, s.seed, 0xFFFFFF, 0.85F));
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            for (int j = 0; j < 8; j++) {
                float aj = t - j * 0.9F;
                if (aj <= 0) continue;
                float u = Mth.clamp(aj / 10.0F, 0.0F, 1.0F), d = 0.4F + s.radius * FxDraw.ease(u) * 0.9F;
                frame4(b, p, cam, fx * d, -0.2F * d + 0.2F, fz * d, 0.5F + 0.6F * u, j & 3, j + aj * 0.05F, FxDraw.col(0xFFFFFF, 0.5F * (1.0F - u)));
            }
        });
    }

    /** Petite vesse en vol : elle tourne sur elle-meme, laisse une fine traine de spores. */
    private static void flyingPuffball(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(VESSE), (p, b) ->
                FxDraw.billboardUV(b, p, cam, 0, 0, 0, 0.36F, s.age * 0.35F, 0.0F, 0, 0.5F, 1, 0xFFFFFFFF, FxDraw.FULL));
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            int n = Math.min(s.trail.size(), 6);
            for (int i = 1; i < n; i++) {
                Vector3f q = s.trail.get(i);
                frame4(b, p, cam, q.x, q.y, q.z, 0.22F + 0.03F * i, i & 3, i * 1.7F, FxDraw.col(0xFFFFFF, 0.4F * (1.0F - i / (float) n)));
            }
        });
    }

    /** Vesse plantee : cercle au sol des le crachat, puis la vesse sort de terre, gonfle de plus en plus vite, se fend et eclate. */
    private static void sproutingPuffball(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, land = s.delay - SporelinEntity.SPROUT, d = s.delay;
        float warn = Mth.clamp(t / Math.max(1, land), 0.0F, 1.0F);
        if (t < d) {
            float g = Mth.clamp((t - land) / (float) SporelinEntity.SPROUT, 0.0F, 1.0F);
            float pulse = 0.5F + 0.5F * Mth.sin(t * (0.3F + 0.9F * g));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (1.0F - 0.1F * g), t * 0.05F, FxDraw.col(GrotteMobs.SPORE, (0.25F + 0.45F * g * pulse) * warn)));
            if (t < land) return;
            float grow = FxDraw.ease(Mth.clamp((t - land) / 6.0F, 0.0F, 1.0F)), w = (0.22F + 0.22F * g + 0.05F * pulse * g) * grow;
            boolean split = g > 0.7F;
            out.submitCustomGeometry(ps, FxDraw.translucent(VESSE), (p, b) ->
                    upright(b, p, cam, 0, -0.05F, 0, w, w * 2.0F * (0.95F + 0.05F * pulse), split ? 0.5F : 0.0F, split ? 1.0F : 0.5F, 0xFFFFFFFF));
            if (split) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, w, 0, w * 3.2F, 0, FxDraw.col(GrotteMobs.SPORE, 0.35F * pulse)));
            return;
        }
        float u = t - d, k = Mth.clamp(1.0F - u / Math.max(1, s.life - d), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BOUFFEE), (p, b) -> {
            for (int i = 0; i < 7; i++) {
                float a = i / 7.0F * Mth.TWO_PI + s.seed, r = 0.15F + 0.11F * u * (0.7F + 0.3F * (i % 3));
                frame4(b, p, cam, Mth.cos(a) * r, 0.3F + 0.04F * u + 0.1F * (i % 2), Mth.sin(a) * r, 0.5F + 0.08F * u, i & 3, a + u * 0.03F, FxDraw.colA(0xFFFFFF, 0.85F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            if (u < 5) FxDraw.billboard(b, p, cam, 0, 0.3F, 0, 0.8F + 0.25F * u, s.seed, FxDraw.col(0xFFFFFF, 0.8F * (1.0F - u / 5.0F)));
        });
    }

    /** Onde de la chute : l'anneau de spores du Sporgeon, avec un bourrelet de bouffees qui roule au ras du sol. */
    private static void slamWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        sporeWave(s, ps, out, cam);
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u);
        float fade = t < d ? 1.0F : Mth.clamp(1.0F - (t - d) / Math.max(1.0F, s.life - d), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BOUFFEE), (p, b) -> {
            int n = 10 + (int) (s.radius * 2);
            for (int i = 0; i < n; i++) {
                float a = i / (float) n * Mth.TWO_PI + s.seed * 0.21F, rr = r * (0.88F + 0.12F * Mth.sin(i * 2.9F));
                frame4(b, p, cam, Mth.cos(a) * rr, 0.25F, Mth.sin(a) * rr, 0.6F + 0.5F * u, i & 3, a, FxDraw.colA(0xFFFFFF, 0.75F * fade));
            }
        });
    }

    /** Mort : la vesse creve, un gros nuage de spores s'eleve, s'etale et retombe lentement. */
    private static void deathPuff(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, rise = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), k = Mth.clamp((s.life - t) / 24.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BOUFFEE), (p, b) -> {
            Random rnd = new Random(s.seed * 59L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()) * (0.25F + 0.75F * rise);
                float y = 0.3F + rnd.nextFloat() * 1.4F * rise + 0.008F * t;
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.7F + 0.6F * rnd.nextFloat() + 0.012F * t, i & 3, a + t * 0.01F,
                        FxDraw.colA(0xFFFFFF, 0.8F * k * Mth.clamp(t / 2.0F, 0, 1)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.8F * rnd.nextFloat() * rise;
                frame4(b, p, cam, Mth.cos(a) * r, 0.5F + rnd.nextFloat() * 1.2F * rise, Mth.sin(a) * r, 0.6F, i & 3, t * 0.03F + i, FxDraw.col(0xFFFFFF, 0.35F * k));
            }
        });
        if (t < 6) out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.5F, 0, 1.6F + 0.4F * t, s.seed, FxDraw.col(0xFFFFFF, 0.7F * (1.0F - t / 6.0F))));
    }


    // ------------------------------------------------------------------------------------------ peintres : Filandre

    /** Morsure : deux crochets de lumiere pale qui se referment devant elle. */
    private static void fangSnap(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = FxDraw.ease(Mth.clamp(t / 2.5F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(ARC_DEFENSE), (p, b) -> {
            for (int sd = -1; sd <= 1; sd += 2) {
                Vector3f c = new Vector3f(fwd).mul(-0.35F).add(new Vector3f(right).mul(0.45F * sd));
                Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(right).mul(-sd).add(0, -0.35F, 0).normalize();
                FxDraw.arc(b, p, c, e1, e2, 0.5F, 0.95F, -0.3F, -0.3F + 1.7F * k, 10, FxDraw.col(0xF2ECF8, fade));
                FxDraw.arc(b, p, c, e1, e2, 0.58F, 0.86F, -0.3F, -0.3F + 1.7F * k, 10, FxDraw.col(GrotteMobs.SPORE, 0.55F * fade));
            }
        });
        if (t > 2 && t < 6) out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) ->
                FxDraw.billboard(b, p, cam, fwd.x * 0.35F, -0.05F, fwd.z * 0.35F, 0.5F + 0.1F * t, s.seed, FxDraw.col(0xFFFFFF, 0.6F * (1.0F - (t - 2) / 4.0F))));
    }

    /** Boule de soie : pelote qui tourne, retenue par un fil tendu vers l'araignee. */
    private static void silkGlob(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(BOULE_SOIE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.38F, s.age * 0.3F, 0xFFFFFFFF));
        if (s.trail.size() > 1) out.submitCustomGeometry(ps, FxDraw.additive(FIL), (p, b) -> {
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 8);
            for (int i = 1; i < n; i++) {
                Vector3f q = s.trail.get(i);
                strip(b, p, cam, q, prev, 0.05F, 0, 1, FxDraw.col(0xFFFFFF, 0.8F * (1.0F - i / (float) n)));
                prev = q;
            }
        });
    }

    /** Toile au sol : cercle au sol tant que la boule vole, puis la toile se deploie d'un coup et luit doucement, puis s'efface. */
    private static void groundWeb(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay;
        if (t < d) {
            float k = Mth.clamp(t / Math.max(1, d), 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (1.25F - 0.25F * k), t * 0.06F, FxDraw.col(0xD6D0DE, 0.45F * k)));
            return;
        }
        float u = t - d, open = FxDraw.ease(Mth.clamp(u / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float wob = 1.0F + 0.06F * (1.0F - open) * Mth.sin(u * 2.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(TOILE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * 1.15F * open * wob, s.seed * 0.7F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 0.9F * open, 0, FxDraw.col(GrotteMobs.SPORE, (0.12F + 0.06F * Mth.sin(u * 0.2F)) * fade)));
        if (u < 6) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * (0.6F + 0.15F * u), 0, FxDraw.col(0xE8E0F0, 0.6F * (1.0F - u / 6.0F))));
    }

    /** Reception du bond : des fils de mycelium jaillissent en etoile au ras du sol, vibrent et retombent. */
    private static void threadBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = t - s.delay;
        if (u < 0) return;
        float grow = FxDraw.ease(Mth.clamp(u / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FIL), (p, b) -> {
            int n = 12;
            for (int i = 0; i < n; i++) {
                float a = i / (float) n * Mth.TWO_PI + s.seed * 0.3F, len = s.radius * grow * (0.75F + 0.25F * Mth.sin(i * 2.7F + s.seed));
                float vib = 0.08F * Mth.sin(u * 2.4F + i) * (1.0F - grow * 0.5F);
                Vector3f a0 = new Vector3f(Mth.cos(a) * 0.3F, 0.15F, Mth.sin(a) * 0.3F);
                Vector3f mid = new Vector3f(Mth.cos(a) * len * 0.55F, 0.45F + vib, Mth.sin(a) * len * 0.55F);
                Vector3f a1 = new Vector3f(Mth.cos(a) * len, 0.05F, Mth.sin(a) * len);
                strip(b, p, cam, a0, mid, 0.06F, 0, 0.5F, FxDraw.col(0xFFFFFF, 0.9F * fade));
                strip(b, p, cam, mid, a1, 0.06F, 0.5F, 1, FxDraw.col(0xFFFFFF, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, 0.4F + s.radius * grow, s.seed, FxDraw.col(GrotteMobs.SPORE, 0.28F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            if (u > 10) return;
            for (int i = 0; i < 7; i++) {
                float a = i / 7.0F * Mth.TWO_PI + s.seed, r = 0.6F + 0.12F * u;
                frame4(b, p, cam, Mth.cos(a) * r, 0.15F, Mth.sin(a) * r, 0.55F + 0.05F * u, i & 3, a, FxDraw.colA(0xFFFFFF, 0.6F * (1.0F - u / 10.0F)));
            }
        });
    }

    /** Envol du bond : bouffee de terre sous les pattes. */
    private static void leapDust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            for (int i = 0; i < 6; i++) {
                float a = i / 6.0F * Mth.TWO_PI + s.seed, r = 0.4F + 0.1F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.12F + 0.02F * t, Mth.sin(a) * r, 0.5F + 0.05F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.7F * k * k));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Morillon

    /** Coup de baton : croissant vert-ivoire qui balaie a plat devant lui, de sa droite vers sa gauche, legerement incline. */
    private static void staffSweep(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.5F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c = new Vector3f(0, 0, 0);
        Vector3f e1 = new Vector3f(right), e2 = new Vector3f(fwd).add(0, -0.25F, 0).normalize();
        float a0 = 0.15F, a1 = 3.0F, end = a0 + (a1 - a0) * sweep, start = a0 + (a1 - a0) * Mth.clamp((t - 3.0F) / 4.0F, 0.0F, 0.7F);
        out.submitCustomGeometry(ps, FxDraw.additive(ARC_DEFENSE), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.35F, s.radius, start, end, 14, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.5F, s.radius * 0.95F, start, end, 14, FxDraw.col(GrotteMobs.SPORE, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 83L);
            for (int i = 0; i < 7; i++) {
                float a = a0 + (end - a0) * rnd.nextFloat(), r = s.radius * (0.7F + rnd.nextFloat() * 0.35F) + 0.04F * t;
                Vector3f q = new Vector3f(e1).mul(Mth.cos(a) * r).add(new Vector3f(e2).mul(Mth.sin(a) * r));
                frame4(b, p, cam, q.x, q.y + 0.03F * t, q.z, 0.3F + 0.03F * t, i & 3, a, FxDraw.col(0xFFFFFF, 0.6F * fade));
            }
        });
    }

    /** Baton plante : onde au sol qui s'ecarte du pied du baton, eclair vert, poussiere de terre. */
    private static void staffPlant(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, 0.3F + s.radius * g, s.seed, FxDraw.col(GrotteMobs.SPORE, 0.8F * k));
            FxDraw.ground(b, p, 0, 0.07F, 0, 0.2F + s.radius * 0.6F * g, s.seed + 1.0F, FxDraw.col(0xFFFFFF, 0.35F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.3F, 0, 0.6F + 0.9F * g, s.seed, FxDraw.col(GrotteMobs.SPORE, 0.8F * k * k)));
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            Random rnd = new Random(s.seed * 89L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.2F + 0.07F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.15F + 0.02F * t, Mth.sin(a) * r, 0.35F + 0.04F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.7F * k * k));
            }
        });
    }

    /**
     * Rond de sorciere : l'anneau lumineux s'allume au sol, seize morilles sortent de terre une a une sur le pourtour et
     * l'anneau bat de plus en plus vite ; a l'echeance, les morilles se rentrent d'un coup et une vague de spores roule du
     * bord vers le centre ou elle eclate.
     */
    private static void fairyRing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, R = s.radius, u = t - d;
        float on = Mth.clamp(t / 6.0F, 0.0F, 1.0F), off = Mth.clamp(1.0F - u / 10.0F, 0.0F, 1.0F);
        float urgency = Mth.clamp(t / d, 0.0F, 1.0F);
        float beat = 0.75F + 0.25F * Mth.sin(t * (0.25F + 0.9F * urgency * urgency));
        out.submitCustomGeometry(ps, FxDraw.additive(ROND), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, R * 1.12F, s.seed * 0.3F + t * 0.01F, FxDraw.col(0xFFFFFF, 0.85F * on * off * beat));
            if (u < 0) FxDraw.ground(b, p, 0, 0.06F, 0, R * 1.12F, -s.seed * 0.2F - t * 0.015F, FxDraw.col(GrotteMobs.SPORE, 0.3F * urgency * beat));
        });
        int n = 16;
        float sink = u < 0 ? 0.0F : Mth.clamp(u / 2.5F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(MORILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 97L);
            for (int i = 0; i < n; i++) {
                float a = (i + rnd.nextFloat() * 0.5F) / n * Mth.TWO_PI, r = R * (0.95F + rnd.nextFloat() * 0.12F);
                float born = (i * 7 % n) / (float) n * 14.0F, sz = 0.55F + rnd.nextFloat() * 0.3F;
                int f = rnd.nextInt(4);
                float rise = FxDraw.ease(Mth.clamp((t - born) / 4.0F, 0.0F, 1.0F));
                float pop = 1.0F + 0.15F * Mth.sin(Mth.clamp((t - born) / 5.0F, 0.0F, 1.0F) * Mth.PI);
                float hh = sz * 1.5F * rise * pop * (1.0F - sink);
                if (hh > 0.02F) upright(b, p, cam, Mth.cos(a) * r, -0.04F, Mth.sin(a) * r, sz * 0.5F, hh, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 97L);
            for (int i = 0; i < n; i++) {
                float a = (i + rnd.nextFloat() * 0.5F) / n * Mth.TWO_PI, r = R * (0.95F + rnd.nextFloat() * 0.12F);
                float born = (i * 7 % n) / (float) n * 14.0F;
                rnd.nextFloat();
                rnd.nextInt(4);
                float rise = Mth.clamp((t - born) / 4.0F, 0.0F, 1.0F) * (1.0F - sink);
                if (rise > 0.02F) FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.15F, Mth.sin(a) * r, 0.7F, 0, FxDraw.col(GrotteMobs.SPORE, 0.3F * rise * beat));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
            Random rnd = new Random(s.seed * 97L);
            for (int i = 0; i < n; i++) {
                float a = (i + rnd.nextFloat() * 0.5F) / n * Mth.TWO_PI, r = R * (0.95F + rnd.nextFloat() * 0.12F);
                float born = (i * 7 % n) / (float) n * 14.0F, v = t - born;
                if (v < 0 || v > 7) continue;
                frame4(b, p, cam, Mth.cos(a) * r, 0.12F + 0.03F * v, Mth.sin(a) * r, 0.3F + 0.05F * v, i & 3, a, FxDraw.colA(0xFFFFFF, 0.65F * (1.0F - v / 7.0F)));
            }
        });
        if (u < 0) return;
        float close = FxDraw.ease(Mth.clamp(u / 7.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(SPORES), (p, b) -> {
            Random rnd = new Random(s.seed * 101L);
            for (int i = 0; i < 20; i++) {
                float a = (i + rnd.nextFloat()) / 20.0F * Mth.TWO_PI, r = R * (1.0F - close * (0.85F + rnd.nextFloat() * 0.15F));
                frame4(b, p, cam, Mth.cos(a) * r, 0.35F + rnd.nextFloat() * 0.4F + 0.04F * u, Mth.sin(a) * r, 0.55F + 0.04F * u, i & 3, a + u * 0.05F,
                        FxDraw.col(0xFFFFFF, 0.8F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, R * (1.15F - close), s.seed, FxDraw.col(0xFFFFFF, 0.7F * (1.0F - close * 0.6F) * fade)));
        if (u > 5) {
            float v = u - 5, k = Mth.clamp(1.0F - v / 9.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.8F, 0, 1.2F + 0.35F * v, s.seed, FxDraw.col(GrotteMobs.SPORE, 0.9F * k)));
            out.submitCustomGeometry(ps, FxDraw.translucent(POUSSIERE), (p, b) -> {
                Random rnd = new Random(s.seed * 103L);
                for (int i = 0; i < 8; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, r = rnd.nextFloat() * 0.8F + 0.06F * v;
                    frame4(b, p, cam, Mth.cos(a) * r, 0.4F + 0.08F * v + rnd.nextFloat() * 0.5F, Mth.sin(a) * r, 0.6F + 0.07F * v, i & 3, a,
                            FxDraw.colA(0x9A8F78, 0.7F * k));
                }
            });
        }
    }

    /** Feu follet : boule de spores qui palpite, halo et chapelet de lueurs qui s'eteignent derriere elle. */
    private static void wisp(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float beat = 1.0F + 0.15F * Mth.sin(s.age * 1.3F + s.seed);
        out.submitCustomGeometry(ps, FxDraw.additive(FOLLET), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.55F * beat, s.age * 0.2F, FxDraw.col(0xFFFFFF, 1.0F));
            int n = Math.min(s.trail.size(), 9);
            for (int i = 1; i < n; i++) {
                Vector3f q = s.trail.get(i);
                float k = 1.0F - i / (float) n;
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.42F * k + 0.08F, i * 0.7F, FxDraw.col(0xFFFFFF, 0.6F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 1.1F * beat, 0, FxDraw.col(GrotteMobs.SPORE, 0.35F)));
    }

    /** Eclat d'un follet : eclair vert qui gonfle et spores qui s'egaillent. */
    private static void wispBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F + 0.9F * g, s.seed, FxDraw.col(GrotteMobs.SPORE, 0.9F * k)));
        out.submitCustomGeometry(ps, FxDraw.additive(FOLLET), (p, b) -> {
            Random rnd = new Random(s.seed * 107L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, e = (rnd.nextFloat() - 0.5F) * 1.4F, r = 0.08F * t;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, e * r, Mth.sin(a) * r, 0.18F * k + 0.05F, 0, FxDraw.col(0xFFFFFF, 0.8F * k));
            }
        });
    }

    /** Appel des follets : trois lueurs tournent autour de la paume en se resserrant, une boule grossit au centre. */
    private static void wispCall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, g = Mth.clamp(t / s.life, 0.0F, 1.0F), k = Mth.clamp((s.life - t) / 3.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FOLLET), (p, b) -> {
            for (int i = 0; i < 3; i++) {
                float a = i * Mth.TWO_PI / 3 + t * 0.55F, r = 0.75F * (1.0F - g) + 0.1F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.15F * Mth.sin(a * 2), Mth.sin(a) * r, 0.3F + 0.1F * g, 0, FxDraw.col(0xFFFFFF, 0.9F * k));
            }
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.15F + 0.45F * g, t * 0.2F, FxDraw.col(0xFFFFFF, 0.8F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F + 0.8F * g, 0, FxDraw.col(GrotteMobs.SPORE, 0.4F * k)));
    }
}
