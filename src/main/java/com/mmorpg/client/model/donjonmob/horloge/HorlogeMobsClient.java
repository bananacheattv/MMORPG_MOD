package com.mmorpg.client.model.donjonmob.horloge;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.horloge.RouagierAnims;
import com.mmorpg.entity.donjonmob.horloge.RouagierEntity;
import com.mmorpg.entity.donjonmob.horloge.PendulierAnims;
import com.mmorpg.entity.donjonmob.horloge.PendulierEntity;
import com.mmorpg.entity.donjonmob.horloge.CoucoulameAnims;
import com.mmorpg.entity.donjonmob.horloge.CoucoulameEntity;
import com.mmorpg.entity.donjonmob.horloge.RemontoirAnims;
import com.mmorpg.entity.donjonmob.horloge.RemontoirEntity;
import com.mmorpg.entity.donjonmob.horloge.ChronophageAnims;
import com.mmorpg.entity.donjonmob.horloge.ChronophageEntity;
import com.mmorpg.entity.donjonmob.horloge.HorlogeMobs;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Tour de l'Horloge : rendus, couches de modele et peintres des tirs et des zones. */
public final class HorlogeMobsClient {
    private static final Identifier ENGRENAGE = tex("engrenage"), ROUAGE = tex("grand_rouage"), CADRAN = tex("cadran"), CADRAN_T = tex("cadran_temps"),
            AIGUILLE = tex("aiguille"), LAME = tex("lame"), LAITON = tex("laiton"), BOIS = tex("bois"), PLUME = tex("plume"), SABLE = tex("sable"), TEMPS = tex("temps");

