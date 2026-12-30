package com.mmorpg.client.model.donjonmob.jardins;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.jardins.JardinsMobs;
import com.mmorpg.entity.donjonmob.jardins.FontainierAnims;
import com.mmorpg.entity.donjonmob.jardins.FontainierEntity;
import com.mmorpg.entity.donjonmob.jardins.LibellameAnims;
import com.mmorpg.entity.donjonmob.jardins.MantafloreAnims;
import com.mmorpg.entity.donjonmob.jardins.MantafloreEntity;
import com.mmorpg.entity.donjonmob.jardins.LibellameEntity;
import com.mmorpg.entity.donjonmob.jardins.RoncelineAnims;
import com.mmorpg.entity.donjonmob.jardins.RoncelineEntity;
import com.mmorpg.entity.donjonmob.jardins.TopiaireAnims;
import com.mmorpg.entity.donjonmob.jardins.TopiaireEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs des Jardins Suspendus : rendus, couches de modele et peintres des tirs et des zones. */
public final class JardinsMobsClient {
    private static final Identifier FEUILLES = tex("feuilles"), HAIES = tex("haies"), TERRE = tex("terre"), COUPE = tex("coupe"),
            TOURBILLON = tex("tourbillon"), ECLAT = tex("eclat"), RONCES = tex("ronces"), EPINE = tex("epine"), FOUET = tex("fouet"),
            ENTRAVE = tex("entrave"), LAME = tex("lame"), SILLAGE = tex("sillage"),
            PETALES = tex("petales"), FAUX = tex("faux"), FLEUR = tex("fleur"),
            JET = tex("jet"), GOUTTES = tex("gouttes"), GEYSER = tex("geyser"), ECUME = tex("ecume"), FLAQUE = tex("flaque");

