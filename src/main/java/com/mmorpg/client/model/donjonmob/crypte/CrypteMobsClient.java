package com.mmorpg.client.model.donjonmob.crypte;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.entity.donjonmob.crypte.CrypteMobs;
import com.mmorpg.entity.donjonmob.crypte.MousserainAnims;
import com.mmorpg.entity.donjonmob.crypte.MousserainEntity;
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
            NUAGE = tex("nuage"), VOILE = tex("voile");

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
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(MousserainModel.LAYER, MousserainModel::createBodyLayer);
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
}
