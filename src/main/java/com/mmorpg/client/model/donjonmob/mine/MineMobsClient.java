package com.mmorpg.client.model.donjonmob.mine;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.mine.CristalopeAnims;
import com.mmorpg.entity.donjonmob.mine.CristalopeEntity;
import com.mmorpg.entity.donjonmob.mine.DrusierAnims;
import com.mmorpg.entity.donjonmob.mine.DrusierEntity;
import com.mmorpg.entity.donjonmob.mine.ChauvelameAnims;
import com.mmorpg.entity.donjonmob.mine.ChauvelameEntity;
import com.mmorpg.entity.donjonmob.mine.LanterneuxAnims;
import com.mmorpg.entity.donjonmob.mine.LanterneuxEntity;
import com.mmorpg.entity.donjonmob.mine.MineMobs;
import com.mmorpg.entity.donjonmob.mine.PicassierAnims;
import com.mmorpg.entity.donjonmob.mine.PicassierEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Mine d'Amethyste : rendus, couches de modele et peintres des tirs et des zones. */
public final class MineMobsClient {
    private static final Identifier CRISTAUX = tex("cristaux"), ROCHER = tex("rocher"), CERCLE = tex("cercle"), FISSURE = tex("fissure"),
            ECLAT = tex("eclat"), SILLON = tex("sillon"), TOILE = tex("toile"),
            FLAMME = tex("flamme"), RAYONS = tex("rayons"),
            LAME = tex("lame");