    private JardinsMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/jardins_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(JardinsMobs.TOPIAIRE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(TopiaireModel.LAYER), TopiaireModel.animations(), TopiaireAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "topiaire", TopiaireAnims.COUNT, 0.9F, TopiaireEntity.RENDER_SCALE));
        MobFxStyles.hazard(TopiaireEntity.STYLE_COUPE, JardinsMobsClient::shearCut);
        MobFxStyles.hazard(TopiaireEntity.STYLE_FRAPPE, JardinsMobsClient::fistSlam);
        MobFxStyles.hazard(TopiaireEntity.STYLE_HAIES, JardinsMobsClient::hedgeLine);
        MobFxStyles.hazard(TopiaireEntity.STYLE_TONTE, JardinsMobsClient::leafWhirl);
        MobFxStyles.hazard(TopiaireEntity.STYLE_CHUTE, JardinsMobsClient::leafFall);
        event.registerEntityRenderer(JardinsMobs.RONCELINE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RoncelineModel.LAYER), RoncelineModel.animations(), RoncelineAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "ronceline", RoncelineAnims.COUNT, 0.5F, RoncelineEntity.RENDER_SCALE));
        MobFxStyles.hazard(RoncelineEntity.STYLE_FOUET, JardinsMobsClient::whipLash);
        MobFxStyles.shot(RoncelineEntity.STYLE_EPINE, JardinsMobsClient::thornDart);
        MobFxStyles.hazard(RoncelineEntity.STYLE_ENTRAVE, JardinsMobsClient::brambleSnare);
        MobFxStyles.hazard(RoncelineEntity.STYLE_APPEL, JardinsMobsClient::groundCall);
        MobFxStyles.hazard(RoncelineEntity.STYLE_FANE, JardinsMobsClient::witherFall);
        event.registerEntityRenderer(JardinsMobs.LIBELLAME.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(LibellameModel.LAYER), LibellameModel.animations(), LibellameAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "libellame", LibellameAnims.COUNT, 0.45F, LibellameEntity.RENDER_SCALE));
        MobFxStyles.hazard(LibellameEntity.STYLE_SILLAGE, JardinsMobsClient::wingWake);
        MobFxStyles.hazard(LibellameEntity.STYLE_ENTAILLE, JardinsMobsClient::bladeCut);
        MobFxStyles.hazard(LibellameEntity.STYLE_VIBRE, JardinsMobsClient::wingHum);
        MobFxStyles.shot(LibellameEntity.STYLE_LAME, JardinsMobsClient::bladeShard);
        MobFxStyles.hazard(LibellameEntity.STYLE_TOUCHE, JardinsMobsClient::shardHit);
        MobFxStyles.hazard(LibellameEntity.STYLE_PIQUE, JardinsMobsClient::stingDive);
        MobFxStyles.hazard(LibellameEntity.STYLE_BRIS, JardinsMobsClient::wingShatter);
        event.registerEntityRenderer(JardinsMobs.MANTAFLORE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MantafloreModel.LAYER), MantafloreModel.animations(), MantafloreAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "mantaflore", MantafloreAnims.COUNT, 0.8F, MantafloreEntity.RENDER_SCALE));
        MobFxStyles.hazard(MantafloreEntity.STYLE_FAUX, JardinsMobsClient::scytheArc);
        MobFxStyles.shot(MantafloreEntity.STYLE_PETALE, JardinsMobsClient::petalShot);
        MobFxStyles.hazard(MantafloreEntity.STYLE_ECLOSION, JardinsMobsClient::bloomFlower);
        MobFxStyles.hazard(MantafloreEntity.STYLE_SAISIE, JardinsMobsClient::grabSnap);
        MobFxStyles.hazard(MantafloreEntity.STYLE_FANE, JardinsMobsClient::petalFall);
        event.registerEntityRenderer(JardinsMobs.FONTAINIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FontainierModel.LAYER), FontainierModel.animations(), FontainierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.25F),
                "fontainier", FontainierAnims.COUNT, 1.0F, FontainierEntity.RENDER_SCALE));
        MobFxStyles.hazard(FontainierEntity.STYLE_JET, JardinsMobsClient::waterJet);
        MobFxStyles.hazard(FontainierEntity.STYLE_GEYSER, JardinsMobsClient::geyserBurst);
        MobFxStyles.hazard(FontainierEntity.STYLE_RAZ, JardinsMobsClient::tideRing);
        MobFxStyles.hazard(FontainierEntity.STYLE_POINGS, JardinsMobsClient::fistSplash);
        MobFxStyles.hazard(FontainierEntity.STYLE_FLAQUE, JardinsMobsClient::fountainPuddle);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(TopiaireModel.LAYER, TopiaireModel::createBodyLayer);
        event.registerLayerDefinition(RoncelineModel.LAYER, RoncelineModel::createBodyLayer);
        event.registerLayerDefinition(LibellameModel.LAYER, LibellameModel::createBodyLayer);
        event.registerLayerDefinition(MantafloreModel.LAYER, MantafloreModel::createBodyLayer);
        event.registerLayerDefinition(FontainierModel.LAYER, FontainierModel::createBodyLayer);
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

    // ------------------------------------------------------------------------------------------ peintres : Topiaire

    /** Coup de cisaille : deux croissants d'acier qui se croisent en X devant lui, feuilles coupees projetees en avant. */
    private static void shearCut(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c = new Vector3f(fwd).mul(-0.9F);
        out.submitCustomGeometry(ps, FxDraw.additive(COUPE), (p, b) -> {
            for (int k = 0; k < 2; k++) {
                float tilt = k == 0 ? 0.55F : -0.55F;
                Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(0, 1, 0).add(new Vector3f(right).mul(tilt)).normalize();
                float a0 = k == 0 ? 1.6F : -1.6F, a1 = k == 0 ? -0.5F : 0.5F, end = a0 + (a1 - a0) * sweep;
                FxDraw.arc(b, p, c, e1, e2, s.radius * 0.6F, s.radius, Math.min(a0, end), Math.max(a0, end), 12, FxDraw.col(0xFFFFFF, fade));
                FxDraw.arc(b, p, c, e1, e2, s.radius * 0.65F, s.radius * 0.95F, Math.min(a0, end), Math.max(a0, end), 12, FxDraw.col(JardinsMobs.FEUILLE, 0.4F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            float k = Mth.clamp(1.0F - Math.abs(t - 1.5F) / 2.5F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, fwd.x * 0.4F, 0, fwd.z * 0.4F, 0.4F + 0.5F * k, s.seed, FxDraw.col(0xFFFFFF, 0.8F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 113L);
            for (int i = 0; i < 9; i++) {
                float a = (rnd.nextFloat() - 0.5F) * 1.6F, sp = 0.06F + rnd.nextFloat() * 0.08F, vy = 0.04F + rnd.nextFloat() * 0.08F;
                float dx = fwd.x * Mth.cos(a) - fwd.z * Mth.sin(a), dz = fwd.z * Mth.cos(a) + fwd.x * Mth.sin(a);
                float u = Math.max(0.0F, t - 1.0F);
                float y = (rnd.nextFloat() - 0.5F) * 0.6F + vy * u - 0.012F * u * u;
                frame4(b, p, cam, dx * (0.3F + sp * u), y, dz * (0.3F + sp * u), 0.16F + rnd.nextFloat() * 0.1F, rnd.nextInt(4), u * 0.5F + i,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Poing de buis abattu : onde de choc au sol, mottes de terre et feuilles qui giclent. */
    private static void fistSlam(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, 0.4F + s.radius * g, s.seed, FxDraw.col(JardinsMobs.FEUILLE, 0.6F * k)));
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 127L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.3F + 0.08F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F + 0.03F * t, Mth.sin(a) * r, 0.45F + 0.05F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.8F * k * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.06F, vy = 0.12F + rnd.nextFloat() * 0.12F;
                float y = vy * t - 0.014F * t * t;
                if (y < -0.1F) continue;
                frame4(b, p, cam, Mth.cos(a) * sp * t, 0.1F + y, Mth.sin(a) * sp * t, 0.14F + rnd.nextFloat() * 0.1F, rnd.nextInt(4), t * 0.4F + i, 0xFFFFFFFF);
            }
        });
    }

    /**
     * Ligne de haies : une haie taillee jaillit du sol a chaque pointe (une par tick), deborde un peu, reste dressee puis
     * rentre en terre ; motte de terre et feuilles a chaque sortie.
     */
    private static void hedgeLine(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay;
        int n = Math.max(1, (int) (s.radius / MobHazard.LINE_STEP));
        float yaw = s.yaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.translucent(HAIES), (p, b) -> {
            Random rnd = new Random(s.seed * 137L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, side = (rnd.nextFloat() - 0.5F) * 0.4F;
                float x = fx * dist - fz * side, z = fz * dist + fx * side;
                float u = t - d - i, sz = 0.75F + rnd.nextFloat() * 0.25F + 0.03F * i;
                int f = rnd.nextInt(4);
                if (u < 0) continue;
                float rise = FxDraw.ease(Mth.clamp(u / 3.0F, 0.0F, 1.0F)) * (1.0F + 0.18F * Mth.sin(Mth.clamp(u / 5.0F, 0.0F, 1.0F) * Mth.PI));
                float sink = Mth.clamp((t - (s.life - 12.0F + i * 0.6F)) / 6.0F, 0.0F, 1.0F);
                float h = sz * 1.9F * rise * (1.0F - sink);
                if (h > 0.02F) upright(b, p, cam, x, -0.1F - 0.6F * sink, z, sz * 0.62F, h, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 139L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, u = t - d - i;
                float a = rnd.nextFloat() * Mth.TWO_PI;
                if (u < 0 || u > 9) continue;
                float k = 1.0F - u / 9.0F;
                for (int j = 0; j < 2; j++) {
                    float aa = a + j * Mth.PI;
                    frame4(b, p, cam, fx * dist + Mth.cos(aa) * (0.35F + 0.05F * u), 0.15F + 0.04F * u, fz * dist + Mth.sin(aa) * (0.35F + 0.05F * u),
                            0.45F + 0.05F * u, (i + j) & 3, aa, FxDraw.colA(0xFFFFFF, 0.85F * k * k));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 149L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, u = t - d - i;
                for (int j = 0; j < 3; j++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + rnd.nextFloat() * 0.04F, vy = 0.12F + rnd.nextFloat() * 0.1F;
                    int f = rnd.nextInt(4);
                    if (u < 0 || u > 16) continue;
                    float y = 0.5F + vy * u - 0.012F * u * u;
                    if (y < 0) continue;
                    frame4(b, p, cam, fx * dist + Mth.cos(a) * sp * u, y, fz * dist + Mth.sin(a) * sp * u, 0.14F, f, u * 0.4F + j, 0xFFFFFFFF);
                }
            }
        });
    }

    /** Tonte : tourbillon de stries vertes au sol et feuilles taillees qui tournent tres vite autour de lui. */
    private static void leafWhirl(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius;
        float on = Mth.clamp(t / 3.0F, 0.0F, 1.0F), off = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F), k = on * off;
        out.submitCustomGeometry(ps, FxDraw.additive(TOURBILLON), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, R * 1.05F, -t * 0.55F, FxDraw.col(0xFFFFFF, 0.85F * k));
            FxDraw.ground(b, p, 0, 0.08F, 0, R * 0.7F, -t * 0.8F + 1.0F, FxDraw.col(JardinsMobs.FEUILLE, 0.45F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 34; i++) {
                float r = R * (0.45F + rnd.nextFloat() * 0.6F), a0 = rnd.nextFloat() * Mth.TWO_PI, w = 0.45F + rnd.nextFloat() * 0.3F;
                float y = 0.2F + rnd.nextFloat() * 1.8F + 0.15F * Mth.sin(t * 0.6F + i);
                float a = a0 - t * w;
                float sz = 0.13F + rnd.nextFloat() * 0.12F;
                int f = rnd.nextInt(4);
                float vis = Mth.clamp((t - rnd.nextFloat() * 4.0F) / 2.0F, 0.0F, 1.0F) * off;
                if (vis > 0.02F) frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, sz, f, t * 0.7F + i, FxDraw.colA(0xFFFFFF, vis));
            }
        });
    }

    /** Mort : le feuillage se defait, feuilles et petales de rose s'envolent puis retombent en voletant. */
    private static void leafFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 157L);
            for (int i = 0; i < 30; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.02F + rnd.nextFloat() * 0.04F, y0 = 0.3F + rnd.nextFloat() * 1.6F, vy = 0.03F + rnd.nextFloat() * 0.06F;
                int f = rnd.nextInt(4);
                float y = Math.max(0.03F, y0 + vy * t - 0.0025F * t * t);
                float sway = 0.15F * Mth.sin(t * 0.3F + i);
                float r = sp * t + 0.2F;
                frame4(b, p, cam, Mth.cos(a) * r + sway, y, Mth.sin(a) * r, 0.15F + rnd.nextFloat() * 0.08F, f, t * 0.15F + i, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }


    // ------------------------------------------------------------------------------------------ peintres : Ronceline

    /** Bande texturee de a vers c, tournee vers la camera. */
    static void strip(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, Vector3f a, Vector3f c, float w, int col) {
        Vector3f view = cam.transform(new Vector3f(0, 0, 1));
        Vector3f side = new Vector3f(c).sub(a).cross(view);
        if (side.lengthSquared() < 1e-6F) side.set(0, 1, 0);
        side.normalize(w);
        FxDraw.quad(b, p, new Vector3f(a).sub(side), new Vector3f(c).sub(side), new Vector3f(c).add(side), new Vector3f(a).add(side), 0, 0, 1, 1, col);
    }

    /**
     * Coup de fouet : traine de seve qui decrit un grand arc vertical d'au-dessus d'elle jusque devant, claquement
     * (eclat blanc-vert) au bout, epines et feuilles arrachees.
     */
    private static void whipLash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius, sweep = FxDraw.ease(Mth.clamp(t / 2.5F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), up = new Vector3f(0, 1, 0);
        Vector3f c = new Vector3f(0, 0, 0);
        float a0 = 1.95F, a1 = -0.38F, head = a0 + (a1 - a0) * sweep, tail = Math.min(a0, head + 1.3F);
        out.submitCustomGeometry(ps, FxDraw.additive(FOUET), (p, b) -> {
            if (tail - head > 0.02F) {
                FxDraw.arc(b, p, c, fwd, up, R * 0.9F, R * 1.02F, tail, head, 14, FxDraw.col(0xFFFFFF, fade));
                FxDraw.arc(b, p, c, fwd, up, R * 0.8F, R * 1.08F, tail, head, 14, FxDraw.col(JardinsMobs.FEUILLE, 0.35F * fade));
            }
        });
        Vector3f tip = new Vector3f(fwd).mul(Mth.cos(a1) * R).add(new Vector3f(up).mul(Mth.sin(a1) * R)).add(c);
        float crack = Mth.clamp(1.0F - Math.abs(t - 2.8F) / 2.6F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            if (crack > 0) {
                FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.35F + 0.75F * crack, s.seed, FxDraw.col(0xFFFFFF, 0.9F * crack));
                FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.9F + 0.6F * crack, -s.seed, FxDraw.col(JardinsMobs.FEUILLE, 0.5F * crack));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 163L);
            float u = Math.max(0.0F, t - 2.5F);
            if (u <= 0) return;
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.07F, vy = 0.05F + rnd.nextFloat() * 0.08F;
                float y = tip.y + vy * u - 0.012F * u * u;
                frame4(b, p, cam, tip.x + Mth.cos(a) * sp * u, y, tip.z + Mth.sin(a) * sp * u, 0.14F + rnd.nextFloat() * 0.08F, rnd.nextInt(3), u * 0.5F + i,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Epine lancee : grosse epine courbe qui file pointe en avant, fine lueur de seve derriere elle. */
    private static void thornDart(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f tip = new Vector3f(s.dir).mul(0.3F), tail = new Vector3f(s.dir).mul(-0.38F);
        out.submitCustomGeometry(ps, FxDraw.translucent(EPINE), (p, b) -> strip(b, p, cam, tail, tip, 0.1F, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F, 0, FxDraw.col(JardinsMobs.FEUILLE, 0.35F));
            for (int i = 0; i < Math.min(5, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.2F - i * 0.03F, 0, FxDraw.col(JardinsMobs.FEUILLE, 0.3F * (1.0F - i / 5.0F)));
            }
        });
    }

    /**
     * Entrave : un fourre de ronces gagne le sol sous la cible (annonce), puis une couronne de tiges epineuses jaillit et
     * se recourbe sur elle, tient serre en ondulant, et rentre en terre.
     */
    private static void brambleSnare(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, R = s.radius;
        float pre = Mth.clamp(t / d, 0.0F, 1.0F), u = t - d, end = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float grow = 0.35F + 0.65F * FxDraw.ease(pre);
        out.submitCustomGeometry(ps, FxDraw.translucent(ENTRAVE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, R * 1.15F * grow, s.seed * 0.7F + t * 0.01F, FxDraw.colA(0xFFFFFF, (u < 0 ? 0.35F + 0.5F * pre : 1.0F) * end)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            if (u < 0) {
                float pulse = 0.5F + 0.5F * Mth.sin(t * 1.4F);
                FxDraw.ground(b, p, 0, 0.06F, 0, R * (1.25F - 0.25F * pre), s.seed, FxDraw.col(JardinsMobs.ROSE, (0.35F + 0.35F * pulse) * pre));
            } else if (u < 8) {
                FxDraw.ground(b, p, 0, 0.07F, 0, R * (1.0F + 0.12F * u), s.seed, FxDraw.col(JardinsMobs.FEUILLE, 0.7F * (1.0F - u / 8.0F)));
            }
        });
        if (u < 0) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(RONCES), (p, b) -> {
            Random rnd = new Random(s.seed * 167L);
            for (int i = 0; i < 13; i++) {
                boolean inner = i >= 9;
                float a = (inner ? (i - 9) / 4.0F : i / 9.0F) * Mth.TWO_PI + rnd.nextFloat() * 0.4F;
                float r = R * (inner ? 0.35F : 0.78F + rnd.nextFloat() * 0.18F);
                float lag = rnd.nextFloat() * 2.0F + (inner ? 2.0F : 0.0F), h0 = (inner ? 1.2F : 1.75F) + rnd.nextFloat() * 0.4F;
                int f = rnd.nextInt(4);
                float rise = FxDraw.ease(Mth.clamp((u - lag) / 3.0F, 0.0F, 1.0F)) * (1.0F + 0.12F * Mth.sin(Mth.clamp((u - lag) / 4.0F, 0.0F, 1.0F) * Mth.PI));
                float sink = 1.0F - end;
                float h = h0 * rise * (1.0F - sink) * (1.0F + 0.04F * Mth.sin(t * 0.5F + i));
                if (h > 0.03F) upright(b, p, cam, Mth.cos(a) * r, -0.15F - 0.5F * sink, Mth.sin(a) * r, h * 0.27F, h, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            if (u > 10) return;
            Random rnd = new Random(s.seed * 173L);
            float k = 1.0F - u / 10.0F;
            for (int i = 0; i < 9; i++) {
                float a = i / 9.0F * Mth.TWO_PI + rnd.nextFloat() * 0.5F, r = R * 0.8F + 0.05F * u;
                frame4(b, p, cam, Mth.cos(a) * r, 0.15F + 0.05F * u, Mth.sin(a) * r, 0.5F + 0.05F * u, i & 3, a, FxDraw.colA(0xFFFFFF, 0.85F * k * k));
            }
        });
    }

    /** Appel au sol : anneau vert qui part de ses mains plaquees au sol, terre soulevee. */
    private static void groundCall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, 0.3F + s.radius * g, s.seed, FxDraw.col(JardinsMobs.FEUILLE, 0.7F * k));
            FxDraw.ground(b, p, 0, 0.06F, 0, 0.2F + s.radius * 0.6F * g, -s.seed, FxDraw.col(JardinsMobs.ROSE, 0.4F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 179L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.25F + 0.06F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.12F + 0.02F * t, Mth.sin(a) * r, 0.35F + 0.04F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.8F * k * k));
            }
        });
    }

    /** Mort : la dryade se fane, feuilles brunies qui tombent en voletant, ronces seches couchees au sol. */
    private static void witherFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F), on = Mth.clamp(t / 6.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ENTRAVE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * (0.6F + 0.4F * on), s.seed, FxDraw.colA(0xC8A890, 0.9F * on * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 181L);
            for (int i = 0; i < 24; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.015F + rnd.nextFloat() * 0.03F, y0 = 0.4F + rnd.nextFloat() * 1.4F, vy = 0.02F + rnd.nextFloat() * 0.04F;
                float y = Math.max(0.03F, y0 + vy * t - 0.002F * t * t);
                float r = sp * t + 0.15F, sway = 0.15F * Mth.sin(t * 0.3F + i);
                int tint = i % 3 == 0 ? 0xFFFFFF : 0xD8A860;
                frame4(b, p, cam, Mth.cos(a) * r + sway, y, Mth.sin(a) * r, 0.14F + rnd.nextFloat() * 0.06F, rnd.nextInt(3), t * 0.12F + i, FxDraw.colA(tint, fade));
            }
        });
    }


    // ------------------------------------------------------------------------------------------ peintres : Libellame

    /** Sillage de la fauche : deux traits d'air turquoise au bout des ailes, qui s'etirent derriere elle et s'effacent. */
    private static void wingWake(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(SILLAGE), (p, b) -> {
            for (int sx = -1; sx <= 1; sx += 2) {
                Vector3f tip = new Vector3f(right).mul(sx * 0.95F);
                Vector3f tail = new Vector3f(tip).sub(new Vector3f(fwd).mul(1.6F + 0.15F * t));
                strip(b, p, cam, tail, tip, 0.07F, FxDraw.col(0xFFFFFF, 0.9F * k * k));
            }
            strip(b, p, cam, new Vector3f(fwd).mul(-1.3F), new Vector3f(fwd).mul(0.2F), 0.18F, FxDraw.col(JardinsMobs.EAU, 0.4F * k * k));
        });
    }

    /** Entaille : deux traits d'acier croises sur la cible, eclair blanc-turquoise. */
    private static void bladeCut(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F));
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(SILLAGE), (p, b) -> {
            for (int n = 0; n < 2; n++) {
                float tilt = n == 0 ? 0.55F : -0.55F, L = 0.9F * g;
                Vector3f d = new Vector3f(fwd).add(0, tilt, 0).normalize(L);
                strip(b, p, cam, new Vector3f(d).negate(), d, 0.09F, FxDraw.col(0xFFFFFF, k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F + 0.4F * g, s.seed, FxDraw.col(0xFFFFFF, 0.8F * k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F + 0.3F * g, -s.seed, FxDraw.col(JardinsMobs.EAU, 0.6F * k));
        });
    }

    /** Vibration des ailes : halo d'ailes floues qui palpite autour d'elle, de plus en plus vite, et etincelles d'acier. */
    private static void wingHum(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, on = Mth.clamp(t / 4.0F, 0.0F, 1.0F), off = Mth.clamp((s.life - t) / 3.0F, 0.0F, 1.0F), k = on * off;
        float yaw = s.yaw * Mth.DEG_TO_RAD, R = s.radius;
        Vector3f right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw)), fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            float flick = 0.6F + 0.4F * Mth.sin(t * (2.0F + t * 0.25F));
            for (int sx = -1; sx <= 1; sx += 2) {
                for (int n = 0; n < 3; n++) {
                    float a = (n - 1) * 0.5F + 0.3F * Mth.sin(t * 3.1F + n + sx);
                    Vector3f d = new Vector3f(right).mul(sx * Mth.cos(a)).add(0, Mth.sin(a), 0).mul(R * 0.6F);
                    FxDraw.billboard(b, p, cam, d.x, d.y, d.z, R * 0.55F, t + n, FxDraw.col(JardinsMobs.EAU, 0.3F * k * flick));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            float ph = (t * 0.35F) % 1.0F;
            FxDraw.ground(b, p, 0, -0.1F, 0, R * (0.6F + 0.8F * ph), s.seed, FxDraw.col(JardinsMobs.EAU, 0.6F * k * (1.0F - ph)));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            Random rnd = new Random(s.seed * 191L + (long) t);
            for (int i = 0; i < 3; i++) {
                float sx = rnd.nextBoolean() ? 1 : -1, r = R * (0.4F + rnd.nextFloat() * 0.6F);
                FxDraw.billboard(b, p, cam, right.x * sx * r - fwd.x * 0.2F, (rnd.nextFloat() - 0.3F) * 0.5F, right.z * sx * r - fwd.z * 0.2F,
                        0.15F + rnd.nextFloat() * 0.15F, rnd.nextFloat() * 6, FxDraw.col(0xFFFFFF, 0.8F * k));
            }
        });
    }

    /** Eclat de lame : fragment d'aile qui tournoie sur lui-meme, lueur turquoise et petite traine. */
    private static void bladeShard(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(JardinsMobs.EAU, 0.45F));
            for (int i = 0; i < Math.min(6, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.3F - i * 0.04F, 0, FxDraw.col(JardinsMobs.EAU, 0.35F * (1.0F - i / 6.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(LAME), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.42F, s.seed & 3, s.age * 0.9F, 0xFFFFFFFF));
    }

    /** Eclat qui touche : etincelle blanche et anneau turquoise. */
    private static void shardHit(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), g = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F + 0.6F * g, s.seed, FxDraw.col(0xFFFFFF, 0.9F * k)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.2F + 0.7F * g, 0, FxDraw.col(JardinsMobs.EAU, 0.7F * k)));
    }

    /**
     * Pique : un cercle turquoise se resserre sur la cible avec une mire (annonce) ; a l'impact, etoile de fissures, onde
     * turquoise, mottes et feuilles soufflees.
     */
    private static void stingDive(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, R = s.radius, u = t - d;
        float pre = Mth.clamp(t / d, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            if (u < 0) {
                float pulse = 0.6F + 0.4F * Mth.sin(t * 1.6F);
                FxDraw.ground(b, p, 0, 0.06F, 0, R * (1.6F - 0.6F * pre), s.seed, FxDraw.col(JardinsMobs.EAU, 0.7F * pre * pulse));
                FxDraw.ground(b, p, 0, 0.07F, 0, R * 0.35F, -s.seed, FxDraw.col(0xFFFFFF, 0.5F * pre));
            } else {
                float g = FxDraw.ease(Mth.clamp(u / 7.0F, 0.0F, 1.0F)), k = Mth.clamp(1.0F - u / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, 0, 0.08F, 0, R * (0.5F + 1.3F * g), s.seed, FxDraw.col(JardinsMobs.EAU, 0.85F * k));
                FxDraw.ground(b, p, 0, 0.09F, 0, R * (0.3F + 0.8F * g), -s.seed, FxDraw.col(0xFFFFFF, 0.6F * k));
            }
        });
        if (u < 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(SILLAGE), (p, b) -> {
                for (int n = 0; n < 4; n++) {
                    float a = n * Mth.HALF_PI + t * 0.05F, r0 = R * (1.05F - 0.25F * pre), r1 = r0 + 0.45F;
                    strip(b, p, cam, new Vector3f(Mth.cos(a) * r1, 0.08F, Mth.sin(a) * r1), new Vector3f(Mth.cos(a) * r0, 0.08F, Mth.sin(a) * r0), 0.05F,
                            FxDraw.col(0xFFFFFF, 0.7F * pre));
                }
            });
            return;
        }
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            float k = Mth.clamp(1.0F - u / 6.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.1F, 0, R * 1.1F, s.seed, FxDraw.col(0xFFFFFF, 0.9F * k));
            FxDraw.billboard(b, p, cam, 0, 0.4F, 0, 0.8F + 0.5F * (1 - k), s.seed, FxDraw.col(JardinsMobs.EAU, 0.8F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            if (u > 10) return;
            float k = 1.0F - u / 10.0F;
            Random rnd = new Random(s.seed * 193L);
            for (int i = 0; i < 6; i++) {
                float a = i / 6.0F * Mth.TWO_PI + rnd.nextFloat() * 0.5F, r = 0.3F + 0.09F * u;
                frame4(b, p, cam, Mth.cos(a) * r, 0.15F + 0.06F * u - 0.006F * u * u, Mth.sin(a) * r, 0.4F + 0.04F * u, i & 3, a, FxDraw.colA(0xFFFFFF, 0.85F * k * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FEUILLES), (p, b) -> {
            Random rnd = new Random(s.seed * 197L);
            for (int i = 0; i < 10; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.06F + rnd.nextFloat() * 0.06F, vy = 0.1F + rnd.nextFloat() * 0.1F;
                float y = 0.1F + vy * u - 0.01F * u * u;
                if (y < 0) continue;
                frame4(b, p, cam, Mth.cos(a) * sp * u, y, Mth.sin(a) * sp * u, 0.14F, rnd.nextInt(3), u * 0.4F + i, 0xFFFFFFFF);
            }
        });
    }

    /** Mort : les ailes se brisent, eclats d'acier qui tombent en tournoyant et luisent. */
    private static void wingShatter(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(LAME), (p, b) -> {
            Random rnd = new Random(s.seed * 199L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + rnd.nextFloat() * 0.05F, vy = 0.06F + rnd.nextFloat() * 0.08F;
                float y = Math.max(-0.55F, vy * t - 0.008F * t * t);
                frame4(b, p, cam, Mth.cos(a) * sp * t, y, Mth.sin(a) * sp * t, 0.18F + rnd.nextFloat() * 0.12F, rnd.nextInt(4),
                        y > -0.55F ? t * (0.4F + rnd.nextFloat() * 0.4F) : i, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            float k = Mth.clamp(1.0F - t / 8.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F + 0.8F * (1 - k), s.seed, FxDraw.col(JardinsMobs.EAU, 0.8F * k));
        });
    }


    // ------------------------------------------------------------------------------------------ peintres : Mantaflore

    /** Coup de faux : un croissant nacre qui descend en diagonale (droite ou gauche), traine fuchsia, petales arraches. */
    private static void scytheArc(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, side = s.delay == 0 ? 1.0F : -1.0F;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c = new Vector3f(fwd).mul(-0.6F);
        Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(0, 1, 0).add(new Vector3f(right).mul(0.7F * side)).normalize();
        float a0 = 1.7F, a1 = -0.6F, end = a0 + (a1 - a0) * sweep;
        out.submitCustomGeometry(ps, FxDraw.additive(FAUX), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.6F, s.radius, end, a0, 12, FxDraw.col(0xFFFFFF, fade));
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.55F, s.radius * 1.05F, end, a0, 12, FxDraw.col(JardinsMobs.AZALEE, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALES), (p, b) -> {
            float u = Math.max(0.0F, t - 1.5F);
            if (u <= 0) return;
            Random rnd = new Random(s.seed * 211L);
            Vector3f tip = new Vector3f(e1).mul(Mth.cos(a1) * s.radius).add(new Vector3f(e2).mul(Mth.sin(a1) * s.radius)).add(c);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.04F + rnd.nextFloat() * 0.06F, vy = 0.05F + rnd.nextFloat() * 0.07F;
                frame4(b, p, cam, tip.x + Mth.cos(a) * sp * u, tip.y + 0.3F + vy * u - 0.01F * u * u, tip.z + Mth.sin(a) * sp * u,
                        0.13F + rnd.nextFloat() * 0.06F, rnd.nextInt(3), u * 0.5F + i, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Petale tranchant : petale nacre qui tournoie a plat en filant, fine lueur rose derriere lui. */
    private static void petalShot(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.4F, 0, FxDraw.col(JardinsMobs.AZALEE, 0.35F));
            for (int i = 0; i < Math.min(5, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.25F - i * 0.04F, 0, FxDraw.col(JardinsMobs.AZALEE, 0.3F * (1.0F - i / 5.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALES), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.32F, s.seed % 3, s.age * 1.1F, 0xFFFFFFFF));
    }

    /** Eclosion : une grande orchidee s'ouvre au sol sous elle, onde rose, petales souffles tout autour. */
    private static void bloomFlower(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius, open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FLEUR), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, R * (0.3F + 0.8F * open), s.yaw * Mth.DEG_TO_RAD + t * 0.02F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            float g = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), k = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.07F, 0, R * (0.5F + 1.6F * g), s.seed, FxDraw.col(JardinsMobs.AZALEE, 0.8F * k));
            FxDraw.ground(b, p, 0, 0.08F, 0, R * (0.3F + 1.0F * g), -s.seed, FxDraw.col(0xFFFFFF, 0.5F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALES), (p, b) -> {
            Random rnd = new Random(s.seed * 223L);
            for (int i = 0; i < 20; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.08F + rnd.nextFloat() * 0.1F, vy = 0.06F + rnd.nextFloat() * 0.1F;
                float y = 0.6F + vy * t - 0.006F * t * t;
                if (y < 0.05F) continue;
                frame4(b, p, cam, Mth.cos(a) * (0.4F + sp * t), y, Mth.sin(a) * (0.4F + sp * t), 0.14F + rnd.nextFloat() * 0.08F, rnd.nextInt(3),
                        t * 0.4F + i, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Saisie : les deux faux se referment en X devant elle, eclair blanc-rose. */
    private static void grabSnap(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, close = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(FAUX), (p, b) -> {
            for (int k = -1; k <= 1; k += 2) {
                Vector3f c = new Vector3f(right).mul(k * 0.9F);
                Vector3f e1 = new Vector3f(right).mul(-k), e2 = new Vector3f(fwd);
                float a1 = 1.4F * close;
                FxDraw.arc(b, p, c, e1, e2, s.radius * 0.55F, s.radius * 0.9F, -0.2F, a1, 10, FxDraw.col(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECLAT), (p, b) -> {
            float k = Mth.clamp(1.0F - Math.abs(t - 2.0F) / 4.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, fwd.x * 0.6F, 0, fwd.z * 0.6F, 0.5F + 0.6F * k, s.seed, FxDraw.col(0xFFFFFF, 0.9F * k));
            FxDraw.billboard(b, p, cam, fwd.x * 0.6F, 0, fwd.z * 0.6F, 1.0F + 0.4F * k, -s.seed, FxDraw.col(JardinsMobs.AZALEE, 0.6F * k));
        });
    }

    /** Mort : la fleur se fane, petales qui tombent en voletant. */
    private static void petalFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALES), (p, b) -> {
            Random rnd = new Random(s.seed * 227L);
            for (int i = 0; i < 22; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.015F + rnd.nextFloat() * 0.03F, y0 = 0.3F + rnd.nextFloat() * 1.2F, vy = 0.02F + rnd.nextFloat() * 0.04F;
                float y = Math.max(0.03F, y0 + vy * t - 0.002F * t * t);
                float r = sp * t + 0.15F, sway = 0.15F * Mth.sin(t * 0.3F + i);
                frame4(b, p, cam, Mth.cos(a) * r + sway, y, Mth.sin(a) * r, 0.13F + rnd.nextFloat() * 0.06F, rnd.nextInt(4), t * 0.12F + i,
                        FxDraw.colA(i % 3 == 0 ? 0xE8C8D8 : 0xFFFFFF, fade));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Fontainier

    /**
     * Jet d'eau : de la gueule du mascaron, un jet tendu qui s'allonge vite jusqu'a sa portee en s'affaissant un peu,
     * gerbe de gouttes au bout, brume claire autour.
     */
    private static void waterJet(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius, grow = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
        int n = 8;
        Vector3f[] pts = new Vector3f[n + 1];
        for (int i = 0; i <= n; i++) {
            float u = i / (float) n * grow, wob = 0.05F * Mth.sin(t * 2.1F + i * 1.3F);
            pts[i] = new Vector3f(fwd).mul(u * R).add(0, -0.9F * u * u + wob, 0);
        }
        out.submitCustomGeometry(ps, FxDraw.additive(JET), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float u0 = i / (float) n, u1 = (i + 1) / (float) n;
                for (int k = 0; k < 2; k++) {
                    float w0 = (k == 0 ? 0.22F : 0.42F) * (0.5F + u0), w1 = (k == 0 ? 0.22F : 0.42F) * (0.5F + u1);
                    FxDraw.ribbon(b, p, cam, pts[i], pts[i + 1], w0, w1, u0, u1,
                            FxDraw.col(k == 0 ? 0xFFFFFF : JardinsMobs.EAU, (k == 0 ? 1.0F : 0.5F) * fade), FxDraw.col(k == 0 ? 0xFFFFFF : JardinsMobs.EAU, (k == 0 ? 1.0F : 0.5F) * fade));
                }
            }
        });
        Vector3f tip = pts[n];
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 311L + (int) t);
            for (int i = 0; i < 10; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = 0.2F + rnd.nextFloat() * 0.6F;
                frame4(b, p, cam, tip.x + fwd.x * r * 0.5F + Mth.cos(a) * r * 0.5F, tip.y + Mth.sin(a) * r * 0.6F + 0.2F, tip.z + fwd.z * r * 0.5F + Mth.sin(a) * r * 0.5F,
                        0.12F + rnd.nextFloat() * 0.16F, 1 + rnd.nextInt(3), a, FxDraw.colA(0xFFFFFF, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(0xDFFFFF, 0.6F * fade));
            FxDraw.billboard(b, p, cam, tip.x, tip.y + 0.1F, tip.z, 1.0F * grow, s.seed, FxDraw.col(JardinsMobs.EAU, 0.45F * fade));
        });
    }

    /**
     * Geyser : cercle d'alerte qui se resserre au sol et sol qui bouillonne, puis colonne d'eau qui jaillit d'un coup
     * (deux couches qui tournent), couronne d'eclaboussures au pied et gouttes qui retombent.
     */
    private static void geyserBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), R = s.radius;
        if (t < d) {
            float u = t / d, pulse = 0.75F + 0.25F * Mth.sin(t * 1.4F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.06F, 0, R * (1.6F - 0.6F * u), s.seed * 0.3F, FxDraw.col(JardinsMobs.EAU, (0.35F + 0.5F * u) * pulse));
                FxDraw.ground(b, p, 0, 0.07F, 0, R, 0, FxDraw.col(0xFFFFFF, 0.25F + 0.35F * u));
            });
            out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
                Random rnd = new Random(s.seed * 97L + (int) (t / 2));
                int k = 2 + (int) (6 * u);
                for (int i = 0; i < k; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI, r = R * Mth.sqrt(rnd.nextFloat()) * 0.8F;
                    frame4(b, p, cam, Mth.cos(a) * r, 0.08F + rnd.nextFloat() * 0.15F, Mth.sin(a) * r, 0.1F + 0.08F * u, 3, a, FxDraw.colA(0xFFFFFF, 0.8F));
                }
            });
            return;
        }
        float e = t - d, rise = FxDraw.ease(Mth.clamp(e / 2.5F, 0.0F, 1.0F)), fall = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float H = (2.4F + R) * rise * (0.55F + 0.45F * fall), w = R * 0.42F * (1.0F + 0.25F * (1 - fall));
        out.submitCustomGeometry(ps, FxDraw.additive(GEYSER), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, w, H, 12, 0.0F, FxDraw.col(0xFFFFFF, 0.95F * fall));
            FxDraw.cylinder(b, p, 0, 0, 0, w * 1.35F, H * 0.85F, 12, 0.0F, FxDraw.col(JardinsMobs.EAU, 0.55F * fall));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(ECUME), (p, b) -> {
            float g = FxDraw.ease(Mth.clamp(e / 5.0F, 0.0F, 1.0F));
            FxDraw.ground(b, p, 0, 0.06F, 0, R * (0.6F + 0.9F * g), s.seed, FxDraw.col(0xFFFFFF, 0.9F * Mth.clamp(1.0F - e / 14.0F, 0.0F, 1.0F)));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + rnd.nextFloat() * 0.06F, vy = 0.18F + rnd.nextFloat() * 0.22F;
                float y = vy * e - 0.025F * e * e + H * 0.3F * rnd.nextFloat();
                if (y < 0.0F) continue;
                frame4(b, p, cam, Mth.cos(a) * (w + sp * e), y, Mth.sin(a) * (w + sp * e), 0.12F + rnd.nextFloat() * 0.14F, i % 3, e * 0.3F + i,
                        FxDraw.colA(0xFFFFFF, 0.95F * fall));
            }
            for (int i = 0; i < 8; i++) {                                                  // couronne au pied
                float a = i / 8.0F * Mth.TWO_PI + s.seed;
                frame4(b, p, cam, Mth.cos(a) * w * 1.3F, 0.15F, Mth.sin(a) * w * 1.3F, 0.32F * fall, 2, a, FxDraw.colA(0xFFFFFF, 0.8F * fall));
            }
        });
    }

    /** Raz : anneau d'eau qui deferle de ses pieds (ecume en crete, gerbes le long de la crete), puis s'etale et seche. */
    private static void tideRing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u) + 0.4F;
        float fade = t < d ? 1.0F : Mth.clamp(1.0F - (t - d) / Math.max(1.0F, s.life - d), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ECUME), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.07F, 0, r, s.seed * 0.4F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, 0.12F, 0, r * 0.94F, -s.seed * 0.4F + 1.0F, FxDraw.col(JardinsMobs.EAU, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(GEYSER), (p, b) ->                  // la vague elle-meme : un mur d'eau bas
                FxDraw.cylinder(b, p, 0, 0, 0, r * 0.93F, 0.75F * (1.0F - 0.5F * u) * fade, 28, 0.0F, FxDraw.col(0xE8FFFF, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            int n = 10 + (int) (s.radius * 3);
            for (int i = 0; i < n; i++) {
                float a = i / (float) n * Mth.TWO_PI + s.seed * 0.37F, hop = Mth.abs(Mth.sin(t * 0.5F + i * 1.9F));
                frame4(b, p, cam, Mth.cos(a) * r, 0.25F + 0.5F * hop, Mth.sin(a) * r, 0.2F + 0.1F * hop, 1 + i % 3, a + t * 0.1F,
                        FxDraw.colA(0xFFFFFF, 0.85F * fade));
            }
        });
    }

    /** Les poings de bronze frappent le sol : anneau d'ecume, gerbe d'eclaboussures et eclats de terre. */
    private static void fistSplash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, g = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(ECUME), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * (0.4F + 0.9F * g), s.seed, FxDraw.col(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 17L);
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.06F + rnd.nextFloat() * 0.08F, vy = 0.12F + rnd.nextFloat() * 0.14F;
                float y = vy * t - 0.02F * t * t;
                if (y < 0.0F) continue;
                frame4(b, p, cam, Mth.cos(a) * (0.3F + sp * t), y, Mth.sin(a) * (0.3F + sp * t), 0.12F + rnd.nextFloat() * 0.12F, i % 3, t * 0.4F + i,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(TERRE), (p, b) -> {
            Random rnd = new Random(s.seed * 19L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.06F, vy = 0.1F + rnd.nextFloat() * 0.1F;
                float y = vy * t - 0.025F * t * t;
                if (y < 0.0F) continue;
                frame4(b, p, cam, Mth.cos(a) * (0.2F + sp * t), y, Mth.sin(a) * (0.2F + sp * t), 0.1F + rnd.nextFloat() * 0.08F, rnd.nextInt(4), t + i,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Mort : la vasque se vide, une flaque d'eau s'etale avec des eclats de marbre, puis seche. */
    private static void fountainPuddle(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, g = FxDraw.ease(Mth.clamp(t / 14.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.3F + 0.7F * g), s.seed, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(ECUME), (p, b) -> {
            float k = Mth.clamp(1.0F - t / 20.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.4F + 0.8F * g), -s.seed, FxDraw.col(0xFFFFFF, 0.6F * k));
        });
    }
}
