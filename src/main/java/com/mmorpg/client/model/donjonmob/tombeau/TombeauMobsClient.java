package com.mmorpg.client.model.donjonmob.tombeau;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.tombeau.ScaraborAnims;
import com.mmorpg.entity.donjonmob.tombeau.ScaraborEntity;
import com.mmorpg.entity.donjonmob.tombeau.TombeauMobs;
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
    private static final Identifier SABLE = tex("sable"), BOULE = tex("boule"), LUEUR = tex("lueur_or"), ONDE = tex("onde_sable");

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
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ScaraborModel.LAYER, ScaraborModel::createBodyLayer);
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
}