    private HorlogeMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/horloge_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(HorlogeMobs.ROUAGIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RouagierModel.LAYER), RouagierModel.animations(), RouagierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "rouagier", RouagierAnims.COUNT, 0.9F, RouagierEntity.RENDER_SCALE));
        event.registerEntityRenderer(HorlogeMobs.PENDULIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(PendulierModel.LAYER), PendulierModel.animations(), PendulierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "pendulier", PendulierAnims.COUNT, 0.6F, PendulierEntity.RENDER_SCALE));
        event.registerEntityRenderer(HorlogeMobs.COUCOULAME.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CoucoulameModel.LAYER), CoucoulameModel.animations(), CoucoulameAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "corps", 0.1F),
                "coucoulame", CoucoulameAnims.COUNT, 0.4F, CoucoulameEntity.RENDER_SCALE));
        event.registerEntityRenderer(HorlogeMobs.REMONTOIR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(RemontoirModel.LAYER), RemontoirModel.animations(), RemontoirAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.25F),
                "remontoir", RemontoirAnims.COUNT, 0.6F, RemontoirEntity.RENDER_SCALE));
        event.registerEntityRenderer(HorlogeMobs.CHRONOPHAGE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ChronophageModel.LAYER), ChronophageModel.animations(), ChronophageAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "chronophage", ChronophageAnims.COUNT, 0.6F, ChronophageEntity.RENDER_SCALE));

        MobFxStyles.hazard(RouagierEntity.STYLE_DENTS, (s, ps, out, cam) -> slam(s, ps, out, cam, LAITON, HorlogeMobs.LAITON));
        MobFxStyles.hazard(RouagierEntity.STYLE_TRAIT, HorlogeMobsClient::trail);
        MobFxStyles.shot(RouagierEntity.STYLE_ENGRENAGE, (s, ps, out, cam) -> orb(s, ps, out, cam, ENGRENAGE, HorlogeMobs.LAITON, 0.75F));
        MobFxStyles.hazard(RouagierEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.LAITON));
        MobFxStyles.hazard(RouagierEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, LAITON, HorlogeMobs.CUIVRE));
        MobFxStyles.hazard(PendulierEntity.STYLE_BALANCE, (s, ps, out, cam) -> sweep(s, ps, out, cam, HorlogeMobs.TEMPS));
        MobFxStyles.hazard(PendulierEntity.STYLE_LAME, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.TEMPS));
        MobFxStyles.hazard(PendulierEntity.STYLE_PIC, HorlogeMobsClient::spike);
        MobFxStyles.hazard(PendulierEntity.STYLE_ONDE, (s, ps, out, cam) -> dial(s, ps, out, cam, CADRAN, BOIS, HorlogeMobs.LAITON));
        MobFxStyles.hazard(PendulierEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.BLANC));
        MobFxStyles.hazard(PendulierEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, BOIS, HorlogeMobs.BOIS));
        MobFxStyles.shot(CoucoulameEntity.STYLE_PLUME, (s, ps, out, cam) -> orb(s, ps, out, cam, LAME, HorlogeMobs.BLANC, 0.55F));
        MobFxStyles.hazard(CoucoulameEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.BLANC));
        MobFxStyles.hazard(CoucoulameEntity.STYLE_TRAIT, HorlogeMobsClient::trail);
        MobFxStyles.hazard(CoucoulameEntity.STYLE_COUCOU, (s, ps, out, cam) -> ring(s, ps, out, cam, HorlogeMobs.ROUGE, PLUME));
        MobFxStyles.hazard(CoucoulameEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PLUME, HorlogeMobs.ROUGE));
        MobFxStyles.hazard(RemontoirEntity.STYLE_ESTOC, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.BLANC));
        MobFxStyles.shot(RemontoirEntity.STYLE_BALLE, (s, ps, out, cam) -> orb(s, ps, out, cam, null, HorlogeMobs.LAITON, 0.35F));
        MobFxStyles.hazard(RemontoirEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.LAITON));
        MobFxStyles.hazard(RemontoirEntity.STYLE_CIBLE, HorlogeMobsClient::mark);
        MobFxStyles.hazard(RemontoirEntity.STYLE_CHOC, (s, ps, out, cam) -> slam(s, ps, out, cam, LAITON, HorlogeMobs.LAITON));
        MobFxStyles.hazard(RemontoirEntity.STYLE_FEU, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.CUIVRE));
        MobFxStyles.hazard(RemontoirEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, BOIS, HorlogeMobs.ROUGE));
        MobFxStyles.shot(ChronophageEntity.STYLE_AIGUILLE, (s, ps, out, cam) -> orb(s, ps, out, cam, AIGUILLE, HorlogeMobs.TEMPS, 0.6F));
        MobFxStyles.hazard(ChronophageEntity.STYLE_ECLAT, (s, ps, out, cam) -> pop(s, ps, out, cam, HorlogeMobs.TEMPS));
        MobFxStyles.hazard(ChronophageEntity.STYLE_SABLIER, HorlogeMobsClient::hourglass);
        MobFxStyles.hazard(ChronophageEntity.STYLE_ARRET, (s, ps, out, cam) -> dial(s, ps, out, cam, CADRAN_T, TEMPS, HorlogeMobs.TEMPS));
        MobFxStyles.hazard(ChronophageEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, SABLE, HorlogeMobs.TEMPS));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(RouagierModel.LAYER, RouagierModel::createBodyLayer);
        event.registerLayerDefinition(PendulierModel.LAYER, PendulierModel::createBodyLayer);
        event.registerLayerDefinition(CoucoulameModel.LAYER, CoucoulameModel::createBodyLayer);
        event.registerLayerDefinition(RemontoirModel.LAYER, RemontoirModel::createBodyLayer);
        event.registerLayerDefinition(ChronophageModel.LAYER, ChronophageModel::createBodyLayer);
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
                    FxDraw.billboard(b, p, cam, -d[1] * x, y, d[0] * x, w, 0, FxDraw.col(k == 0 ? 0xFFFFFF : HorlogeMobs.LAITON, f));
                }
            }
        });
    }


    /** Charge : poussiere et etincelles de laiton le long de la trajectoire. */
    private static void trail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] d = ahead(s.yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 233L);
            for (int i = 0; i < 36; i++) {
                float z = s.radius * i / 36.0F, t = s.age - 10.0F * i / 36.0F;
                if (t < 0 || t > 9) continue;
                float x = (rnd.nextFloat() - 0.5F) * 0.8F;
                FxDraw.billboard(b, p, cam, d[0] * z - d[1] * x, 0.15F + 0.05F * t + rnd.nextFloat() * 0.3F, d[1] * z + d[0] * x, 0.18F + 0.03F * t, 0,
                        FxDraw.col(i % 3 == 0 ? HorlogeMobs.BLANC : HorlogeMobs.LAITON, 0.8F * (1 - t / 9.0F)));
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

    /** Onde portee par un grand cadran au sol dont les aiguilles s'emballent. */
    private static void dial(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier face, Identifier debris, int color) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.delay), 0, 1), f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(face), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, 0.8F + (s.radius - 0.8F) * u, s.age * 0.25F, FxDraw.colA(0xFFFFFF, 0.8F * f)));
        ring(s, ps, out, cam, color, debris);
    }

    /** Lame qui sort du sol le long de la fente. */
    private static void spike(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float f = fade(s, 8.0F), h = Mth.clamp(s.age / 3.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(LAME), (p, b) -> {
            Random rnd = new Random(s.seed * 151L);
            for (int i = 0; i < 3; i++) {
                float x = (rnd.nextFloat() - 0.5F) * 0.6F, z = (rnd.nextFloat() - 0.5F) * 0.6F, size = (i == 0 ? 0.7F : 0.42F) * h;
                FxDraw.billboard(b, p, cam, x, size * 0.8F, z, size, -0.785F + (rnd.nextFloat() - 0.5F) * 0.5F, FxDraw.colA(0xFFFFFF, f));
            }
        });
        pop(s, ps, out, cam, HorlogeMobs.TEMPS);
    }

    /** Flaque de temps ralenti : cadran au sol et grains qui remontent. */
    private static void hourglass(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 14.0F), r = s.radius * Mth.clamp(0.3F + t / 14.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.translucent(CADRAN_T), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, r, -t * 0.04F, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> FxDraw.ground(b, p, 0, 0.06F, 0, s.radius, 0, FxDraw.col(HorlogeMobs.TEMPS, 0.8F * f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 131L);
            for (int i = 0; i < 28; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, d = r * Mth.sqrt(rnd.nextFloat()), u = ((t * 0.025F + rnd.nextFloat()) % 1.0F);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * d, 0.1F + 1.3F * u, Mth.sin(a) * d, 0.09F, 0, FxDraw.col(i % 2 == 0 ? HorlogeMobs.LAITON : HorlogeMobs.TEMPS, 0.8F * f * (1 - u)));
            }
        });
    }

    /** Cercle qui annonce le point de chute. */
    private static void mark(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float u = Mth.clamp(s.age / Math.max(1.0F, s.life), 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, 0, FxDraw.col(HorlogeMobs.CUIVRE, 0.9F));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * u, s.age * 0.1F, FxDraw.col(HorlogeMobs.BLANC, 0.8F));
        });
    }
}
