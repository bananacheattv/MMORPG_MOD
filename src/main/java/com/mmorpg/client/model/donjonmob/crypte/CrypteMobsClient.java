package com.mmorpg.client.model.donjonmob.crypte;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.crypte.ChandeleurAnims;
import com.mmorpg.entity.donjonmob.crypte.ChandeleurEntity;
import com.mmorpg.entity.donjonmob.crypte.CrypteMobs;
import com.mmorpg.entity.donjonmob.crypte.FossoyeurAnims;
import com.mmorpg.entity.donjonmob.crypte.FossoyeurEntity;
import com.mmorpg.entity.donjonmob.crypte.MalletierAnims;
import com.mmorpg.entity.donjonmob.crypte.MalletierEntity;
import com.mmorpg.entity.donjonmob.crypte.MousserainAnims;
import com.mmorpg.entity.donjonmob.crypte.MousserainEntity;
import com.mmorpg.entity.donjonmob.crypte.RatelierAnims;
import com.mmorpg.entity.donjonmob.crypte.RatelierEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Crypte Gobeline : rendus, couches de modele et peintres des zones. */
public final class CrypteMobsClient {
    private static final Identifier FISSURE = tex("fissure"), ONDE = tex("onde"), TAPIS = tex("tapis"), LUEUR = tex("lueur_spores"),
            NUAGE = tex("nuage"), VOILE = tex("voile"),
            RATS = tex("rats"), TRAINEE = tex("trainee"), CROCS = tex("crocs"),
            GRIFFES = tex("griffes"), FLAQUE = tex("flaque"), LUEUR_CIRE = tex("lueur_cire"), FLAMMES = tex("flammes"), FUMEE = tex("fumee"),
            GOUTTE = tex("goutte_cire"),
            LANGUE = tex("langue"), PIECE = tex("piece"), TAS_PIECES = tex("tas_pieces"),
            MOTTES = tex("mottes"), SILLON = tex("sillon"), TROU = tex("trou");

