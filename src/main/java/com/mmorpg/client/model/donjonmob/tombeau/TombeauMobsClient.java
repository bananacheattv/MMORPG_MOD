package com.mmorpg.client.model.donjonmob.tombeau;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.tombeau.HorakhetAnims;
import com.mmorpg.entity.donjonmob.tombeau.HorakhetEntity;
import com.mmorpg.entity.donjonmob.tombeau.ScaraborAnims;
import com.mmorpg.entity.donjonmob.tombeau.ScaraborEntity;
import com.mmorpg.entity.donjonmob.tombeau.SphinxetAnims;
import com.mmorpg.entity.donjonmob.tombeau.SphinxetEntity;
import com.mmorpg.entity.donjonmob.tombeau.TombeauMobs;
import com.mmorpg.entity.donjonmob.tombeau.UraeusAnims;
import com.mmorpg.entity.donjonmob.tombeau.UraeusEntity;
import com.mmorpg.entity.donjonmob.tombeau.UshabtiAnims;
import com.mmorpg.entity.donjonmob.tombeau.UshabtiEntity;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Tombeau des Sables : rendus, couches de modele et peintres des tirs et des zones. */
public final class TombeauMobsClient {
    private static final Identifier SABLE = tex("sable"), BOULE = tex("boule"), LUEUR = tex("lueur_or"), ONDE = tex("onde_sable"),
            GLYPHES = tex("glyphes"), SCEAU = tex("sceau"), COLONNE = tex("colonne"), GRIFFES = tex("griffes"),
            FENTE = tex("fente"), EPIS = tex("epis"), ECLATS = tex("eclats"),
            FEU = tex("feu"), REGARD = tex("regard"),
            PLUME_OR = tex("plume_or"), DISQUE_RE = tex("disque_re"), RAYON = tex("rayon");