    private MineMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/mine_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(MineMobs.PICASSIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(PicassierModel.LAYER), PicassierModel.animations(), PicassierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "picassier", PicassierAnims.COUNT, 0.9F, PicassierEntity.RENDER_SCALE));
        MobFxStyles.hazard(PicassierEntity.STYLE_CRISTAUX, MineMobsClient::crystalLine);
        MobFxStyles.hazard(PicassierEntity.STYLE_ROCHER, MineMobsClient::fallingRock);
        MobFxStyles.hazard(PicassierEntity.STYLE_FISSURE, MineMobsClient::groundCrack);
        event.registerEntityRenderer(MineMobs.CRISTALOPE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CristalopeModel.LAYER), CristalopeModel.animations(), CristalopeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "cristalope", CristalopeAnims.COUNT, 0.7F, CristalopeEntity.RENDER_SCALE));
        MobFxStyles.shot(CristalopeEntity.STYLE_ECLAT, MineMobsClient::crystalShard);
        MobFxStyles.hazard(CristalopeEntity.STYLE_SILLON, MineMobsClient::rollTrack);
        MobFxStyles.hazard(CristalopeEntity.STYLE_COURONNE, MineMobsClient::crystalCrown);
        MobFxStyles.hazard(CristalopeEntity.STYLE_IMPACT, MineMobsClient::crashFlash);
        event.registerEntityRenderer(MineMobs.DRUSIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(DrusierModel.LAYER), DrusierModel.animations(), DrusierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "drusier", DrusierAnims.COUNT, 0.8F, DrusierEntity.RENDER_SCALE));
        MobFxStyles.shot(DrusierEntity.STYLE_ECLAT, MineMobsClient::crystalShard);
        MobFxStyles.shot(DrusierEntity.STYLE_BOULE, MineMobsClient::webBall);
        MobFxStyles.hazard(DrusierEntity.STYLE_TOILE, MineMobsClient::crystalWeb);
        MobFxStyles.hazard(DrusierEntity.STYLE_DRUSE, MineMobsClient::druseBurst);
        event.registerEntityRenderer(MineMobs.LANTERNEUX.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(LanterneuxModel.LAYER), LanterneuxModel.animations(), LanterneuxAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALERT, null, 0.0F),
                "lanterneux", LanterneuxAnims.COUNT, 0.5F, LanterneuxEntity.RENDER_SCALE));
        MobFxStyles.shot(LanterneuxEntity.STYLE_FOLLET, MineMobsClient::wisp);
        MobFxStyles.hazard(LanterneuxEntity.STYLE_ECLAIR, MineMobsClient::blindingFlash);
        MobFxStyles.hazard(LanterneuxEntity.STYLE_SOUFFLE, MineMobsClient::flameBreath);
        event.registerEntityRenderer(MineMobs.CHAUVELAME.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChauvelameModel.LAYER), ChauvelameModel.animations(), ChauvelameAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALERT, "tete", 0.4F),
                "chauvelame", ChauvelameAnims.COUNT, 0.5F, ChauvelameEntity.RENDER_SCALE));
        MobFxStyles.shot(ChauvelameEntity.STYLE_LAME, MineMobsClient::crescentBlade);
        MobFxStyles.hazard(ChauvelameEntity.STYLE_ONDE, MineMobsClient::resonanceWave);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(PicassierModel.LAYER, PicassierModel::createBodyLayer);
        event.registerLayerDefinition(CristalopeModel.LAYER, CristalopeModel::createBodyLayer);
        event.registerLayerDefinition(DrusierModel.LAYER, DrusierModel::createBodyLayer);
        event.registerLayerDefinition(LanterneuxModel.LAYER, LanterneuxModel::createBodyLayer);
        event.registerLayerDefinition(ChauvelameModel.LAYER, ChauvelameModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ peintres

    /** Deux quads croises verticaux de largeur w entre y0 et y1 (texture entiere, v = 0 en haut). */
    static void crossed(VertexConsumer b, PoseStack.Pose p, float x, float z, float y0, float y1, float w, float rot, float lean, int col) {
        for (int j = 0; j < 2; j++) {
            float c = Mth.cos(rot + j * Mth.HALF_PI) * w, sn = Mth.sin(rot + j * Mth.HALF_PI) * w;
            float lx = Mth.cos(rot) * lean, lz = Mth.sin(rot) * lean;
            FxDraw.quad(b, p, new Vector3f(x - c, y0, z - sn), new Vector3f(x + c, y0, z + sn), new Vector3f(x + c + lx, y1, z + sn + lz),
                    new Vector3f(x - c + lx, y1, z - sn + lz), 0, 0, 1, 1, col);
        }
    }

    /**
     * Ligne de cristaux du Picassier : une trainee de lumiere violette court au ras du sol devant la pointe, puis chaque
     * grappe jaillit a son tour (2 ticks, leger rebond), luit, reste, et rentre dans le sol a la fin.
     */
    private static void crystalLine(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = Math.max(1, (int) (s.radius / MobHazard.LINE_STEP));
        Random rnd = new Random(s.seed * 31L);
        float fadeAll = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(CRISTAUX), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.7F, hgt = 1.0F + rnd.nextFloat() * 0.7F + Math.min(i, 6) * 0.07F;
                float w = 0.45F + rnd.nextFloat() * 0.2F, lean = (rnd.nextFloat() - 0.5F) * 0.5F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - s.delay - i;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.15F : up < 3 ? 1.15F - 0.15F * (up - 2) : 1.0F;
                float sink = Mth.clamp((t - (s.life - 12)) / 12.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                float x = dx * dd - dz * side, z = dz * dd + dx * side;
                crossed(b, p, x, z, -0.2F - sink * hgt, hgt * k - 0.2F - sink * hgt, w, rot, lean * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                float fresh = Mth.clamp(1.0F - (t - s.delay - i) / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, dx * dd, 0.05F, dz * dd, 0.9F, 0, FxDraw.col(MineMobs.AME, (0.2F + 0.6F * fresh) * fadeAll));
            }
            float head = Mth.clamp(t - s.delay, 0, n);
            for (int i = (int) head; i < Math.min(n, head + 4); i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.04F, dz * dd, 0.55F, 0, FxDraw.col(MineMobs.PALE, 0.3F * (1 - (i - head) / 4.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) -> {
            for (int i = 0; i < Math.min(n, (int) (t - s.delay)); i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.03F, dz * dd, 0.8F, yaw + i, FxDraw.colA(0x000000, 0.55F * fadeAll));
            }
        });
    }

    /**
     * Rocher de l'eboulement : cercle a crans qui se resserre et clignote de plus en plus vite, ombre qui grossit, puis le
     * rocher tombe (8 derniers ticks), s'ecrase, se fend en deux moities qui roulent, et la roche fendue luit puis s'eteint.
     */
    private static void fallingRock(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.02F, FxDraw.col(0xE0B090, (0.35F + 0.55F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.0F - 0.7F * warn), -t * 0.04F, FxDraw.col(MineMobs.AME, 0.35F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.8F * warn), 0, FxDraw.colA(0x000000, 0.6F * warn)));
        }
        float fall = d - 8;
        if (t < fall) return;
        float rot = (s.seed % 13) * 0.45F;
        if (t < d) {
            float k = Mth.clamp((t - fall) / 8.0F, 0.0F, 1.0F);
            float y = 10.0F * (1.0F - k * k) + 0.55F;
            out.submitCustomGeometry(ps, FxDraw.translucent(ROCHER), (p, b) -> {
                FxDraw.billboard(b, p, cam, 0, y, 0, 1.25F, rot + t * 0.2F, 0xFFFFFFFF);
            });
            return;
        }
        float a = t - d;
        float split = FxDraw.ease(Mth.clamp(a / 10.0F, 0.0F, 1.0F));
        float sink = Mth.clamp((a - 18) / (s.life - d - 18.0F), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ROCHER), (p, b) -> {
            float sz = 0.95F * (1.0F - 0.5F * sink);
            FxDraw.billboard(b, p, cam, -0.55F * split, 0.45F - sink * 0.6F, 0.2F * split, sz, rot - split * 1.2F, FxDraw.colA(0xFFFFFF, 1.0F - sink));
            FxDraw.billboard(b, p, cam, 0.6F * split, 0.4F - sink * 0.6F, -0.25F * split, sz * 0.85F, rot + 2 + split * 1.4F, FxDraw.colA(0xFFFFFF, 1.0F - sink));
        });
        float flash = Mth.clamp(1.0F - a / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.2F, rot, FxDraw.colA(0x000000, 0.6F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.2F, rot, FxDraw.col(MineMobs.AME, (0.3F + 0.7F * flash) * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(0xFFE0C0, 0.5F * flash)));
    }

    /** Roche fendue sous le fer : failles sombres, lueur violette au fond qui s'eteint lentement. */
    private static void groundCrack(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float flash = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * open, rot, FxDraw.colA(0x000000, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, rot, FxDraw.col(MineMobs.AME, (0.35F + 0.65F * flash) * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.3F, 0, FxDraw.col(0xFFE9C0, 0.55F * flash)));
    }

    // ------------------------------------------------------------------------------------------ Cristalope

    /**
     * Eclat du herisson : prisme d'amethyste qui file pointe en avant (ruban oriente sur sa trajectoire), coeur lumineux,
     * trainee violette qui s'amincit.
     */
    private static void crystalShard(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f tip = new Vector3f(s.dir).mul(0.28F), tail = new Vector3f(s.dir).mul(-0.22F);
        float grow = Mth.clamp(s.age / 3.0F, 0.3F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLAT), (p, b) ->
                FxDraw.ribbon(b, p, cam, tail, tip, 0.12F * grow, 0.12F * grow, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, tip.x * 0.5F, tip.y * 0.5F, tip.z * 0.5F, 0.32F, 0, FxDraw.col(MineMobs.AME, 0.55F));
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 6);
            for (int i = 0; i < n; i++) {
                Vector3f h = s.trail.get(i);
                float k0 = 1.0F - i / (float) n, k1 = 1.0F - (i + 1) / (float) n;
                FxDraw.ribbon(b, p, cam, prev, h, 0.07F * k0, 0.07F * k1, 0, 1, FxDraw.col(MineMobs.AME, 0.6F * k0), FxDraw.col(MineMobs.AME, 0.6F * k1));
                prev = h;
            }
        });
    }

    /** Sillon de la roulade : rayures de cristal dans la roche, qui luisent un instant puis s'assombrissent et s'effacent. */
    private static void rollTrack(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, rot = s.yaw * Mth.DEG_TO_RAD, fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float hot = Mth.clamp(1.0F - t / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.decal(SILLON), (p, b) -> FxDraw.ground(b, p, 0, 0.03F, 0, s.radius, rot, FxDraw.colA(0x000000, 0.5F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(SILLON), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, rot, FxDraw.col(MineMobs.PALE, (0.15F + 0.75F * hot) * fade)));
    }

    /**
     * Couronne du herisson : un cercle a crans s'annonce et se resserre en clignotant de plus en plus vite ; a l'eclat, douze
     * grappes de cristaux jaillissent en couronne (2 ticks, rebond), un eclair de lumiere, puis elles rentrent dans le sol.
     */
    private static void crystalCrown(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        if (t < d) {
            float warn = t / d, open = FxDraw.ease(Mth.clamp(t / 5.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.5F + warn * 1.8F));
            out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(MineMobs.AME, (0.35F + 0.55F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * (0.35F + 0.6F * warn), -t * 0.05F, FxDraw.col(MineMobs.PALE, 0.3F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.1F, 0, FxDraw.col(MineMobs.AME, 0.2F * warn)));
            return;
        }
        float a = t - d, life = s.life - d;
        float k = a < 2 ? FxDraw.ease(a / 2.0F) * 1.2F : a < 3 ? 1.2F - 0.2F * (a - 2) : 1.0F;
        float sink = Mth.clamp((a - (life - 12)) / 12.0F, 0.0F, 1.0F), flash = Mth.clamp(1.0F - a / 7.0F, 0.0F, 1.0F);
        Random rnd = new Random(s.seed * 17L);
        out.submitCustomGeometry(ps, FxDraw.translucent(CRISTAUX), (p, b) -> {
            for (int i = 0; i < 12; i++) {
                float ang = i * Mth.TWO_PI / 12 + rnd.nextFloat() * 0.2F, rr = r * (0.72F + rnd.nextFloat() * 0.18F);
                float hgt = 0.8F + rnd.nextFloat() * 0.5F, w = 0.4F + rnd.nextFloat() * 0.15F;
                float x = Mth.cos(ang) * rr, z = Mth.sin(ang) * rr;
                crossed(b, p, x, z, -0.2F - sink * hgt, hgt * k - 0.2F - sink * hgt, w, ang, 0.35F * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.1F, s.seed, FxDraw.colA(0x000000, 0.55F * (1 - sink))));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.1F, s.seed, FxDraw.col(MineMobs.AME, (0.3F + 0.7F * flash) * (1 - sink))));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, 0, FxDraw.col(MineMobs.PALE, 0.55F * flash)));
    }

    /** Choc de la boule : etoile de lumiere et roche fendue la ou elle a percute. */
    private static void crashFlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, flash = Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0.35F, 0, 0.9F * (0.6F + 0.4F * (1 - flash)), 0, FxDraw.col(MineMobs.PALE, 0.8F * flash)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, s.yaw, FxDraw.col(MineMobs.AME, 0.6F * fade)));
    }

    // ------------------------------------------------------------------------------------------ Drusier

    /** Boule de toile : pelote de fils de cristal qui tourne sur elle-meme (deux toiles croisees), halo pale, fils qui trainent. */
    private static void webBall(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float spin = s.age * 0.35F;
        out.submitCustomGeometry(ps, FxDraw.translucent(TOILE), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F, spin, 0xFFFFFFFF);
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.24F, -spin * 1.3F, 0xFFE0D8F0);
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.45F, 0, FxDraw.col(MineMobs.QUARTZ, 0.4F));
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 8);
            for (int i = 0; i < n; i++) {
                Vector3f h = s.trail.get(i);
                float k0 = 1.0F - i / (float) n, k1 = 1.0F - (i + 1) / (float) n;
                FxDraw.ribbon(b, p, cam, prev, h, 0.03F * k0, 0.03F * k1, 0, 1, FxDraw.col(MineMobs.PALE, 0.7F * k0), FxDraw.col(MineMobs.PALE, 0.7F * k1));
                prev = h;
            }
        });
    }

    /**
     * Toile de cristal au sol : la toile se deploie depuis le centre (4 ticks, rebond), fils lumineux qui scintillent par
     * vagues, gouttes de cristal aux noeuds ; elle palit puis se dechire a la fin.
     */
    private static void crystalWeb(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = t < 4 ? FxDraw.ease(t / 4.0F) * 1.08F : t < 6 ? 1.08F - 0.04F * (t - 4) : 1.0F;
        float fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F), r = s.radius * open, rot = s.seed * 0.7F;
        float shimmer = 0.55F + 0.45F * Mth.sin(t * 0.25F);
        out.submitCustomGeometry(ps, FxDraw.translucent(TOILE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(TOILE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, rot, FxDraw.col(MineMobs.PALE, 0.6F * shimmer * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.15F, 0, FxDraw.col(MineMobs.AME, 0.18F * fade));
            Random rnd = new Random(s.seed);
            for (int i = 0; i < 8; i++) {                                               // gouttes de cristal qui brillent tour a tour
                float a = rnd.nextFloat() * Mth.TWO_PI, rr = r * (0.3F + rnd.nextFloat() * 0.6F);
                float tw = Mth.clamp(Mth.sin(t * 0.3F + i * 1.7F), 0.0F, 1.0F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, 0.1F, Mth.sin(a) * rr, 0.08F + 0.06F * tw, 0, FxDraw.col(MineMobs.PALE, (0.3F + 0.6F * tw) * fade));
            }
        });
    }

    /**
     * Druse laissee par le bond : un cercle a crans annonce, puis une grappe de cristaux crève le sol (2 ticks, rebond),
     * eclair, et rentre dans le sol.
     */
    private static void druseBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        if (t < d) {
            float warn = t / d, blink = 0.6F + 0.4F * Mth.sin(t * (0.6F + warn * 2.0F));
            out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (1.2F - 0.2F * warn), t * 0.04F, FxDraw.col(MineMobs.AME, (0.4F + 0.5F * warn) * blink)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.045F, 0, r * warn, 0, FxDraw.col(MineMobs.AME, 0.35F * warn)));
            return;
        }
        float a = t - d, life = s.life - d;
        float k = a < 2 ? FxDraw.ease(a / 2.0F) * 1.2F : a < 3 ? 1.2F - 0.2F * (a - 2) : 1.0F;
        float sink = Mth.clamp((a - (life - 12)) / 12.0F, 0.0F, 1.0F), flash = Mth.clamp(1.0F - a / 7.0F, 0.0F, 1.0F);
        Random rnd = new Random(s.seed * 7L);
        out.submitCustomGeometry(ps, FxDraw.translucent(CRISTAUX), (p, b) -> {
            for (int i = 0; i < 5; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, rr = i == 0 ? 0 : r * (0.3F + rnd.nextFloat() * 0.35F);
                float hgt = (i == 0 ? 1.5F : 0.8F + rnd.nextFloat() * 0.4F), w = i == 0 ? 0.6F : 0.4F;
                crossed(b, p, Mth.cos(ang) * rr, Mth.sin(ang) * rr, -0.2F - sink * hgt, hgt * k - 0.2F - sink * hgt, w, ang, (i == 0 ? 0 : 0.4F) * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.1F, s.seed, FxDraw.colA(0x000000, 0.55F * (1 - sink))));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.1F, s.seed, FxDraw.col(MineMobs.AME, (0.3F + 0.7F * flash) * (1 - sink))));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(MineMobs.PALE, 0.5F * flash)));
    }

    // ------------------------------------------------------------------------------------------ Lanterneux

    /** Feu follet : petite flamme d'amethyste qui vacille (deux flammes croisees qui tournent), halo, trainee qui ondule. */
    private static void wisp(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, flick = 0.85F + 0.15F * Mth.sin(t * 1.7F + s.seed);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMME), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0.05F, 0, 0.4F * flick, Mth.sin(t * 0.4F) * 0.3F, FxDraw.col(MineMobs.LAMPE, 0.95F));
            FxDraw.billboard(b, p, cam, 0, 0.02F, 0, 0.24F * flick, -Mth.sin(t * 0.5F) * 0.4F, FxDraw.col(0xFFFFFF, 0.8F));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.8F * flick, 0, FxDraw.col(MineMobs.AME, 0.5F));
            Vector3f prev = new Vector3f();
            int n = Math.min(s.trail.size(), 9);
            for (int i = 0; i < n; i++) {
                Vector3f h = new Vector3f(s.trail.get(i)).add(0, Mth.sin(t * 0.6F + i) * 0.03F, 0);
                float k0 = 1.0F - i / (float) n, k1 = 1.0F - (i + 1) / (float) n;
                FxDraw.ribbon(b, p, cam, prev, h, 0.16F * k0, 0.16F * k1, 0, 1, FxDraw.col(MineMobs.LAMPE, 0.5F * k0), FxDraw.col(MineMobs.AME, 0.4F * k1));
                prev = h;
            }
        });
    }

    /** Eclair du Lanterneux : rayons blancs qui jaillissent et tournent, halo blanc puis grand voile violet qui s'eteint. */
    private static void blindingFlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, k = Mth.clamp(1.0F - t / s.life, 0.0F, 1.0F), pop = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.additive(RAYONS), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.6F + 0.8F * pop), t * 0.05F, FxDraw.col(0xFFFFFF, k * k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.4F + 0.6F * pop), -t * 0.08F, FxDraw.col(MineMobs.LAMPE, k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * 1.6F * pop, 0, FxDraw.col(MineMobs.PALE, 0.8F * k));
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * 3.2F * pop, 0, FxDraw.col(MineMobs.AME, 0.3F * k * k));
        });
    }

    /**
     * Souffle du Lanterneux : un jet conique de flammes d'amethyste qui coulent de la bouche vers le sol (bouffees qui
     * grossissent, palissent du blanc au violet), une lueur au bout du jet.
     */
    private static void flameBreath(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, pitch = 28.0F * Mth.DEG_TO_RAD;
        float fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F) * Mth.clamp(t / 2.0F, 0.0F, 1.0F);
        float dx = -Mth.sin(yaw) * Mth.cos(pitch), dy = -Mth.sin(pitch), dz = Mth.cos(yaw) * Mth.cos(pitch);
        Random rnd = new Random(s.seed);
        out.submitCustomGeometry(ps, FxDraw.additive(FLAMME), (p, b) -> {
            for (int i = 0; i < 40; i++) {
                float ph = rnd.nextFloat(), sp = 0.75F + rnd.nextFloat() * 0.5F;
                float u = (ph + t * 0.09F * sp) % 1.0F, d = u * s.radius;
                float j = (rnd.nextFloat() - 0.5F) * u * 1.0F, jy = (rnd.nextFloat() - 0.5F) * u * 0.8F;
                float x = dx * d - dz * j, y = dy * d + jy, z = dz * d + dx * j;
                int col = u < 0.25F ? 0xFFFFFF : u < 0.6F ? MineMobs.LAMPE : MineMobs.AME;
                FxDraw.billboard(b, p, cam, x, y, z, 0.14F + 0.62F * u, rnd.nextFloat() * 6.0F + t * 0.2F, FxDraw.col(col, (1.0F - u * 0.7F) * fade));
            }
        });
        float ex = dx * s.radius, ey = dy * s.radius, ez = dz * s.radius;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(0xFFFFFF, 0.6F * fade));
            FxDraw.billboard(b, p, cam, ex, ey, ez, 1.4F, 0, FxDraw.col(MineMobs.AME, 0.4F * fade));
        });
    }

    // ------------------------------------------------------------------------------------------ Chauvelame

    /**
     * Lame de la Chauvelame : croissant de cristal qui tournoie a plat dans le plan de sa course (corps translucide a
     * arete claire, halo violet), et une trainee courbe qui suit sa pointe.
     */
    private static void crescentBlade(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float spin = s.age * 0.9F + s.seed;
        Vector3f d = new Vector3f(s.dir.x, 0, s.dir.z);
        if (d.lengthSquared() < 1e-4F) d.set(0, 0, 1);
        d.normalize();
        Vector3f side = new Vector3f(-d.z, 0.0F, d.x), up = new Vector3f(0, 1, 0);
        Vector3f nrm = new Vector3f(up).mul(0.85F).add(new Vector3f(side).mul(0.15F)).normalize();       // un peu incline
        Vector3f e1 = new Vector3f(d).mul(Mth.cos(spin)).add(new Vector3f(side).mul(Mth.sin(spin)));
        Vector3f e2 = new Vector3f(nrm).cross(e1).normalize();
        Vector3f c = new Vector3f();
        float grow = Mth.clamp(s.age / 3.0F, 0.4F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(LAME), (p, b) ->
                FxDraw.arc(b, p, c, e1, e2, 0.14F * grow, 0.6F * grow, -1.3F, 1.3F, 10, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.8F, 0, FxDraw.col(MineMobs.AME, 0.5F));
            FxDraw.arc(b, p, c, e1, e2, 0.45F * grow, 0.68F * grow, -1.5F, -0.2F, 6, FxDraw.col(MineMobs.PALE, 0.5F));
        });
    }

    /**
     * Cri de resonance : trois anneaux de son partent de la gueule l'un apres l'autre et s'elargissent jusqu'a 7 blocs
     * (anneaux face a la camera, bord net qui palit), un disque d'onde a plat qui balaie l'air autour d'elle, et un eclat
     * blanc dans la gueule.
     */
    private static void resonanceWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float u = (t - k * 3.0F) / 14.0F;
                if (u <= 0.0F || u >= 1.0F) continue;
                float r = s.radius * FxDraw.ease(u), a = (1.0F - u) * (1.0F - u);
                FxDraw.billboard(b, p, cam, 0, 0, 0, r * 0.6F, 0, FxDraw.col(k == 0 ? MineMobs.PALE : MineMobs.LAMPE, 0.85F * a));
                FxDraw.ground(b, p, 0, 0, 0, r, k * 0.7F, FxDraw.col(MineMobs.AME, 0.6F * a));
            }
        });
        float flash = Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F);
        if (flash > 0.0F)
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F, 0, FxDraw.col(0xFFFFFF, 0.8F * flash));
                FxDraw.billboard(b, p, cam, 0, 0, 0, 2.2F, 0, FxDraw.col(MineMobs.AME, 0.4F * flash));
            });
    }
}