    private CrypteMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/crypte_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(CrypteMobs.MOUSSERAIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MousserainModel.LAYER), MousserainModel.animations(), MousserainAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "mousserain", MousserainAnims.COUNT, 0.9F, MousserainEntity.RENDER_SCALE));
        MobFxStyles.hazard(MousserainEntity.STYLE_FISSURE, CrypteMobsClient::slabCrack);
        MobFxStyles.hazard(MousserainEntity.STYLE_ONDE, CrypteMobsClient::rubbleWave);
        MobFxStyles.hazard(MousserainEntity.STYLE_REMPART, CrypteMobsClient::rampart);
        MobFxStyles.hazard(MousserainEntity.STYLE_TAPIS, CrypteMobsClient::sporeCarpet);
        MobFxStyles.hazard(MousserainEntity.STYLE_NUAGE, CrypteMobsClient::sporeCloud);
        event.registerEntityRenderer(CrypteMobs.RATELIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RatelierModel.LAYER), RatelierModel.animations(), RatelierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "ratelier", RatelierAnims.COUNT, 0.6F, RatelierEntity.RENDER_SCALE));
        MobFxStyles.hazard(RatelierEntity.STYLE_CROCS, CrypteMobsClient::bite);
        MobFxStyles.hazard(RatelierEntity.STYLE_TRAINEE, CrypteMobsClient::verminTrail);
        MobFxStyles.hazard(RatelierEntity.STYLE_HORDE, CrypteMobsClient::ratHorde);
        event.registerEntityRenderer(CrypteMobs.CHANDELEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChandeleurModel.LAYER), ChandeleurModel.animations(), ChandeleurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "chandeleur", ChandeleurAnims.COUNT, 0.7F, ChandeleurEntity.RENDER_SCALE));
        MobFxStyles.hazard(ChandeleurEntity.STYLE_GRIFFE, CrypteMobsClient::clawSlash);
        MobFxStyles.shot(ChandeleurEntity.STYLE_JET, CrypteMobsClient::waxBlob);
        MobFxStyles.hazard(ChandeleurEntity.STYLE_FLAQUE, CrypteMobsClient::waxPool);
        MobFxStyles.hazard(ChandeleurEntity.STYLE_TENEBRES, CrypteMobsClient::snuffDark);
        MobFxStyles.hazard(ChandeleurEntity.STYLE_EMBRASE, CrypteMobsClient::fireRing);
        event.registerEntityRenderer(CrypteMobs.MALLETIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MalletierModel.LAYER), MalletierModel.animations(), MalletierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "yeux", 0.3F),
                "malletier", MalletierAnims.COUNT, 0.6F, MalletierEntity.RENDER_SCALE));
        MobFxStyles.hazard(MalletierEntity.STYLE_CLAQUE, CrypteMobsClient::bite);
        MobFxStyles.hazard(MalletierEntity.STYLE_LANGUE, CrypteMobsClient::tongue);
        MobFxStyles.shot(MalletierEntity.STYLE_PIECE, CrypteMobsClient::coin);
        MobFxStyles.hazard(MalletierEntity.STYLE_CHUTE, CrypteMobsClient::coinDrop);
        MobFxStyles.hazard(MalletierEntity.STYLE_TAS, CrypteMobsClient::coinPile);
        event.registerEntityRenderer(CrypteMobs.FOSSOYEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(FossoyeurModel.LAYER), FossoyeurModel.animations(), FossoyeurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "fossoyeur", FossoyeurAnims.COUNT, 0.7F, FossoyeurEntity.RENDER_SCALE));
        MobFxStyles.hazard(FossoyeurEntity.STYLE_TERRE, CrypteMobsClient::dirtFan);
        MobFxStyles.hazard(FossoyeurEntity.STYLE_GONG, CrypteMobsClient::shovelGong);
        MobFxStyles.hazard(FossoyeurEntity.STYLE_SILLON, CrypteMobsClient::furrow);
        MobFxStyles.hazard(FossoyeurEntity.STYLE_ERUPTION, CrypteMobsClient::eruption);
        MobFxStyles.hazard(FossoyeurEntity.STYLE_TROU, CrypteMobsClient::burrowHole);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(MousserainModel.LAYER, MousserainModel::createBodyLayer);
        event.registerLayerDefinition(RatelierModel.LAYER, RatelierModel::createBodyLayer);
        event.registerLayerDefinition(ChandeleurModel.LAYER, ChandeleurModel::createBodyLayer);
        event.registerLayerDefinition(MalletierModel.LAYER, MalletierModel::createBodyLayer);
        event.registerLayerDefinition(FossoyeurModel.LAYER, FossoyeurModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ peintres : Mousserain

    /** Dalle fendue sous l'epee : la faille s'ouvre en 3 ticks, luit vert pale, puis s'eteint et reste en creux sombre. */
    private static void slabCrack(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float glow = Mth.clamp(1.0F - t / 22.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * open, rot, FxDraw.colA(0x000000, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, rot, FxDraw.col(CrypteMobs.PALE, (0.15F + 0.85F * glow) * fade)));
        float flash = Mth.clamp(1.0F - t / 7.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.4F, 0, FxDraw.col(CrypteMobs.SPORE, 0.5F * flash));
            FxDraw.billboard(b, p, cam, 0, 0.3F, 0, 1.1F, 0, FxDraw.col(0xFFF6D8, 0.6F * flash));
        });
    }

    /**
     * Onde de gravats : un anneau de dalles soulevees court au sol jusqu'au rayon (en {@code delay} ticks), en se soulevant
     * un peu au passage, puis retombe et s'efface ; un liseré de poussiere luit a son front.
     */
    private static void rubbleWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay);
        float u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u) + 0.4F;
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / (s.life - d), 0.0F, 1.0F);
        float lift = t <= d ? 0.08F + 0.06F * Mth.sin(t * 1.3F) : 0.04F;
        out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, lift, 0, r, s.seed * 0.37F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        if (t <= d + 2) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.02F, 0, FxDraw.col(CrypteMobs.PALE, 0.45F * (1.0F - u * 0.5F)));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.84F, 0.5F * (1.0F - u * 0.6F), 28, 0, FxDraw.col(CrypteMobs.MOUSSE, 0.35F * (1.0F - u)));
        });
    }

    /**
     * Rempart : un voile de lueur verte, courbe, se dresse devant la dalle tant qu'elle encaisse (lisible de loin : « on ne
     * passe pas de face ») ; il palpite, des runes de spores y montent, et il se dissout a la charge.
     */
    private static void rampart(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age;
        float in = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), outA = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float a = in * outA * (0.75F + 0.25F * Mth.sin(t * 0.9F));
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(VOILE), (p, b) -> {
            // voile : un arc vertical devant lui (de -60 a +60 deg), 2,4 blocs de haut, qui ondule un peu
            float r = 1.3F, hgt = 2.4F * in;
            for (int i = 0; i < 14; i++) {
                float a0 = -1.05F + 2.1F * i / 14, a1 = -1.05F + 2.1F * (i + 1) / 14;
                float r0 = r + 0.05F * Mth.sin(t * 0.8F + i), r1 = r + 0.05F * Mth.sin(t * 0.8F + i + 1);
                Vector3f p0 = new Vector3f(fwd).mul(Mth.cos(a0) * r0).add(new Vector3f(right).mul(Mth.sin(a0) * r0));
                Vector3f p1 = new Vector3f(fwd).mul(Mth.cos(a1) * r1).add(new Vector3f(right).mul(Mth.sin(a1) * r1));
                float u0 = (float) i / 14, u1 = (float) (i + 1) / 14;
                FxDraw.quad(b, p, new Vector3f(p0.x, 0.02F, p0.z), new Vector3f(p1.x, 0.02F, p1.z), new Vector3f(p1.x, hgt, p1.z),
                        new Vector3f(p0.x, hgt, p0.z), u0, 1, u1, 0, FxDraw.col(0xFFFFFF, 0.95F * a));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, fwd.x * 1.1F, 0.05F, fwd.z * 1.1F, 1.5F, 0, FxDraw.col(CrypteMobs.SPORE, 0.5F * a)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RUNES), (p, b) -> {
            Vector3f c = new Vector3f(fwd).mul(1.3F).add(0, 1.15F, 0);
            Vector3f up = new Vector3f(0, 1, 0);
            FxDraw.arc(b, p, c, right, up, 0.0F, 0.9F, 0, Mth.TWO_PI, 24, FxDraw.col(CrypteMobs.PALE, 0.55F * a));
        });
        Random rnd = new Random(s.seed * 17L);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 9; i++) {
                float ang = (rnd.nextFloat() - 0.5F) * 1.8F, sp = 0.05F + rnd.nextFloat() * 0.04F, ph = rnd.nextFloat() * 30;
                float y = ((t * sp * 10 + ph) % 30) / 30.0F * 2.4F;
                float x = fwd.x * Mth.cos(ang) * 1.22F + right.x * Mth.sin(ang) * 1.22F, z = fwd.z * Mth.cos(ang) * 1.22F + right.z * Mth.sin(ang) * 1.22F;
                FxDraw.billboard(b, p, cam, x, y, z, 0.07F, 0, FxDraw.col(CrypteMobs.PALE, 0.9F * a * (1.0F - y / 2.4F)));
            }
        });
    }

    /**
     * Tapis de spores : la mousse s'etale du centre en 10 ticks (annonce), puis respire ; les pustules luisent en
     * palpitant et de petites bouffees montent du tapis ; il se resorbe a la fin.
     */
    private static void sporeCarpet(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / Math.max(1, s.delay), 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        float r = s.radius * (0.25F + 0.75F * grow) * (0.85F + 0.15F * fade);
        float pulse = 0.65F + 0.35F * Mth.sin(t * 0.35F);
        out.submitCustomGeometry(ps, FxDraw.translucent(TAPIS), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.08F, s.seed * 0.71F, FxDraw.colA(0x8C9C7E, 0.82F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.08F, s.seed * 0.71F, FxDraw.col(0xFFFFFF, (0.2F + 0.35F * pulse) * fade * grow)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.25F, 0, FxDraw.col(CrypteMobs.SPORE, 0.1F * pulse * fade)));
        Random rnd = new Random(s.seed * 7L);
        out.submitCustomGeometry(ps, FxDraw.translucent(NUAGE), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, rr = (float) Math.sqrt(rnd.nextFloat()) * r * 0.9F, ph = rnd.nextFloat() * 24.0F;
                int v = rnd.nextInt(4);
                float u = ((t + ph) % 24.0F) / 24.0F;
                if (t < s.delay) continue;
                float size = 0.25F + 0.45F * u, y = 0.15F + u * 1.1F;
                float al = Mth.sin(u * Mth.PI) * 0.55F * fade;
                FxDraw.billboardUV(b, p, cam, Mth.cos(ang) * rr, y, Mth.sin(ang) * rr, size, ph, v * 0.25F, 0, v * 0.25F + 0.25F, 1,
                        FxDraw.colA(0xFFFFFF, al), FxDraw.FULL);
            }
        });
    }

    /**
     * Nuage de spores au-dessus du Mousserain : une vingtaine de bouffees jaillissent des epaules, s'ecartent, gonflent et
     * retombent en pluie vers le tapis ; un eclair vert au premier instant.
     */
    private static void sporeCloud(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, life = s.life;
        Random rnd = new Random(s.seed * 13L);
        out.submitCustomGeometry(ps, FxDraw.translucent(NUAGE), (p, b) -> {
            for (int i = 0; i < 18; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, spd = 0.6F + rnd.nextFloat() * 0.6F, up = 0.3F + rnd.nextFloat() * 0.7F;
                float side = rnd.nextBoolean() ? 0.47F : -0.47F;
                int v = rnd.nextInt(4);
                float dl = rnd.nextFloat() * 4.0F, u = Mth.clamp((t - dl) / (life - dl), 0.0F, 1.0F);
                if (u <= 0) continue;
                float e = FxDraw.ease(Math.min(1.0F, u * 1.6F));
                float x = Mth.cos(ang) * s.radius * spd * e, z = Mth.sin(ang) * s.radius * spd * e + side * (1 - e);
                float y = up * e * 1.2F - u * u * 2.0F;
                float size = 0.25F + 0.5F * e;
                float al = (u < 0.1F ? u / 0.1F : 1.0F) * (1.0F - u) * 0.6F;
                FxDraw.billboardUV(b, p, cam, x, y, z, size, ang, v * 0.25F, 0, v * 0.25F + 0.25F, 1, FxDraw.colA(0xFFFFFF, al), FxDraw.FULL);
            }
        });
        float flash = Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0.47F, 0, 0, 0.8F, 0, FxDraw.col(CrypteMobs.PALE, 0.8F * flash));
            FxDraw.billboard(b, p, cam, -0.47F, 0, 0, 0.8F, 0, FxDraw.col(CrypteMobs.PALE, 0.8F * flash));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 2.4F, 0, FxDraw.col(CrypteMobs.SPORE, 0.35F * flash));
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Ratelier

    /** Morsure : deux rangees de crocs jaunis se referment d'un coup devant le museau (2 ticks), tremblent, et s'effacent. */
    private static void bite(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, close = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float gap = 0.42F * (1.0F - close) + 0.02F, size = s.radius;
        float shake = t > 2 && t < 6 ? Mth.sin(t * 5.0F) * 0.03F : 0.0F;
        Vector3f r = cam.transform(new Vector3f(1, 0, 0)).mul(size), u = cam.transform(new Vector3f(0, 1, 0)).mul(size * 0.5F);
        int col = FxDraw.colA(0xFFFFFF, 0.95F * fade);
        out.submitCustomGeometry(ps, FxDraw.translucent(CROCS), (p, b) -> {
            float y0 = 0.35F + gap + shake, y1 = 0.35F - gap - shake;
            // machoire du haut (crocs vers le bas), machoire du bas (retournee)
            FxDraw.quad(b, p, new Vector3f(-r.x, y0 + u.y * 2, -r.z), new Vector3f(r.x, y0 + u.y * 2, r.z), new Vector3f(r.x, y0, r.z),
                    new Vector3f(-r.x, y0, -r.z), 0, 0, 1, 1, col);
            FxDraw.quad(b, p, new Vector3f(-r.x, y1 - u.y * 2, -r.z), new Vector3f(r.x, y1 - u.y * 2, r.z), new Vector3f(r.x, y1, r.z),
                    new Vector3f(-r.x, y1, -r.z), 0, 0, 1, 1, col);
        });
        float flash = Mth.clamp((t - 1.5F) / 1.0F, 0.0F, 1.0F) * Mth.clamp((5.0F - t) / 3.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.35F, 0, 0.6F, 0, FxDraw.col(0xFF6A50, 0.5F * flash)));
    }

    /** Trainee de la ruee : griffures et crasse au sol dans le sens de la course, qui s'estompent. */
    private static void verminTrail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, in = Mth.clamp(t / 3.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 30.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.decal(TRAINEE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.02F, 0, s.radius * (0.7F + 0.3F * in), rot + (s.seed % 7) * 0.05F, FxDraw.colA(0x000000, 0.75F * fade * in)));
    }

    /**
     * Horde de rats : une trentaine de rats de profil courent le long de la ligne (yRot) au rythme des points d'impact, en
     * file qui s'evase, chacun avec son pas, son ecart et son petit saut ; ils filent au-dela du bout et s'evanouissent.
     * Rendu « cylindrique » : chaque rat tourne vers la camera autour de la verticale, et se retourne s'il court vers la gauche
     * de l'ecran.
     */
    private static void ratHorde(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        Vector3f camR = cam.transform(new Vector3f(1, 0, 0));
        float rx = camR.x, rz = camR.z, rl = Mth.sqrt(rx * rx + rz * rz);
        if (rl < 1e-3) {
            rx = 1;
            rz = 0;
            rl = 1;
        }
        rx /= rl;
        rz /= rl;
        boolean flip = rx * dx + rz * dz < 0;
        float sx = rx, sz = rz;
        float speed = (float) com.mmorpg.entity.donjonmob.MobHazard.LINE_STEP;
        float fadeAll = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        Random rnd = new Random(s.seed * 41L);
        out.submitCustomGeometry(ps, FxDraw.translucent(RATS), (p, b) -> {
            for (int i = 0; i < 36; i++) {
                float lag = rnd.nextFloat() * 6.0F, side = (rnd.nextFloat() - 0.5F) * (0.6F + rnd.nextFloat() * 1.6F);
                float sp = speed * (0.85F + rnd.nextFloat() * 0.35F), sz0 = 0.34F + rnd.nextFloat() * 0.14F;
                int skin = rnd.nextInt(2) * 2;
                float ph = rnd.nextFloat() * 6.0F;
                float run = t - s.delay - lag;
                if (run <= 0) continue;
                float d = 0.6F + run * sp;
                float over = d - (s.radius + 1.5F);
                float a = fadeAll * (over > 0 ? Mth.clamp(1.0F - over / 1.5F, 0.0F, 1.0F) : 1.0F) * Mth.clamp(run / 1.5F, 0.0F, 1.0F);
                if (a <= 0) continue;
                float spread = side * Math.min(1.0F, d / 3.0F);
                float x = dx * d - dz * spread, z = dz * d + dx * spread;
                float hop = Math.abs(Mth.sin((t + ph) * 1.6F)) * 0.06F;
                int frame = ((int) ((t + ph) * 1.5F)) % 2 + skin;
                float u0 = frame * 0.25F, u1 = u0 + 0.25F;
                if (flip) {
                    float k = u0;
                    u0 = u1;
                    u1 = k;
                }
                float w = sz0, h = sz0 * 0.5F;
                FxDraw.quad(b, p, new Vector3f(x - sx * w, hop, z - sz * w), new Vector3f(x + sx * w, hop, z + sz * w),
                        new Vector3f(x + sx * w, hop + h * 2, z + sz * w), new Vector3f(x - sx * w, hop + h * 2, z - sz * w), u0, 1, u1, 0,
                        FxDraw.colA(0xFFFFFF, a));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.decal(TRAINEE), (p, b) -> {
            float head = Math.min(s.radius, Math.max(0, (t - s.delay) * speed));
            for (float d = 0.8F; d < head; d += 1.4F)
                FxDraw.ground(b, p, dx * d, 0.02F, dz * d, 1.0F, yaw, FxDraw.colA(0x000000, 0.45F * fadeAll));
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Chandeleur

    /** Langue de feu verticale tournee vers la camera (autour de la verticale), image f de la bande de 4. */
    private static void flame(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float rx, float rz, float x, float y, float z, float w, float h,
                              int f, int col) {
        float u0 = (f & 3) * 0.25F, u1 = u0 + 0.25F;
        FxDraw.quad(b, p, new Vector3f(x - rx * w, y, z - rz * w), new Vector3f(x + rx * w, y, z + rz * w), new Vector3f(x + rx * w, y + h, z + rz * w),
                new Vector3f(x - rx * w, y + h, z - rz * w), u0, 1, u1, 0, col);
    }

    /** Vecteur droit de la camera, a plat et norme : {x, z}. */
    private static float[] camRight(Quaternionf cam) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        return l < 1e-3 ? new float[]{1, 0} : new float[]{r.x / l, r.z / l};
    }

    /** Griffe : trois entailles de feu apparaissent d'un trait en diagonale devant lui, s'elargissent et s'eteignent. */
    private static void clawSlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float size = s.radius * (0.75F + 0.3F * open);
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size, 0.15F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.08F, 0.15F, FxDraw.col(CrypteMobs.BRAISE, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.3F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.35F * fade * (1.0F - open * 0.5F))));
    }

    /** Boule de cire fondue : goutte ivoire qui tourne, halo de chaleur et filet de cire qui coule derriere. */
    private static void waxBlob(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float spin = s.age * 0.4F, wob = 1.0F + 0.08F * Mth.sin(s.age * 1.7F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.26F * wob, spin, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.55F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.45F));
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 9);
            for (int i = 0; i < n; i++) {
                Vector3f h = s.trail.get(i);
                float k0 = 1.0F - i / (float) n, k1 = 1.0F - (i + 1) / (float) n;
                FxDraw.ribbon(b, p, cam, prev, h, 0.12F * k0, 0.12F * k1, 0, 1, FxDraw.col(CrypteMobs.FLAMME, 0.55F * k0), FxDraw.col(CrypteMobs.FLAMME, 0.55F * k1));
                prev = h;
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTE), (p, b) -> {
            int n = Math.min(s.trail.size(), 6);
            for (int i = 1; i < n; i += 2) {
                Vector3f h = s.trail.get(i);
                FxDraw.billboard(b, p, cam, h.x, h.y - i * 0.04F, h.z, 0.12F * (1.0F - i / 7.0F), spin + i, FxDraw.colA(0xFFFFFF, 0.9F));
            }
        });
    }

    /**
     * Flaque de cire : la cire s'etale d'un coup (5 ticks, bourrelet qui deborde puis revient), rougeoie au centre et dans
     * ses veines, de petites flammes y dansent ; elle fige (palit, s'eteint) avant de disparaitre.
     */
    private static void waxPool(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, spread = t < 5 ? FxDraw.ease(t / 5.0F) * 1.1F : t < 8 ? 1.1F - 0.033F * (t - 5) : 1.0F;
        float fade = Mth.clamp((s.life - t) / 18.0F, 0.0F, 1.0F), r = s.radius * spread, rot = s.seed * 0.9F;
        float heat = Mth.clamp(1.0F - t / (s.life * 0.8F), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.96F * fade)));
        float pulse = 0.75F + 0.25F * Mth.sin(t * 0.35F);
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR_CIRE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.045F, 0, r, rot, FxDraw.col(0xFFFFFF, (0.3F + 0.7F * heat) * pulse * fade)));
        float[] cr = camRight(cam);
        Random rnd = new Random(s.seed * 29L);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            for (int i = 0; i < 7; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, d = (0.15F + rnd.nextFloat() * 0.6F) * r, ph = rnd.nextFloat() * 10;
                float life = heat * (0.6F + 0.4F * Mth.sin(t * 0.5F + ph));
                if (life <= 0.05F) continue;
                float h = (0.35F + 0.25F * rnd.nextFloat()) * life;
                flame(b, p, cr[0], cr[1], Mth.cos(ang) * d, 0.02F, Mth.sin(ang) * d, h * 0.3F, h, (int) (t * 0.7F + ph), FxDraw.col(0xFFFFFF, 0.9F * fade));
            }
        });
    }

    /**
     * Extinction : le noir tombe autour de lui. Une nappe d'ombre s'etend au sol, des volutes de fumee noire montent des
     * meches et tournent lentement autour de lui comme un rideau ; tout se dechire a l'embrasement.
     */
    private static void snuffDark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, in = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), outA = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F), a = in * outA;
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.02F, 0, s.radius * (0.5F + 0.5F * in), 0, FxDraw.colA(0x000000, 0.9F * a));
            FxDraw.ground(b, p, 0, 0.025F, 0, s.radius * 0.6F, 0, FxDraw.colA(0x000000, 0.7F * a));
        });
        Random rnd = new Random(s.seed * 31L);
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            for (int i = 0; i < 26; i++) {
                float ang0 = rnd.nextFloat() * Mth.TWO_PI, rad = 0.6F + rnd.nextFloat() * 2.4F, sp = 0.02F + rnd.nextFloat() * 0.03F;
                float y0 = rnd.nextFloat() * 2.6F, rise = 0.02F + rnd.nextFloat() * 0.02F, size = 0.7F + rnd.nextFloat() * 0.7F;
                int v = rnd.nextInt(4);
                float dl = rnd.nextFloat() * 6.0F, u = Mth.clamp((t - dl) / 6.0F, 0.0F, 1.0F);
                if (u <= 0) continue;
                float ang = ang0 + t * sp, rr = rad * (0.4F + 0.6F * FxDraw.ease(u));
                float y = (y0 + t * rise) % 2.8F + 0.1F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(ang) * rr, y, Mth.sin(ang) * rr, size, ang * 2, v * 0.25F, 0, v * 0.25F + 0.25F, 1,
                        FxDraw.colA(0x1A1814, 0.55F * a * u), FxDraw.FULL);
            }
        });
    }

    /**
     * Embrasement : toutes les flammes reviennent d'un coup ; un anneau de langues de feu deferle au sol jusqu'au rayon (en
     * {@code delay} ticks), haut a son front, puis retombe en braises et laisse un cercle roussi.
     */
    private static void fireRing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay);
        float u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u) + 0.5F;
        float after = t <= d ? 0.0F : Mth.clamp((t - d) / (s.life - d), 0.0F, 1.0F);
        float fadeEnd = 1.0F - after;
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.02F, 0, r * 1.05F, 0, FxDraw.colA(0x000000, 0.6F * fadeEnd)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.03F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.85F * fadeEnd));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.9F, 0.9F * (1.0F - after), 36, t * 0.05F, FxDraw.col(CrypteMobs.FLAMME, 0.4F * fadeEnd));
        });
        float flash = Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 1.9F, 0, 1.8F, 0, FxDraw.col(CrypteMobs.FLAMME, 0.9F * flash));
            FxDraw.ground(b, p, 0, 0.06F, 0, 3.5F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.6F * flash));
        });
        float[] cr = camRight(cam);
        Random rnd = new Random(s.seed * 37L);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMMES), (p, b) -> {
            int n = 64;
            for (int row = 0; row < 2; row++) {
                for (int i = 0; i < n; i++) {
                    float ang = Mth.TWO_PI * (i + rnd.nextFloat() * 0.7F) / n, ph = rnd.nextFloat() * 8, jit = (rnd.nextFloat() - 0.5F) * 0.35F;
                    float tall = row == 0 ? 1.2F + 0.9F * rnd.nextFloat() : 0.6F + 0.5F * rnd.nextFloat();
                    float h = tall * (t <= d ? 0.6F + 0.4F * u : 1.0F - after) * (0.85F + 0.15F * Mth.sin(t * 0.9F + ph));
                    if (h <= 0.05F) continue;
                    float rr = r + jit - row * 0.55F;
                    flame(b, p, cr[0], cr[1], Mth.cos(ang) * rr, -0.05F, Mth.sin(ang) * rr, h * 0.45F, h, (int) (t * 0.8F + ph),
                            FxDraw.col(0xFFFFFF, (row == 0 ? 0.95F : 0.7F) * fadeEnd));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 24; i++) {                                                // braises qui montent du front
                float ang = rnd.nextFloat() * Mth.TWO_PI, ph = rnd.nextFloat() * 20, sp = 0.05F + rnd.nextFloat() * 0.05F;
                float y = ((t + ph) * sp) % 1.8F, rr = r - 0.2F + rnd.nextFloat() * 0.4F;
                FxDraw.billboard(b, p, cam, Mth.cos(ang) * rr, y + 0.2F, Mth.sin(ang) * rr, 0.06F, 0, FxDraw.col(CrypteMobs.FLAMME, 0.9F * fadeEnd * (1 - y / 1.8F)));
            }
            FxDraw.ground(b, p, 0, 0.07F, 0, r * 1.15F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.18F * fadeEnd));
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Malletier

    /**
     * Langue : jaillit de la gueule jusqu'au rayon en 2 ticks (en ondulant), se tend, puis rentre ; si elle a attrape
     * quelque chose ({@code delay} = 1), le bout reste colle et revient lentement, comme s'il tirait.
     */
    private static void tongue(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        boolean caught = s.delay == 1;
        float ext = t < 2 ? FxDraw.ease(t / 2.0F) : t < 5 ? 1.0F : Mth.clamp(1.0F - (t - 5) / (caught ? 8.0F : 5.0F), 0.0F, 1.0F);
        if (ext <= 0.01F) return;
        float len = s.radius * ext;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = 12;
        Vector3f[] pts = new Vector3f[n + 1];
        for (int i = 0; i <= n; i++) {
            float u = (float) i / n, d = len * u;
            float wave = Mth.sin(u * 7.0F - t * 2.2F) * 0.12F * (1.0F - ext * 0.6F) * u;
            float sag = -0.18F * Mth.sin(u * Mth.PI) * (t > 4 ? 1.0F : 0.4F);
            pts[i] = new Vector3f(dx * d - dz * wave, sag, dz * d + dx * wave);
        }
        out.submitCustomGeometry(ps, FxDraw.translucent(LANGUE), (p, b) -> {
            // chapelet serre de pastilles de chair : lisible sous tous les angles
            int steps = Math.max(4, (int) (len / 0.06F));
            for (int k = 0; k <= steps; k++) {
                float u = (float) k / steps, f = u * n;
                int i = Math.min(n - 1, (int) f);
                float fr = f - i;
                Vector3f a = pts[i], c = pts[i + 1];
                float x = a.x + (c.x - a.x) * fr, y = a.y + (c.y - a.y) * fr, z = a.z + (c.z - a.z) * fr;
                float w = 0.14F - 0.05F * u;
                FxDraw.billboardUV(b, p, cam, x, y, z, w, k * 0.7F, 0.3F + (k % 3) * 0.1F, 0.2F, 0.45F + (k % 3) * 0.1F, 0.8F, 0xFFFFFFFF, FxDraw.FULL);
            }
            Vector3f tip = pts[n];
            FxDraw.billboardUV(b, p, cam, tip.x, tip.y, tip.z, 0.17F, t * 0.3F, 0.1F, 0.0F, 0.9F, 1.0F, 0xFFFFFFFF, FxDraw.FULL);
        });
        float flash = t > 1.5F && t < 4 ? 1.0F - Math.abs(t - 2.2F) / 1.8F : 0.0F;
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Vector3f tip = pts[n];
            FxDraw.billboard(b, p, cam, tip.x, tip.y, tip.z, 0.5F, 0, FxDraw.col(0xFF8A80, 0.45F * flash));
        });
    }

    /** Piece en vol : elle tourne sur elle-meme (disque qui s'amincit), luit et laisse un fil d'or. */
    private static void coin(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float spin = s.age * 0.9F + s.seed, k = Math.abs(Mth.cos(spin));
        out.submitCustomGeometry(ps, FxDraw.translucent(PIECE), (p, b) -> {
            Vector3f r = cam.transform(new Vector3f(1, 0, 0)).mul(0.14F * (0.15F + 0.85F * k));
            Vector3f u = cam.transform(new Vector3f(0, 1, 0)).mul(0.14F);
            FxDraw.quad(b, p, new Vector3f(-r.x - u.x, -r.y - u.y, -r.z - u.z), new Vector3f(r.x - u.x, r.y - u.y, r.z - u.z),
                    new Vector3f(r.x + u.x, r.y + u.y, r.z + u.z), new Vector3f(-r.x + u.x, -r.y + u.y, -r.z + u.z), 0, 1, 1, 0, 0xFFFFFFFF);
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F + 0.12F * k, 0, FxDraw.col(CrypteMobs.OR, 0.5F));
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 7);
            for (int i = 0; i < n; i++) {
                Vector3f h = s.trail.get(i);
                float k0 = 1.0F - i / (float) n, k1 = 1.0F - (i + 1) / (float) n;
                FxDraw.ribbon(b, p, cam, prev, h, 0.035F * k0, 0.035F * k1, 0, 1, FxDraw.col(CrypteMobs.OR, 0.7F * k0), FxDraw.col(CrypteMobs.OR, 0.7F * k1));
                prev = h;
            }
        });
    }

    /**
     * Point de chute d'une piece : un cercle dore se resserre jusqu'a l'impact (annonce lisible), puis eclat d'or et petite
     * onde au sol.
     */
    private static void coinDrop(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay);
        if (t < d) {
            float u = t / d, a = Mth.clamp(t / 3.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * (1.6F - 0.6F * u), t * 0.08F, FxDraw.col(CrypteMobs.OR, 0.55F * a));
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 0.9F, 0, FxDraw.col(CrypteMobs.OR, 0.25F * a * u));
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, s.radius * 0.8F, 0, FxDraw.col(CrypteMobs.BRAISE, 0.3F * a * u)));
            return;
        }
        float k = (t - d) / Math.max(1, s.life - d), fade = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.6F + 1.0F * k), 0, FxDraw.col(CrypteMobs.OR, 0.8F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.25F, 0, 0.7F * fade + 0.2F, 0, FxDraw.col(0xFFF0A0, 0.8F * fade)));
    }

    /** Pieces restees au sol : eparpillees a plat, quelques reflets qui scintillent, elles s'effacent a la fin. */
    private static void coinPile(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, in = Mth.clamp(t / 2.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.translucent(TAS_PIECES), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.8F + 0.2F * in), rot, FxDraw.colA(0xFFFFFF, fade)));
        Random rnd = new Random(s.seed * 43L);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < 4; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, rr = rnd.nextFloat() * s.radius * 0.8F, ph = rnd.nextFloat() * 30;
                float tw = Math.max(0.0F, Mth.sin((t + ph) * 0.3F));
                tw = tw * tw * tw * tw;
                if (tw > 0.05F) FxDraw.billboard(b, p, cam, Mth.cos(ang) * rr, 0.08F, Mth.sin(ang) * rr, 0.12F * tw, 0, FxDraw.col(0xFFF6C8, 0.9F * tw * fade));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Fossoyeur

    /** Motte de terre (images 0..2) ou os (3) de la bande, face camera. */
    private static void clod(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, float roll,
                             int f, int col) {
        float u0 = (f & 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    /**
     * Pelletee : une gerbe de mottes et d'os part en eventail devant lui, monte, retombe et roule ; un nuage de poussiere
     * brune suit et se depose.
     */
    private static void dirtFan(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        Random rnd = new Random(s.seed * 47L);
        out.submitCustomGeometry(ps, FxDraw.translucent(MOTTES), (p, b) -> {
            for (int i = 0; i < 26; i++) {
                float ang = yaw + (rnd.nextFloat() - 0.5F) * 1.1F, dist = s.radius * (0.35F + 0.65F * rnd.nextFloat());
                float up = 0.6F + rnd.nextFloat() * 0.9F, dur = 9.0F + rnd.nextFloat() * 5.0F, size = 0.08F + rnd.nextFloat() * 0.09F;
                int f = i % 7 == 0 ? 3 : rnd.nextInt(3);
                float u = Mth.clamp(t / dur, 0.0F, 1.0F);
                float d = dist * u, y = 4.0F * up * u * (1 - u) + (u >= 1 ? 0.02F : 0.0F);
                float x = -Mth.sin(ang) * d, z = Mth.cos(ang) * d;
                clod(b, p, cam, x, y + size * 0.6F, z, size, t * 0.4F * (u < 1 ? 1 : 0) + i, f, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float ang = yaw + (rnd.nextFloat() - 0.5F) * 1.0F, dist = s.radius * (0.2F + 0.75F * rnd.nextFloat());
                float dl = rnd.nextFloat() * 4.0F, u = Mth.clamp((t - dl) / 14.0F, 0.0F, 1.0F);
                if (u <= 0) continue;
                float e = FxDraw.ease(u), d = dist * e;
                float size = 0.35F + 0.6F * e;
                int v = rnd.nextInt(4);
                FxDraw.billboardUV(b, p, cam, -Mth.sin(ang) * d, 0.3F + 0.5F * e, Mth.cos(ang) * d, size, ang * 3, v * 0.25F, 0, v * 0.25F + 0.25F, 1,
                        FxDraw.colA(0xB08A60, 0.55F * (1 - u * 0.6F) * fade), FxDraw.FULL);
            }
        });
    }

    /**
     * Coup de pelle : eclair blanc sous le fer, deux anneaux d'onde qui filent au sol comme le son d'une cloche, la dalle
     * fendue qui reste.
     */
    private static void shovelGong(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, 1.3F, rot, FxDraw.colA(0x000000, 0.75F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 2; k++) {
                float u = Mth.clamp((t - k * 3.0F) / 10.0F, 0.0F, 1.0F);
                if (u <= 0 || u >= 1) continue;
                FxDraw.ground(b, p, 0, 0.05F + k * 0.01F, 0, 0.3F + s.radius * FxDraw.ease(u), 0, FxDraw.col(0xFFE6B0, 0.8F * (1 - u)));
                FxDraw.cylinder(b, p, 0, 0, 0, (0.3F + s.radius * FxDraw.ease(u)) * 0.92F, 0.35F * (1 - u), 28, 0, FxDraw.col(0xFFF6D8, 0.35F * (1 - u)));
            }
        });
        float flash = Mth.clamp(1.0F - t / 5.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0.25F, 0, 0.9F * (0.5F + flash), t * 0.2F, FxDraw.col(0xFFF6D8, 0.9F * flash));
            FxDraw.billboard(b, p, cam, 0, 0.25F, 0, 0.35F, 0, FxDraw.col(0xFFFFFF, flash));
        });
    }

    /**
     * Sillon : un bourrelet de terre retournee file au sol de son trou vers sa proie (atteint le bout en {@code delay}
     * ticks), une bouffee de poussiere a sa tete ; il reste, puis se tasse.
     */
    private static void furrow(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), yaw = s.yaw * Mth.DEG_TO_RAD;
        float head = s.radius * Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        if (head < 0.1F) return;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), w = 0.55F;
        out.submitCustomGeometry(ps, FxDraw.translucent(SILLON), (p, b) -> {
            for (float a0 = 0.3F; a0 < head; a0 += 1.0F) {
                float a1 = Math.min(head, a0 + 1.0F), v1 = (a1 - a0);
                float y0 = 0.03F, k = Mth.clamp((head - a0) / 1.5F, 0.0F, 1.0F);
                Vector3f p0 = new Vector3f(dx * a0 - dz * w, y0, dz * a0 + dx * w), p1 = new Vector3f(dx * a0 + dz * w, y0, dz * a0 - dx * w);
                Vector3f p2 = new Vector3f(dx * a1 + dz * w, y0, dz * a1 - dx * w), p3 = new Vector3f(dx * a1 - dz * w, y0, dz * a1 + dx * w);
                FxDraw.quad(b, p, p0, p1, p2, p3, 0, 0, 1, v1, FxDraw.colA(0xFFFFFF, fade * (0.6F + 0.4F * k)));
            }
        });
        if (t <= d + 1) {
            Random rnd = new Random(s.seed * 53L + (int) t);
            out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
                for (int i = 0; i < 3; i++) {
                    float off = rnd.nextFloat() * 0.6F, side = (rnd.nextFloat() - 0.5F) * 0.6F;
                    float x = dx * (head - off) - dz * side, z = dz * (head - off) + dx * side;
                    FxDraw.billboardUV(b, p, cam, x, 0.25F + rnd.nextFloat() * 0.2F, z, 0.4F + rnd.nextFloat() * 0.25F, rnd.nextFloat() * 6, i * 0.25F, 0,
                            i * 0.25F + 0.25F, 1, FxDraw.colA(0xA07E58, 0.6F), FxDraw.FULL);
                }
            });
            out.submitCustomGeometry(ps, FxDraw.translucent(MOTTES), (p, b) -> {
                for (int i = 0; i < 4; i++) {
                    float ph = (t * 0.7F + i * 0.8F) % 2.0F, h = ph * (2 - ph) * 0.3F;
                    float x = dx * head + (i - 1.5F) * 0.15F * dz, z = dz * head - (i - 1.5F) * 0.15F * dx;
                    clod(b, p, cam, x, 0.08F + h, z, 0.08F, t + i, i % 3, 0xFFFFFFFF);
                }
            });
        }
    }

    /**
     * Eruption : les dalles se fendent et tressautent en cercle a l'endroit annonce (de plus en plus fort), puis tout saute :
     * anneau de gravats souleve, mottes projetees, colonne de poussiere.
     */
    private static void eruption(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay);
        if (t < d) {
            float u = t / d, a = Mth.clamp(t / 4.0F, 0.0F, 1.0F), shake = (0.01F + 0.05F * u * u) * Mth.sin(t * 3.1F);
            out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.5F + 0.5F * u), s.seed * 0.3F, FxDraw.colA(0x000000, 0.8F * a)));
            out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F + Math.abs(shake), 0, s.radius * 0.9F, s.seed * 0.7F, FxDraw.colA(0xFFFFFF, 0.6F * u)));
            float pulse = 0.5F + 0.5F * Mth.sin(t * (0.6F + 1.4F * u));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(0xE0B070, (0.2F + 0.4F * u) * pulse * a)));
            return;
        }
        float k = Mth.clamp((t - d) / Math.max(1, s.life - d), 0.0F, 1.0F), fade = 1.0F - k;
        out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F + 0.35F * Mth.sin(Math.min(1.0F, k * 2.5F) * Mth.PI), 0, s.radius * (0.9F + 0.5F * k), s.seed * 0.7F,
                        FxDraw.colA(0xFFFFFF, fade)));
        Random rnd = new Random(s.seed * 59L);
        out.submitCustomGeometry(ps, FxDraw.translucent(MOTTES), (p, b) -> {
            for (int i = 0; i < 18; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, sp = 0.6F + rnd.nextFloat() * 1.6F, up = 1.0F + rnd.nextFloat() * 1.4F;
                float tt = (t - d) / 12.0F, x = Mth.cos(ang) * sp * tt, z = Mth.sin(ang) * sp * tt, y = up * 4 * tt * (1 - tt);
                if (tt > 1) continue;
                clod(b, p, cam, x, Math.max(0.05F, y), z, 0.09F + 0.05F * (i % 3), t * 0.5F + i, i % 5 == 0 ? 3 : i % 3, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, rr = rnd.nextFloat() * s.radius * 0.9F, up = 0.5F + rnd.nextFloat() * 2.2F;
                float e = FxDraw.ease(k);
                int v = i % 4;
                FxDraw.billboardUV(b, p, cam, Mth.cos(ang) * rr * (0.5F + e), 0.2F + up * e, Mth.sin(ang) * rr * (0.5F + e), 0.5F + 0.6F * e, ang * 2,
                        v * 0.25F, 0, v * 0.25F + 0.25F, 1, FxDraw.colA(0xA88560, 0.7F * fade), FxDraw.FULL);
            }
        });
    }

    /** Trou de terrier : terre retournee et fond noir ; il se comble a la fin. */
    private static void burrowHole(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, in = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.translucent(TROU), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, s.radius * (0.4F + 0.6F * in) * (0.6F + 0.4F * fade), rot, FxDraw.colA(0xFFFFFF, Math.min(1.0F, fade * 1.5F))));
    }
}