    private TombeauMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/tombeau_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(TombeauMobs.SCARABOR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ScaraborModel.LAYER), ScaraborModel.animations(), ScaraborAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "scarabor", ScaraborAnims.COUNT, 0.9F, ScaraborEntity.RENDER_SCALE));
        MobFxStyles.hazard(ScaraborEntity.STYLE_PELLE, TombeauMobsClient::shovelSpray);
        MobFxStyles.shot(ScaraborEntity.STYLE_BOULE, TombeauMobsClient::sandBall);
        MobFxStyles.hazard(ScaraborEntity.STYLE_ECLAT, TombeauMobsClient::ballBurst);
        MobFxStyles.hazard(ScaraborEntity.STYLE_TEMPETE, TombeauMobsClient::sandStorm);
        MobFxStyles.hazard(ScaraborEntity.STYLE_POUSSIERE, TombeauMobsClient::goldDust);
        event.registerEntityRenderer(TombeauMobs.SPHINXET.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(SphinxetModel.LAYER), SphinxetModel.animations(), SphinxetAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "sphinxet", SphinxetAnims.COUNT, 0.6F, SphinxetEntity.RENDER_SCALE));
        MobFxStyles.hazard(SphinxetEntity.STYLE_GRIFFE, TombeauMobsClient::clawSlash);
        MobFxStyles.hazard(SphinxetEntity.STYLE_RUGISSEMENT, TombeauMobsClient::roarWave);
        MobFxStyles.hazard(SphinxetEntity.STYLE_SCEAU, TombeauMobsClient::sunSeal);
        MobFxStyles.hazard(SphinxetEntity.STYLE_EFFONDRE, TombeauMobsClient::sandCollapse);
        event.registerEntityRenderer(TombeauMobs.USHABTI.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(UshabtiModel.LAYER), UshabtiModel.animations(), UshabtiAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "ushabti", UshabtiAnims.COUNT, 0.55F, UshabtiEntity.RENDER_SCALE));
        MobFxStyles.hazard(UshabtiEntity.STYLE_FENTE, TombeauMobsClient::slabCrack);
        MobFxStyles.hazard(UshabtiEntity.STYLE_SILLON, TombeauMobsClient::barleyFurrow);
        MobFxStyles.hazard(UshabtiEntity.STYLE_APPEL, TombeauMobsClient::shardWave);
        MobFxStyles.shot(UshabtiEntity.STYLE_ECLAT, TombeauMobsClient::faienceShard);
        MobFxStyles.hazard(UshabtiEntity.STYLE_BRIS, TombeauMobsClient::faienceBreak);
        event.registerEntityRenderer(TombeauMobs.URAEUS.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(UraeusModel.LAYER), UraeusModel.animations(), UraeusAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "uraeus", UraeusAnims.COUNT, 0.7F, UraeusEntity.RENDER_SCALE));
        MobFxStyles.hazard(UraeusEntity.STYLE_MORSURE, TombeauMobsClient::fangSnap);
        MobFxStyles.shot(UraeusEntity.STYLE_GLOBE, TombeauMobsClient::sunGlobe);
        MobFxStyles.hazard(UraeusEntity.STYLE_BRASIER, TombeauMobsClient::sunFire);
        MobFxStyles.hazard(UraeusEntity.STYLE_REGARD, TombeauMobsClient::hypnoGaze);
        MobFxStyles.hazard(UraeusEntity.STYLE_EFFONDRE, TombeauMobsClient::cobraFall);
        event.registerEntityRenderer(TombeauMobs.HORAKHET.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(HorakhetModel.LAYER), HorakhetModel.animations(), HorakhetAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "horakhet", HorakhetAnims.COUNT, 0.5F, HorakhetEntity.RENDER_SCALE));
        MobFxStyles.hazard(HorakhetEntity.STYLE_SILLAGE, TombeauMobsClient::sunWake);
        MobFxStyles.hazard(HorakhetEntity.STYLE_GRIFFE, TombeauMobsClient::goldRake);
        MobFxStyles.hazard(HorakhetEntity.STYLE_RAYON, TombeauMobsClient::raRay);
        MobFxStyles.hazard(HorakhetEntity.STYLE_BRULURE, TombeauMobsClient::atenBurn);
        MobFxStyles.shot(HorakhetEntity.STYLE_PLUME, TombeauMobsClient::goldFeather);
        MobFxStyles.hazard(HorakhetEntity.STYLE_CHUTE, TombeauMobsClient::goldFeathersFall);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ScaraborModel.LAYER, ScaraborModel::createBodyLayer);
        event.registerLayerDefinition(SphinxetModel.LAYER, SphinxetModel::createBodyLayer);
        event.registerLayerDefinition(UshabtiModel.LAYER, UshabtiModel::createBodyLayer);
        event.registerLayerDefinition(UraeusModel.LAYER, UraeusModel::createBodyLayer);
        event.registerLayerDefinition(HorakhetModel.LAYER, HorakhetModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ aides

    /** Image f (0..3) d'une bande de 4 images, en billboard. */
    static void frame4(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, int f, float roll, int col) {
        float u0 = Mth.clamp(f, 0, 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    // ------------------------------------------------------------------------------------------ peintres : Scarabor

    /** Coup de pelle : gerbe de sable projetee vers l'avant et le haut, eclat d'or au point d'impact. */
    private static void shovelSpray(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw));
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 14; i++) {
                float a = (rnd.nextFloat() - 0.5F) * 1.4F, sp = 0.05F + rnd.nextFloat() * 0.07F, vy = 0.14F + rnd.nextFloat() * 0.12F;
                float dx = fwd.x * Mth.cos(a) - fwd.z * Mth.sin(a), dz = fwd.z * Mth.cos(a) + fwd.x * Mth.sin(a);
                float y = vy * t - 0.016F * t * t;
                if (y < -0.05F) continue;
                frame4(b, p, cam, dx * (0.1F + sp * t), Math.max(0.05F, y), dz * (0.1F + sp * t), 0.22F + 0.03F * t + rnd.nextFloat() * 0.12F, i % 4, t * 0.1F + i,
                        FxDraw.colA(0xFFFFFF, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            float k = Mth.clamp(1.0F - t / 6.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, fwd.x * 0.3F, 0.5F, fwd.z * 0.3F, 0.5F + 0.6F * (1 - k), s.seed, FxDraw.col(0xFFFFFF, k));
        });
    }

    /** Boule solaire : sphere de sable dore qui roule (tourne sur elle-meme), sable qui s'en echappe derriere. */
    private static void sandBall(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, size = 0.42F + Math.min(0.2F, t * 0.008F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BOULE), (p, b) ->
                FxDraw.billboardUV(b, p, cam, 0, 0, 0, size, -t * 0.45F, 0, 0, 1, 1, FxDraw.colA(0xFFFFFF, 1.0F), FxDraw.FULL));
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            for (int i = 1; i < s.trail.size(); i += 2) {
                Vector3f q = s.trail.get(i);
                float k = 1.0F - i / (float) s.trail.size();
                frame4(b, p, cam, q.x, q.y - size * 0.6F, q.z, size * (0.5F + 0.4F * (1 - k)), (i + (int) t) % 4, i * 0.7F, FxDraw.colA(0xFFFFFF, 0.6F * k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            Random rnd = new Random(s.seed * 7L + (int) (t / 3));
            for (int i = 0; i < 2; i++)
                FxDraw.billboard(b, p, cam, (rnd.nextFloat() - 0.5F) * size, (rnd.nextFloat() - 0.2F) * size, (rnd.nextFloat() - 0.5F) * size,
                        0.12F + rnd.nextFloat() * 0.1F, rnd.nextFloat(), FxDraw.col(0xFFFFFF, 0.8F));
        });
    }

    /** La boule eclate : anneau de sable qui s'etale, gerbe de sable, eclats d'or qui retombent. */
    private static void ballBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, g = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.3F + 0.9F * g), s.seed, FxDraw.colA(0xFFFFFF, fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.07F, vy = 0.08F + rnd.nextFloat() * 0.14F;
                float y = Math.max(0.05F, 0.3F + vy * t - 0.012F * t * t);
                frame4(b, p, cam, Mth.cos(a) * (0.2F + sp * t), y, Mth.sin(a) * (0.2F + sp * t), 0.3F + 0.025F * t + rnd.nextFloat() * 0.15F, i % 4, t * 0.06F + i,
                        FxDraw.colA(0xFFFFFF, 0.85F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            Random rnd = new Random(s.seed * 67L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.06F + rnd.nextFloat() * 0.06F, vy = 0.16F + rnd.nextFloat() * 0.1F;
                float y = 0.3F + vy * t - 0.02F * t * t;
                if (y < 0) continue;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * sp * t, y, Mth.sin(a) * sp * t, 0.16F, t * 0.2F + i, FxDraw.col(0xFFFFFF, fade));
            }
            float k = Mth.clamp(1.0F - t / 4.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, 0, 0.4F, 0, 0.9F + 0.8F * (1 - k), 0, FxDraw.col(TombeauMobs.SOLEIL, 0.8F * k));
        });
    }

    /** Tempete : un cone de sable file devant lui en tourbillonnant, de plus en plus large, piquete d'eclats d'or. */
    private static void sandStorm(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, R = s.radius, fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F) * Mth.clamp(t / 2.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 34; i++) {
                float phase = rnd.nextFloat(), speed = 0.09F + rnd.nextFloat() * 0.05F;
                float u = (phase + t * speed) % 1.0F, d = u * R;
                float spread = 0.25F + d * 0.45F, side = (rnd.nextFloat() - 0.5F) * 2 * spread, h = 0.2F + rnd.nextFloat() * (0.4F + d * 0.3F);
                float swirl = Mth.sin(t * 0.5F + i) * 0.15F * d;
                float a = Mth.clamp(u * 6, 0, 1) * Mth.clamp((1 - u) * 3, 0, 1);
                frame4(b, p, cam, fwd.x * d + right.x * (side + swirl), h, fwd.z * d + right.z * (side + swirl), 0.3F + d * 0.16F, i % 4, t * 0.15F + i,
                        FxDraw.colA(0xFFFFFF, 0.8F * a * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            Random rnd = new Random(s.seed * 157L);
            for (int i = 0; i < 10; i++) {
                float u = (rnd.nextFloat() + t * 0.12F) % 1.0F, d = u * R, side = (rnd.nextFloat() - 0.5F) * (0.4F + d * 0.8F);
                FxDraw.billboard(b, p, cam, fwd.x * d + right.x * side, 0.3F + rnd.nextFloat() * (0.4F + d * 0.3F), fwd.z * d + right.z * side, 0.1F,
                        t * 0.3F + i, FxDraw.col(0xFFFFFF, 0.8F * fade));
            }
        });
    }

    /** Mort : poussiere d'or qui s'eleve en scintillant, sable qui retombe. */
    private static void goldDust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            Random rnd = new Random(s.seed * 163L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()), vy = 0.02F + rnd.nextFloat() * 0.03F;
                float tw = 0.6F + 0.4F * Mth.sin(t * 0.8F + i * 2.1F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.2F + vy * t, Mth.sin(a) * r, 0.1F + 0.06F * tw, t * 0.1F + i, FxDraw.col(0xFFFFFF, tw * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 167L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.7F * Mth.sqrt(rnd.nextFloat());
                frame4(b, p, cam, Mth.cos(a) * r, 0.15F + 0.01F * t, Mth.sin(a) * r, 0.35F + 0.01F * t, i % 4, i, FxDraw.colA(0xFFFFFF, 0.6F * fade));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Sphinxet

    /** Griffes : trois entailles d'or qui balaient en arc devant lui (de haut a droite vers bas a gauche, ou l'inverse). */
    private static void clawSlash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 3.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, side = s.delay == 0 ? 1.0F : -1.0F;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c = new Vector3f(fwd).mul(-0.5F);
        Vector3f e1 = new Vector3f(fwd), e2 = new Vector3f(0, 1, 0).add(new Vector3f(right).mul(0.45F * side)).normalize();
        float a0 = 1.5F, a1 = -0.7F, head = a0 + (a1 - a0) * sweep;
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES), (p, b) -> {
            if (a0 - head > 0.05F) {
                // l'entaille miroir a l'enroulement inverse : on echange les rayons pour qu'elle ne soit pas eliminee
                float i0 = s.radius * 0.55F, o0 = s.radius, i1 = s.radius * 0.5F, o1 = s.radius * 1.05F;
                if (side > 0) { float k = i0; i0 = o0; o0 = k; k = i1; i1 = o1; o1 = k; }
                FxDraw.arc(b, p, c, e1, e2, i0, o0, a0, head, 12, FxDraw.col(0xFFFFFF, fade));
                FxDraw.arc(b, p, c, e1, e2, i1, o1, a0, head, 12, FxDraw.col(TombeauMobs.SOLEIL, 0.4F * fade));
            }
        });
    }

    /** Rugissement : anneau de sable qui deferle, hieroglyphes lumineux qui montent de la crete. */
    private static void roarWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u) + 0.3F;
        float fade = t < d ? 1.0F : Mth.clamp(1.0F - (t - d) / Math.max(1.0F, s.life - d), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, s.seed * 0.4F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(GLYPHES), (p, b) -> {
            int n = 14;
            for (int i = 0; i < n; i++) {
                float a = i / (float) n * Mth.TWO_PI + s.seed * 0.37F, rise = 0.3F + 0.6F * u + 0.15F * Mth.sin(t * 0.4F + i);
                frame4(b, p, cam, Mth.cos(a) * r * 0.97F, rise, Mth.sin(a) * r * 0.97F, 0.22F, i % 4, 0, FxDraw.col(0xFFFFFF, 0.85F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            int n = 18;
            for (int i = 0; i < n; i++) {
                float a = (i + 0.5F) / n * Mth.TWO_PI + s.seed * 0.37F;
                frame4(b, p, cam, Mth.cos(a) * r, 0.25F, Mth.sin(a) * r, 0.4F + 0.2F * u, i % 4, a + t * 0.1F, FxDraw.colA(0xFFFFFF, 0.6F * fade));
            }
        });
    }

    /**
     * Sceau solaire : le sceau d'or se grave au sol en tournant, des hieroglyphes s'elevent du cercle ; a la frappe, une
     * colonne de lumiere jaillit et le sceau eclate.
     */
    private static void sunSeal(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), R = s.radius;
        float grow = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)), after = Math.max(0.0F, t - d);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float pulse = t < d ? 0.7F + 0.3F * Mth.sin(t * (0.6F + t / d)) : 1.0F;
        out.submitCustomGeometry(ps, FxDraw.additive(SCEAU), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, R * (0.4F + 0.8F * grow), t * 0.03F, FxDraw.col(0xFFFFFF, pulse * fade * (t < d ? 0.9F : Math.max(0.0F, 1.0F - after / 8.0F))));
            if (t >= d) FxDraw.ground(b, p, 0, 0.06F, 0, R * (1.2F + after * 0.12F), -t * 0.03F, FxDraw.col(TombeauMobs.SOLEIL, Math.max(0.0F, 1.0F - after / 6.0F)));
        });
        if (t < d) {
            out.submitCustomGeometry(ps, FxDraw.additive(GLYPHES), (p, b) -> {
                Random rnd = new Random(s.seed * 41L);
                for (int i = 0; i < 6; i++) {
                    float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.05F, ph = (rnd.nextFloat() + t / 18.0F) % 1.0F;
                    frame4(b, p, cam, Mth.cos(a) * R * 0.85F, 0.2F + ph * 1.4F, Mth.sin(a) * R * 0.85F, 0.18F, i % 4, 0,
                            FxDraw.col(0xFFFFFF, Mth.clamp((1 - ph) * 2, 0, 1) * grow));
                }
            });
            return;
        }
        float rise = FxDraw.ease(Mth.clamp(after / 2.0F, 0.0F, 1.0F)), H = 6.0F * rise, w = R * 0.55F * (1.0F + 0.4F * (1 - fade));
        out.submitCustomGeometry(ps, FxDraw.additive(COLONNE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, w, H, 14, 0.0F, FxDraw.col(0xFFFFFF, 0.8F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, w * 1.5F, H * 0.8F, 14, 0.0F, FxDraw.col(TombeauMobs.SOLEIL, 0.3F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            float k = Mth.clamp(1.0F - after / 5.0F, 0.0F, 1.0F);
            FxDraw.billboard(b, p, cam, 0, 0.5F, 0, 1.4F + 1.0F * (1 - k), 0, FxDraw.col(0xFFFFFF, k));
            Random rnd = new Random(s.seed * 43L);
            for (int i = 0; i < 10; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, y = (rnd.nextFloat() * H + after * 0.2F) % Math.max(0.1F, H);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * w * 1.1F, y, Mth.sin(a) * w * 1.1F, 0.12F, i, FxDraw.col(0xFFFFFF, 0.9F * fade));
            }
        });
    }

    /** Mort : la statue s'effondre en sable ; bouffees qui retombent, quelques hieroglyphes qui s'eteignent. */
    private static void sandCollapse(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 173L);
            for (int i = 0; i < 16; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()) * (0.5F + 0.02F * t), y0 = 0.2F + rnd.nextFloat() * 0.9F;
                float y = Math.max(0.1F, y0 - 0.02F * t);
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.35F + 0.012F * t, i % 4, i + t * 0.02F, FxDraw.colA(0xFFFFFF, 0.8F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(GLYPHES), (p, b) -> {
            Random rnd = new Random(s.seed * 179L);
            for (int i = 0; i < 5; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.6F * rnd.nextFloat();
                frame4(b, p, cam, Mth.cos(a) * r, 0.4F + 0.03F * t, Mth.sin(a) * r, 0.18F, i % 4, 0, FxDraw.col(0xFFFFFF, Mth.clamp(1.0F - t / 25.0F, 0.0F, 1.0F)));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Ushabti

    /** Panneau vertical qui tourne autour de l'axe y pour faire face a la camera (pied en (x, y, z)), u0..u1 de la texture. */
    static void upright(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float w, float h, float u0, float u1, int col) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        float rx = l < 1e-3F ? 1 : r.x / l * w, rz = l < 1e-3F ? 0 : r.z / l * w;
        FxDraw.quad(b, p, new Vector3f(x - rx, y, z - rz), new Vector3f(x + rx, y, z + rz), new Vector3f(x + rx, y + h, z + rz),
                new Vector3f(x - rx, y + h, z - rz), u0, 0, u1, 1, col);
    }

    /** Houes : la dalle se fend en etoile sous les lames, gerbe de sable et quelques eclats de pierre. */
    private static void slabCrack(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 2.5F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FENTE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * (0.45F + 0.55F * open), s.yaw * Mth.DEG_TO_RAD + s.seed, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            float k = Mth.clamp(1.0F - t / 7.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.5F + 1.1F * FxDraw.ease(Mth.clamp(t / 7.0F, 0, 1))), s.seed, FxDraw.col(TombeauMobs.SABLE, 0.6F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 181L);
            for (int i = 0; i < 9; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, v = 0.06F + rnd.nextFloat() * 0.05F, up = 0.1F + rnd.nextFloat() * 0.1F;
                float tt = Math.min(t, 14.0F), r = 0.2F + v * tt, y = 0.15F + up * tt - 0.008F * tt * tt;
                float k = Mth.clamp(1.0F - t / 16.0F, 0.0F, 1.0F);
                if (k > 0) frame4(b, p, cam, Mth.cos(a) * r, Math.max(0.1F, y), Mth.sin(a) * r, 0.35F + 0.03F * tt, i & 3, a + t * 0.05F, FxDraw.colA(0xFFFFFF, 0.85F * k));
            }
        });
    }

    /** Sillon : la terre s'ouvre point apres point vers la cible, mottes projetees, epis d'orge dores qui surgissent et
     *  ondulent, puis se couchent et rentrent sous terre. */
    private static void barleyFurrow(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay;
        int n = Math.max(1, (int) (s.radius / MobHazard.LINE_STEP));
        float yaw = s.yaw * Mth.DEG_TO_RAD, fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FENTE), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float u = t - d - i, dist = 1.2F + i * (float) MobHazard.LINE_STEP;
                if (u < 0) continue;
                FxDraw.ground(b, p, fx * dist, 0.03F + 0.001F * i, fz * dist, 0.75F * FxDraw.ease(Mth.clamp(u / 2.0F, 0, 1)), yaw + i * 1.7F,
                        FxDraw.colA(0xFFFFFF, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(EPIS), (p, b) -> {
            Random rnd = new Random(s.seed * 191L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP;
                for (int j = 0; j < 2; j++) {
                    float side = (rnd.nextFloat() - 0.5F) * 0.9F, sz = 0.55F + rnd.nextFloat() * 0.25F;
                    int f = rnd.nextInt(4);
                    float u = t - d - i - j * 0.8F;
                    if (u < 0) continue;
                    float x = fx * dist - fz * side, z = fz * dist + fx * side;
                    float rise = FxDraw.ease(Mth.clamp(u / 3.0F, 0.0F, 1.0F)) * (1.0F + 0.15F * Mth.sin(Mth.clamp(u / 5.0F, 0.0F, 1.0F) * Mth.PI));
                    float sink = Mth.clamp((t - (s.life - 12.0F + i * 0.5F)) / 7.0F, 0.0F, 1.0F);
                    float h = sz * 2.1F * rise * (1.0F - sink);
                    if (h > 0.02F) upright(b, p, cam, x, -0.05F - 0.5F * sink, z, sz * 0.7F, h, f * 0.25F, f * 0.25F + 0.25F, 0xFFFFFFFF);
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 193L);
            for (int i = 0; i < n; i++) {
                float dist = 1.2F + i * (float) MobHazard.LINE_STEP, u = t - d - i, a = rnd.nextFloat() * Mth.TWO_PI;
                if (u < 0 || u > 10) continue;
                float k = 1.0F - u / 10.0F;
                for (int j = 0; j < 2; j++) {
                    float aa = a + j * Mth.PI, r = 0.3F + 0.06F * u, y = 0.15F + 0.12F * u - 0.012F * u * u;
                    frame4(b, p, cam, fx * dist + Mth.cos(aa) * r, Math.max(0.1F, y), fz * dist + Mth.sin(aa) * r, 0.42F + 0.04F * u, (i + j) & 3, aa,
                            FxDraw.colA(0xFFFFFF, 0.8F * k * k));
                }
            }
        });
    }

    /** « Me voici » : anneau de sable souleve par la retombee, eclats de faience et lueur turquoise sur la crete. */
    private static void shardWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, dd = Math.max(1, s.delay), u = Mth.clamp(t / dd, 0.0F, 1.0F), r = s.radius * FxDraw.ease(u) + 0.4F;
        float fade = t < dd ? 1.0F : Mth.clamp(1.0F - (t - dd) / Math.max(1.0F, s.life - dd), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ONDE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r, s.seed * 0.4F, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(FENTE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, 1.6F, s.seed, FxDraw.colA(0xFFFFFF, Mth.clamp((s.life + 30 - t) / 12.0F, 0, 1) * 0.95F)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, r * 1.02F, -s.seed, FxDraw.col(TombeauMobs.FAIENCE, 0.55F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLATS), (p, b) -> {
            Random rnd = new Random(s.seed * 197L);
            int n = 16;
            for (int i = 0; i < n; i++) {
                float a = (i + rnd.nextFloat() * 0.6F) / n * Mth.TWO_PI, hop = 0.25F + 0.5F * Mth.sin(u * Mth.PI) * (0.5F + rnd.nextFloat());
                frame4(b, p, cam, Mth.cos(a) * r * 0.95F, hop, Mth.sin(a) * r * 0.95F, 0.2F + 0.1F * rnd.nextFloat(), i & 3, a + t * 0.3F,
                        FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Eclat de faience projete : tourne sur lui-meme, petit reflet turquoise. */
    private static void faienceShard(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F, 0, FxDraw.col(TombeauMobs.FAIENCE, 0.3F)));
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLATS), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.28F, s.seed & 3, s.age * 0.6F + s.seed, 0xFFFFFFFF));
    }

    /** Mort : la statuette se brise ; eclats eparpilles qui rebondissent puis restent au sol, poussiere. */
    private static void faienceBreak(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLATS), (p, b) -> {
            Random rnd = new Random(s.seed * 199L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, v = 0.03F + rnd.nextFloat() * 0.05F, tt = Math.min(t, 12.0F);
                float r = s.radius * 0.3F + v * tt, vy = 0.12F + rnd.nextFloat() * 0.12F, y = Math.max(0.08F, 0.3F + vy * tt - 0.02F * tt * tt);
                float spin = t < 12 ? t * (0.2F + rnd.nextFloat() * 0.3F) : 12 * 0.3F;
                frame4(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.14F + 0.12F * rnd.nextFloat(), i & 3, a + spin, FxDraw.colA(0xFFFFFF, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 211L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * (0.3F + 0.6F * rnd.nextFloat()) + 0.015F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F + 0.01F * t, Mth.sin(a) * r, 0.45F + 0.015F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.6F * Mth.clamp(1.0F - t / 30.0F, 0, 1)));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Uraeus

    /** Morsure : deux crochets de lumiere (machoires) qui se referment devant la gueule, gouttes de venin. */
    private static void fangSnap(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, close = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), up = new Vector3f(0, 1, 0), c = new Vector3f(fwd).mul(-0.6F);
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES), (p, b) -> {
            float r0 = s.radius * 0.6F, r1 = s.radius;
            FxDraw.arc(b, p, c, fwd, up, r0, r1, 1.3F, 1.3F - 1.1F * close, 10, FxDraw.col(TombeauMobs.CORNALINE, fade));
            FxDraw.arc(b, p, c, fwd, up, r1, r0, -1.3F, -1.3F + 1.1F * close, 10, FxDraw.col(TombeauMobs.CORNALINE, fade));
            FxDraw.arc(b, p, c, fwd, up, r0, r1 * 1.05F, 1.3F, 1.3F - 1.1F * close, 10, FxDraw.col(0xFFFFFF, 0.5F * fade));
            FxDraw.arc(b, p, c, fwd, up, r1 * 1.05F, r0, -1.3F, -1.3F + 1.1F * close, 10, FxDraw.col(0xFFFFFF, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 223L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.05F + rnd.nextFloat() * 0.04F;
                FxDraw.billboard(b, p, cam, fwd.x * 0.4F + Mth.cos(a) * sp * t, 0.1F * t * (rnd.nextFloat() - 0.6F), fwd.z * 0.4F + Mth.sin(a) * sp * t, 0.1F, 0,
                        FxDraw.col(TombeauMobs.SOLEIL, 0.8F * fade));
            }
        });
    }

    /** Globe de feu solaire : coeur blanc-or, halo, flammes qui lechent l'arriere, traine de braises. */
    private static void sunGlobe(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.75F, s.age * 0.2F, FxDraw.col(TombeauMobs.SOLEIL, 0.9F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.35F, -s.age * 0.3F, FxDraw.col(0xFFFFFF, 1.0F));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FEU), (p, b) -> {
            for (int i = 0; i < Math.min(6, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                float k = 1.0F - i / 6.0F;
                FxDraw.billboardUV(b, p, cam, q.x, q.y, q.z, 0.22F * k + 0.06F, (s.seed + i) * 0.9F, ((s.seed + i) & 3) * 0.25F, 0,
                        ((s.seed + i) & 3) * 0.25F + 0.25F, 1, FxDraw.col(0xFFFFFF, 0.6F * k), FxDraw.FULL);
            }
        });
    }

    /** Brasier : le globe s'ecrase (eclair et anneau d'or), puis flammes dressees qui dansent au sol, braises qui montent. */
    private static void sunFire(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, R = s.radius;
        if (t < d) {
            float k = t / Math.max(1.0F, d);                                                  // annonce : cercle qui se resserre
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, R * (1.6F - 0.6F * k), t * 0.05F, FxDraw.col(TombeauMobs.SOLEIL, 0.25F + 0.5F * k)));
            return;
        }
        float a = t - d, grow = FxDraw.ease(Mth.clamp(a / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            float k = Mth.clamp(1.0F - a / 6.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.06F, 0, R * (0.5F + 1.2F * FxDraw.ease(Mth.clamp(a / 6.0F, 0, 1))), s.seed, FxDraw.col(TombeauMobs.SOLEIL, k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, R * 1.1F * grow, 0, FxDraw.col(0xFF8A1C, 0.55F * fade));
            float k = Mth.clamp(1.0F - a / 4.0F, 0.0F, 1.0F);
            if (k > 0) FxDraw.billboard(b, p, cam, 0, 0.5F, 0, 1.3F * (1.2F - k), 0, FxDraw.col(0xFFFFFF, k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FEU), (p, b) -> {
            Random rnd = new Random(s.seed * 227L);
            for (int i = 0; i < 7; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, r = R * 0.75F * Mth.sqrt(rnd.nextFloat()), ph = rnd.nextFloat() * 10;
                float h = (0.7F + 0.5F * rnd.nextFloat()) * grow * fade * (0.85F + 0.15F * Mth.sin(t * 0.7F + ph));
                int f = ((int) (t * 0.5F + ph)) & 3;
                upright(b, p, cam, Mth.cos(ang) * r, 0.0F, Mth.sin(ang) * r, h * 0.35F, h, f * 0.25F, f * 0.25F + 0.25F, FxDraw.col(0xFFFFFF, 0.9F));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 229L);
            for (int i = 0; i < 8; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, r = R * 0.7F * rnd.nextFloat(), ph = rnd.nextFloat();
                float y = ((a * 0.04F + ph) % 1.0F) * 1.6F;
                FxDraw.billboard(b, p, cam, Mth.cos(ang) * r, y, Mth.sin(ang) * r, 0.07F, 0, FxDraw.col(TombeauMobs.SOLEIL, (1.0F - y / 1.6F) * fade));
            }
        });
    }

    /** Regard : anneaux hypnotiques d'or et de lapis qui partent des yeux et filent devant lui en grandissant. */
    private static void hypnoGaze(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F), open = Mth.clamp(t / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(REGARD), (p, b) -> {
            int n = 5;
            for (int i = 0; i < n; i++) {
                float u = ((t * 0.06F + i / (float) n) % 1.0F), dist = u * s.radius, half = (0.35F + u * 1.6F) * open;
                float k = 0.65F * Mth.clamp(u * 6.0F, 0.0F, 1.0F) * (1.0F - u) * fade;
                Vector3f c = new Vector3f(fwd).mul(dist).add(0, -0.25F * u, 0);
                float roll = t * 0.08F * (i % 2 == 0 ? 1 : -1);
                Vector3f r = new Vector3f(right).mul(Mth.cos(roll) * half).add(0, Mth.sin(roll) * half, 0);
                Vector3f up = new Vector3f(right).mul(-Mth.sin(roll) * half).add(0, Mth.cos(roll) * half, 0);
                FxDraw.quad(b, p, new Vector3f(c).sub(r).sub(up), new Vector3f(c).add(r).sub(up), new Vector3f(c).add(r).add(up), new Vector3f(c).sub(r).add(up),
                        0, 0, 1, 1, FxDraw.col(0xFFFFFF, k));
                FxDraw.quad(b, p, new Vector3f(c).sub(r).add(up), new Vector3f(c).add(r).add(up), new Vector3f(c).add(r).sub(up), new Vector3f(c).sub(r).sub(up),
                        0, 0, 1, 1, FxDraw.col(0xFFFFFF, k));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F + 0.1F * Mth.sin(t * 0.8F), 0, FxDraw.col(TombeauMobs.CORNALINE, 0.8F * fade)));
    }

    /** Mort : paillettes d'or et de lapis qui retombent sur les anneaux, un peu de sable. */
    private static void cobraFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 233L);
            for (int i = 0; i < 18; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * Mth.sqrt(rnd.nextFloat()), y0 = 0.4F + rnd.nextFloat() * 1.6F;
                float y = Math.max(0.05F, y0 - 0.035F * t);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.08F, 0, FxDraw.col(i % 3 == 0 ? TombeauMobs.LAPIS : TombeauMobs.OR, fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(SABLE), (p, b) -> {
            Random rnd = new Random(s.seed * 239L);
            for (int i = 0; i < 8; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * (0.3F + 0.6F * rnd.nextFloat()) + 0.015F * t;
                frame4(b, p, cam, Mth.cos(a) * r, 0.2F + 0.01F * t, Mth.sin(a) * r, 0.4F + 0.015F * t, i & 3, a, FxDraw.colA(0xFFFFFF, 0.55F * Mth.clamp(1.0F - t / 30.0F, 0, 1)));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Horakhet

    /** Sillage du piqué : traine de lumiere d'or et quelques plumes qui se detachent. */
    private static void sunWake(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / s.life, 0.0F, 1.0F), fade = (1.0F - u) * Mth.clamp(t / 1.5F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F * (1.0F - 0.5F * u), s.seed, FxDraw.col(TombeauMobs.SOLEIL, 0.55F * fade));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.35F, -s.seed, FxDraw.col(0xFFFFFF, 0.4F * fade));
        });
        if (s.seed % 3 == 0) out.submitCustomGeometry(ps, FxDraw.translucent(PLUME_OR), (p, b) ->
                frame4(b, p, cam, 0.2F * Mth.sin(t * 0.3F), -0.03F * t, 0.2F * Mth.cos(t * 0.3F), 0.22F, s.seed & 3, t * 0.15F, FxDraw.colA(0xFFFFFF, fade)));
    }

    /** Serres : trois entailles d'or qui s'ouvrent sur la cible, eclair blanc. */
    private static void goldRake(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float roll = (s.seed % 2 == 0 ? 0.5F : -0.5F);
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES), (p, b) ->
                FxDraw.billboardUV(b, p, cam, 0, 0, 0, s.radius * (0.6F + 0.45F * open), roll, 0, 0, 1, 1, FxDraw.col(0xFFFFFF, fade), FxDraw.FULL));
        if (t < 4) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F * (1.0F - t / 4.0F) + 0.3F, 0, FxDraw.col(TombeauMobs.SOLEIL, 0.7F * (1.0F - t / 4.0F))));
    }

    /** Rayon de Re : faisceau du disque jusqu'au sol (longueur horizontale = rayon, chute = delay / 10), coeur blanc qui
     *  palpite, eclat aux deux bouts. */
    private static void raRay(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, on = Mth.clamp(t / 2.0F, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F), k = on * fade;
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f to = new Vector3f(-Mth.sin(yaw) * s.radius, -s.delay / 10.0F, Mth.cos(yaw) * s.radius), from = new Vector3f();
        Vector3f reach = new Vector3f(to).mul(Mth.clamp(t / 2.0F, 0.0F, 1.0F));
        float pulse = 1.0F + 0.15F * Mth.sin(t * 1.7F);
        out.submitCustomGeometry(ps, FxDraw.additive(RAYON), (p, b) -> {
            FxDraw.ribbon(b, p, cam, from, reach, 0.22F * pulse, 0.42F * pulse, 0, 1, FxDraw.col(0xFFFFFF, k), FxDraw.col(0xFFFFFF, k));
            FxDraw.ribbon(b, p, cam, from, reach, 0.5F * pulse, 0.8F * pulse, 0, 1, FxDraw.col(TombeauMobs.SOLEIL, 0.45F * k), FxDraw.col(TombeauMobs.SOLEIL, 0.45F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F * pulse, t * 0.1F, FxDraw.col(0xFFFFFF, 0.8F * k));
            if (t >= 2) FxDraw.billboard(b, p, cam, to.x, to.y + 0.3F, to.z, 1.3F * pulse, -t * 0.1F, FxDraw.col(TombeauMobs.SOLEIL, 0.9F * k));
        });
    }

    /** Brulure : le disque d'Aton se grave sous la cible (rayons a mains), puis eclate en flammes au moment du rayon. */
    private static void atenBurn(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), R = s.radius;
        float grow = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F)), after = Math.max(0.0F, t - d), fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(DISQUE_RE), (p, b) -> {
            float k = t < d ? 0.4F + 0.6F * grow : Math.max(0.0F, 1.0F - after / 10.0F);
            FxDraw.ground(b, p, 0, 0.05F, 0, R * (0.6F + 0.5F * grow + 0.04F * after), t * 0.04F, FxDraw.col(0xFFFFFF, k));
        });
        if (t < d) return;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            float k = Mth.clamp(1.0F - after / 7.0F, 0.0F, 1.0F);
            FxDraw.ground(b, p, 0, 0.07F, 0, R * (0.8F + 1.4F * FxDraw.ease(Mth.clamp(after / 7.0F, 0, 1))), s.seed, FxDraw.col(TombeauMobs.SOLEIL, k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(LUEUR), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, R * 1.1F, 0, FxDraw.col(0xFF8A1C, 0.5F * fade));
            float k = Mth.clamp(1.0F - after / 4.0F, 0.0F, 1.0F);
            if (k > 0) FxDraw.billboard(b, p, cam, 0, 0.6F, 0, 1.6F * (1.2F - k), 0, FxDraw.col(0xFFFFFF, k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FEU), (p, b) -> {
            Random rnd = new Random(s.seed * 241L);
            for (int i = 0; i < 9; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, r = R * 0.8F * Mth.sqrt(rnd.nextFloat()), ph = rnd.nextFloat() * 10;
                float h = (0.8F + 0.6F * rnd.nextFloat()) * FxDraw.ease(Mth.clamp(after / 3.0F, 0, 1)) * fade * (0.85F + 0.15F * Mth.sin(t * 0.7F + ph));
                int f = ((int) (t * 0.5F + ph)) & 3;
                upright(b, p, cam, Mth.cos(ang) * r, 0.0F, Mth.sin(ang) * r, h * 0.35F, h, f * 0.25F, f * 0.25F + 0.25F, FxDraw.col(0xFFFFFF, 0.9F));
            }
        });
    }

    /** Plume d'or : tourne en filant, petit halo et traine doree. */
    private static void goldFeather(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.35F, 0, FxDraw.col(TombeauMobs.SOLEIL, 0.35F));
            for (int i = 0; i < Math.min(5, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.18F - i * 0.03F, 0, FxDraw.col(TombeauMobs.SOLEIL, 0.3F * (1.0F - i / 5.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PLUME_OR), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.38F, s.seed & 3, s.age * 0.5F, 0xFFFFFFFF));
    }

    /** Mort : plumes d'or qui s'envolent puis retombent en se balancant, paillettes. */
    private static void goldFeathersFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 15.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(PLUME_OR), (p, b) -> {
            Random rnd = new Random(s.seed * 251L);
            for (int i = 0; i < 16; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = s.radius * (0.4F + 0.6F * rnd.nextFloat()), ph = rnd.nextFloat() * 6;
                float burst = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
                float y = 0.5F * burst * rnd.nextFloat() - 0.018F * Math.max(0.0F, t - 6.0F);
                float sway = 0.22F * Mth.sin(t * 0.18F + ph) * Mth.clamp((t - 4.0F) / 8.0F, 0.0F, 1.0F);
                frame4(b, p, cam, Mth.cos(a) * sp * burst + sway, Math.max(-0.75F, y), Mth.sin(a) * sp * burst, 0.2F, i & 3, ph + Mth.sin(t * 0.18F + ph) * 0.8F,
                        FxDraw.colA(0xFFFFFF, 0.95F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 257L);
            for (int i = 0; i < 10; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * rnd.nextFloat();
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.3F - 0.015F * t + rnd.nextFloat() * 0.4F, Mth.sin(a) * r, 0.07F, 0, FxDraw.col(TombeauMobs.SOLEIL, fade));
            }
        });
    }
}
