package com.mmorpg.client.model.donjonmob.manoir;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.manoir.CadrevifAnims;
import com.mmorpg.entity.donjonmob.manoir.CadrevifEntity;
import com.mmorpg.entity.donjonmob.manoir.HeaumevideAnims;
import com.mmorpg.entity.donjonmob.manoir.HeaumevideEntity;
import com.mmorpg.entity.donjonmob.manoir.LustrelleAnims;
import com.mmorpg.entity.donjonmob.manoir.LustrelleEntity;
import com.mmorpg.entity.donjonmob.manoir.MajordomeAnims;
import com.mmorpg.entity.donjonmob.manoir.MajordomeEntity;
import com.mmorpg.entity.donjonmob.manoir.ManoirMobs;
import com.mmorpg.entity.donjonmob.manoir.ValseurAnims;
import com.mmorpg.entity.donjonmob.manoir.ValseurEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Manoir des Soupirs : rendus, couches de modele et peintres des tirs et des zones. */
public final class ManoirMobsClient {
    private static final Identifier PETALE = tex("petale"), ECLATS = tex("eclats"), CRISTAL = tex("cristal"), PLATEAU = tex("plateau"),
            MAIN = tex("main"), TACHE = tex("tache"), FLAQUE = tex("flaque_peinture"), HEAUME = tex("heaume"), LAME = tex("lame"),
            NOTE = tex("note"), FISSURES = tex("fissures");

    private ManoirMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/manoir_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ManoirMobs.VALSEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(ValseurModel.LAYER), ValseurModel.animations(), ValseurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.2F),
                "valseur", ValseurAnims.COUNT, 0.7F, ValseurEntity.RENDER_SCALE));
        event.registerEntityRenderer(ManoirMobs.LUSTRELLE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(LustrelleModel.LAYER), LustrelleModel.animations(), LustrelleAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.ALWAYS, "tete", 0.1F),
                "lustrelle", LustrelleAnims.COUNT, 0.5F, LustrelleEntity.RENDER_SCALE));
        event.registerEntityRenderer(ManoirMobs.MAJORDOME.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MajordomeModel.LAYER), MajordomeModel.animations(), MajordomeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "majordome", MajordomeAnims.COUNT, 0.5F, MajordomeEntity.RENDER_SCALE));
        event.registerEntityRenderer(ManoirMobs.CADREVIF.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CadrevifModel.LAYER), CadrevifModel.animations(), CadrevifAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.15F),
                "cadrevif", CadrevifAnims.COUNT, 0.8F, CadrevifEntity.RENDER_SCALE));
        event.registerEntityRenderer(ManoirMobs.HEAUMEVIDE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(HeaumevideModel.LAYER), HeaumevideModel.animations(), HeaumevideAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.3F),
                "heaumevide", HeaumevideAnims.COUNT, 0.7F, HeaumevideEntity.RENDER_SCALE));

        MobFxStyles.hazard(ValseurEntity.STYLE_TOURBILLON, ManoirMobsClient::whirl);
        MobFxStyles.hazard(ValseurEntity.STYLE_RONDE, (s, ps, out, cam) -> petalRing(s, ps, out, cam, ManoirMobs.PRUNE));
        MobFxStyles.hazard(ValseurEntity.STYLE_SILLAGE, (s, ps, out, cam) -> wisps(s, ps, out, cam, ManoirMobs.SPECTRE, 10, 0.7F));
        MobFxStyles.hazard(ValseurEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, PETALE, 1, ManoirMobs.PRUNE));
        MobFxStyles.shot(LustrelleEntity.STYLE_CRISTAL, ManoirMobsClient::crystal);
        MobFxStyles.hazard(LustrelleEntity.STYLE_BRIS, (s, ps, out, cam) -> pop(s, ps, out, cam, ManoirMobs.CRISTAL));
        MobFxStyles.hazard(LustrelleEntity.STYLE_FRACAS, ManoirMobsClient::crash);
        MobFxStyles.hazard(LustrelleEntity.STYLE_LUEUR, ManoirMobsClient::flare);
        MobFxStyles.hazard(LustrelleEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, 4, ManoirMobs.CRISTAL));
        MobFxStyles.shot(MajordomeEntity.STYLE_PLATEAU, ManoirMobsClient::tray);
        MobFxStyles.hazard(MajordomeEntity.STYLE_CHOC, (s, ps, out, cam) -> pop(s, ps, out, cam, ManoirMobs.PALE));
        MobFxStyles.hazard(MajordomeEntity.STYLE_CLOCHE, ManoirMobsClient::bellWave);
        MobFxStyles.hazard(MajordomeEntity.STYLE_REVERS, (s, ps, out, cam) -> sweep(s, ps, out, cam, 1.15F));
        MobFxStyles.hazard(MajordomeEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, 4, ManoirMobs.PALE));
        MobFxStyles.hazard(CadrevifEntity.STYLE_REGARD, ManoirMobsClient::gaze);
        MobFxStyles.hazard(CadrevifEntity.STYLE_MAINS, (s, ps, out, cam) -> spikes(s, ps, out, cam, MAIN, 1.5F, ManoirMobs.SPECTRE));
        MobFxStyles.shot(CadrevifEntity.STYLE_PEINTURE, ManoirMobsClient::paint);
        MobFxStyles.hazard(CadrevifEntity.STYLE_FLAQUE, ManoirMobsClient::paintPool);
        MobFxStyles.hazard(CadrevifEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, 4, ManoirMobs.OR));
        MobFxStyles.hazard(HeaumevideEntity.STYLE_ARC, (s, ps, out, cam) -> sweep(s, ps, out, cam, 1.5F));
        MobFxStyles.hazard(HeaumevideEntity.STYLE_LAMES, (s, ps, out, cam) -> spikes(s, ps, out, cam, LAME, 1.7F, ManoirMobs.SPECTRE));
        MobFxStyles.shot(HeaumevideEntity.STYLE_HEAUME, ManoirMobsClient::helm);
        MobFxStyles.hazard(HeaumevideEntity.STYLE_MORSURE, (s, ps, out, cam) -> pop(s, ps, out, cam, ManoirMobs.SPECTRE));
        MobFxStyles.hazard(HeaumevideEntity.STYLE_FIN, (s, ps, out, cam) -> farewell(s, ps, out, cam, ECLATS, 4, ManoirMobs.ACIER));
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ValseurModel.LAYER, ValseurModel::createBodyLayer);
        event.registerLayerDefinition(LustrelleModel.LAYER, LustrelleModel::createBodyLayer);
        event.registerLayerDefinition(MajordomeModel.LAYER, MajordomeModel::createBodyLayer);
        event.registerLayerDefinition(CadrevifModel.LAYER, CadrevifModel::createBodyLayer);
        event.registerLayerDefinition(HeaumevideModel.LAYER, HeaumevideModel::createBodyLayer);
    }

    private static float[] ahead(float yaw) {
        return new float[]{-Mth.sin(yaw * Mth.DEG_TO_RAD), Mth.cos(yaw * Mth.DEG_TO_RAD)};
    }

    private static float fade(MobHazardRenderer.State s, float ticks) {
        return Mth.clamp((s.life - s.age) / ticks, 0.0F, 1.0F);
    }

    /** Valse : rubans de petales qui tournent autour du couple. */
    private static void whirl(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, f = fade(s, 5.0F) * Mth.clamp(t / 3.0F, 0, 1);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                for (int i = 0; i < 22; i++) {
                    float a = t * 0.75F + k * Mth.TWO_PI / 3 - i * 0.11F, r = s.radius * (0.55F + 0.18F * k);
                    FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.35F + 0.55F * k, Mth.sin(a) * r, 0.2F - i * 0.007F, 0,
                            FxDraw.col(k == 1 ? ManoirMobs.PRUNE : ManoirMobs.SPECTRE, f * (1.0F - i / 22.0F)));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALE), (p, b) -> {
            Random rnd = new Random(s.seed * 181L);
            for (int i = 0; i < 26; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.6F, r = s.radius * (0.4F + 0.6F * rnd.nextFloat());
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.2F + 1.6F * rnd.nextFloat(), Mth.sin(a) * r, 0.13F, t * 0.4F + i, FxDraw.colA(0xFFFFFF, f));
            }
        });
    }

    /** Ronde : couronne de petales qui court au sol jusqu'au rayon. */
    private static void petalRing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), r = 0.6F + (s.radius - 0.6F) * u, f = fade(s, 9.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r / 0.86F, s.seed, FxDraw.col(color, f));
            FxDraw.ground(b, p, 0, 0.06F, 0, r / 0.95F, -s.seed, FxDraw.col(ManoirMobs.SPECTRE, 0.7F * f));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PETALE), (p, b) -> {
            Random rnd = new Random(s.seed * 191L);
            for (int i = 0; i < 44; i++) {
                float a = (i + rnd.nextFloat()) / 44.0F * Mth.TWO_PI + u, y = 0.15F + 0.7F * rnd.nextFloat() * Math.abs(Mth.sin(t * 0.25F + i));
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.16F, t * 0.3F + i, FxDraw.colA(0xFFFFFF, f));
            }
        });
    }

    /** Trainee de brume spectrale. */
    private static void wisps(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color, int n, float spread) {
        float f = fade(s, 12.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 193L);
            for (int i = 0; i < n; i++) {
                FxDraw.billboard(b, p, cam, (rnd.nextFloat() - 0.5F) * spread * 2, 0.2F + rnd.nextFloat() * 1.6F + 0.02F * s.age,
                        (rnd.nextFloat() - 0.5F) * spread * 2, 0.2F + 0.15F * rnd.nextFloat(), 0, FxDraw.col(color, 0.6F * f));
            }
        });
    }

    /** Mort : debris (ou petales) qui retombent en couronne et l'ame qui s'eleve. cells = images cote a cote dans la texture. */
    private static void farewell(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier debris, int cells, int color) {
        float t = s.age, f = fade(s, 14.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(debris), (p, b) -> {
            Random rnd = new Random(s.seed * 197L);
            for (int i = 0; i < 24; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.03F + 0.07F * rnd.nextFloat(), vy = 0.12F + 0.18F * rnd.nextFloat();
                float y = vy * t - 0.02F * t * t, r = sp * Math.min(t, vy / 0.02F);
                float u = (i % cells) / (float) cells;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, Math.max(0.08F, y + 0.5F * Mth.clamp(1 - t / 12.0F, 0, 1)), Mth.sin(a) * r,
                        0.1F + 0.07F * rnd.nextFloat(), y > 0 ? t * 0.4F + i : i, u, 0, u + 1.0F / cells, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * Mth.clamp(t / 8.0F, 0, 1), s.seed, FxDraw.col(color, 0.4F * f));
            for (int i = 0; i < 10; i++) {
                float y = 0.8F + 0.06F * t - i * 0.14F;
                FxDraw.billboard(b, p, cam, 0.25F * Mth.sin(t * 0.2F + i * 0.5F), y, 0.25F * Mth.cos(t * 0.2F + i * 0.5F), 0.3F - i * 0.025F, 0,
                        FxDraw.col(ManoirMobs.SPECTRE, 0.7F * f * (1.0F - i / 10.0F)));
            }
        });
    }

    /** Petit eclatement a l'impact. */
    private static void pop(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, int color) {
        float t = s.age;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.4F + 0.1F * t), 0, FxDraw.col(color, 0.9F * Mth.clamp(1 - t / 7.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.2F + 0.16F * t), 0, FxDraw.col(0xFFFFFF, 0.8F * Mth.clamp(1 - t / 9.0F, 0, 1))));
    }

    /** Eclat de cristal en vol : pointe orientee selon la trajectoire, halo et trainee. */
    private static void crystal(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        if (s.trail.size() < 2) return;
        Vector3f back = new Vector3f(s.trail.get(1));
        if (back.lengthSquared() < 1e-6F) return;
        Vector3f dir = back.negate().normalize();
        out.submitCustomGeometry(ps, FxDraw.translucent(CRISTAL), (p, b) ->
                FxDraw.ribbon(b, p, cam, new Vector3f(dir).mul(-0.3F), new Vector3f(dir).mul(0.3F), 0.13F, 0.13F, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.28F, 0, FxDraw.col(ManoirMobs.SPECTRE, 0.7F));
            for (int i = 1; i < 10; i++) {
                Vector3f q = new Vector3f(dir).mul(-0.18F * i - 0.2F);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.13F - i * 0.011F, 0, FxDraw.col(ManoirMobs.CRISTAL, 0.7F * (1.0F - i / 10.0F)));
            }
        });
    }

    /** Le lustre s'ecrase : cercle d'alerte, puis fissures, gerbe de cristal et onde. */
    private static void crash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, after = t - s.delay, f = fade(s, 10.0F);
        if (after < 0) {
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, s.seed, FxDraw.col(ManoirMobs.SPECTRE, 0.8F));
                FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * t / Math.max(1, s.delay), -s.seed, FxDraw.col(0xFFFFFF, 0.6F));
            });
            return;
        }
        out.submitCustomGeometry(ps, FxDraw.translucent(FISSURES), (p, b) -> FxDraw.ground(b, p, 0, 0.04F, 0, s.radius, s.seed, FxDraw.colA(0xFFFFFF, f)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.5F + 0.14F * after), s.seed, FxDraw.col(0xFFFFFF, Mth.clamp(1 - after / 8.0F, 0, 1))));
        out.submitCustomGeometry(ps, FxDraw.translucent(ECLATS), (p, b) -> {
            Random rnd = new Random(s.seed * 199L);
            for (int i = 0; i < 36; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.08F + 0.14F * rnd.nextFloat(), vy = 0.14F + 0.24F * rnd.nextFloat();
                float y = vy * after - 0.024F * after * after, r = sp * Math.min(after, vy / 0.024F), u = (i & 3) * 0.25F;
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * r, Math.max(0.07F, y), Mth.sin(a) * r, 0.14F, y > 0 ? after + i : i,
                        u, 0, u + 0.25F, 1, FxDraw.colA(0xFFFFFF, f), FxDraw.FULL);
            }
        });
    }

    /** Les bougies flambent : sphere de lumiere et rayons. */
    private static void flare(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / 7.0F, 0, 1), f = fade(s, 10.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 1.0F + 2.5F * u, 0, FxDraw.col(ManoirMobs.PALE, 0.8F * Mth.clamp(1 - t / 10.0F, 0, 1)));
            for (int i = 0; i < 90; i++) {
                float y = 1 - 2 * (i + 0.5F) / 90.0F, r = Mth.sqrt(1 - y * y), a = i * 2.39996F, d = s.radius * u;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r * d, y * d * 0.6F, Mth.sin(a) * r * d, 0.14F, 0, FxDraw.col(ManoirMobs.CRISTAL, f));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * u, 0, FxDraw.col(ManoirMobs.SPECTRE, 0.7F * f));
        });
    }

    /** Plateau d'argent qui file a plat en tournoyant. */
    private static void tray(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(PLATEAU), (p, b) -> {
            FxDraw.ground(b, p, 0, 0, 0, 0.55F, s.age * 0.9F, 0xFFFFFFFF);
            FxDraw.billboardUV(b, p, cam, 0, 0, 0, 0.3F, s.age * 0.9F, 0, 0, 1, 1, FxDraw.colA(0xFFFFFF, 0.6F), FxDraw.FULL);
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 1; i < Math.min(8, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.3F - i * 0.03F, 0, FxDraw.col(ManoirMobs.PALE, 0.5F * (1.0F - i / 8.0F)));
            }
        });
    }

    /** Clochette : onde fine et notes qui sautillent sur son front. */
    private static void bellWave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = Mth.clamp(t / Math.max(1.0F, s.delay), 0, 1), r = 0.6F + (s.radius - 0.6F) * u, f = fade(s, 8.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r / 0.86F, 0, FxDraw.col(ManoirMobs.OR, f));
            FxDraw.ground(b, p, 0, 0.25F, 0, r / 0.92F, 1, FxDraw.col(ManoirMobs.PALE, 0.6F * f));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(NOTE), (p, b) -> {
            for (int i = 0; i < 14; i++) {
                float a = i / 14.0F * Mth.TWO_PI + s.seed, y = 0.45F + 0.3F * Mth.sin(t * 0.5F + i);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, y, Mth.sin(a) * r, 0.2F, 0.25F * Mth.sin(t * 0.3F + i), FxDraw.colA(0xFFFFFF, f));
            }
        });
    }

    /** Arc tranchant devant le mob (revers, taille) : reach = hauteur de la demi-ouverture en radians. */
    private static void sweep(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, float half) {
        float[] f = ahead(s.yaw);
        float t = s.age, u = Mth.clamp(t / 4.0F, 0.05F, 1.0F), fd = fade(s, 6.0F);
        Vector3f e1 = new Vector3f(f[0], 0, f[1]), e2 = new Vector3f(-f[1], 0, f[0]), c = new Vector3f(0, 0, 0);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.SLASH), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.45F, s.radius, -half, -half + 2 * half * u, 20, FxDraw.col(ManoirMobs.PALE, fd));
            FxDraw.arc(b, p, new Vector3f(0, -0.25F, 0), e1, e2, s.radius * 0.5F, s.radius * 0.92F, -half, -half + 2 * half * u, 20,
                    FxDraw.col(ManoirMobs.PRUNE, 0.8F * fd));
        });
    }

    /** Regard : deux faisceaux et des anneaux qui s'elargissent devant le tableau. */
    private static void gaze(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float[] f = ahead(s.yaw);
        float t = s.age, u = Mth.clamp(t / 4.0F, 0, 1), fd = fade(s, 6.0F), len = s.radius * u;
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int e = -1; e <= 1; e += 2) {
                for (int i = 0; i < 34; i++) {
                    float k = i / 33.0F, d = len * k, side = e * (0.12F + 0.55F * k);
                    FxDraw.billboard(b, p, cam, f[0] * d - f[1] * side, -0.5F * k, f[1] * d + f[0] * side, 0.14F + 0.3F * k, 0,
                            FxDraw.col(ManoirMobs.SPECTRE, 0.75F * fd * (1.0F - 0.6F * k)));
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) -> {
            for (int i = 0; i < 4; i++) {
                float k = (t / 8.0F + i / 4.0F) % 1.0F, d = len * k;
                FxDraw.billboard(b, p, cam, f[0] * d, -0.5F * k, f[1] * d, 0.3F + 1.1F * k, i, FxDraw.col(ManoirMobs.PALE, fd * (1 - k)));
            }
        });
    }

    /** Ligne : mains ou lames qui jaillissent l'une apres l'autre. */
    private static void spikes(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, Identifier texture, float height, int color) {
        float[] f = ahead(s.yaw);
        float t = s.age, fd = fade(s, 9.0F);
        int n = Math.max(1, (int) (s.radius / 1.1F));
        out.submitCustomGeometry(ps, FxDraw.translucent(texture), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float rise = FxDraw.ease(Mth.clamp(age / 3.0F, 0.0F, 1.0F)) * fd, d = 1.2F + i * 1.1F;
                for (int k = -1; k <= 1; k += 2) {
                    float side = k * 0.28F, h = height * (k < 0 ? 1.0F : 0.7F) * rise;
                    Vector3f base = new Vector3f(f[0] * d - f[1] * side, -0.1F, f[1] * d + f[0] * side);
                    FxDraw.ribbon(b, p, cam, base, new Vector3f(base.x + k * 0.12F, h, base.z), 0.3F, 0.3F, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF);
                }
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float age = t - s.delay - i * 2;
                if (age < 0) continue;
                float d = 1.2F + i * 1.1F;
                FxDraw.ground(b, p, f[0] * d, 0.04F + i * 0.001F, f[1] * d, 0.8F, i, FxDraw.col(color, fd * Mth.clamp(1 - age / 20.0F, 0.2F, 1)));
            }
        });
    }

    /** Paquet de peinture en vol. */
    private static void paint(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(TACHE), (p, b) -> {
            FxDraw.billboardUV(b, p, cam, 0, 0, 0, 0.36F, s.age * 0.4F, 0, 0, 1, 1, 0xFFFFFFFF, FxDraw.FULL);
            for (int i = 1; i < Math.min(8, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboardUV(b, p, cam, q.x, q.y, q.z, 0.22F - i * 0.022F, i, 0, 0, 1, 1, 0xFFFFFFFF, FxDraw.FULL);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(ManoirMobs.PRUNE, 0.6F)));
    }

    private static void paintPool(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fd = fade(s, 14.0F), grow = FxDraw.ease(Mth.clamp(t / 5.0F, 0.15F, 1.0F));
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, s.radius * grow, s.seed, FxDraw.colA(0xFFFFFF, fd)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Random rnd = new Random(s.seed * 211L);
            for (int i = 0; i < 12; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * 0.8F * rnd.nextFloat(), k = (t / 16.0F + rnd.nextFloat()) % 1.0F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, 0.08F + 0.5F * k, Mth.sin(a) * r, 0.12F * (1 - k) + 0.03F, 0,
                        FxDraw.col(i % 2 == 0 ? ManoirMobs.PRUNE : ManoirMobs.SPECTRE, fd * (1 - k)));
            }
        });
    }

    /** Le heaume en vol : il tournoie, yeux allumes. */
    private static void helm(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(HEAUME), (p, b) ->
                FxDraw.billboardUV(b, p, cam, 0, 0, 0, 0.45F, 0.35F * Mth.sin(s.age * 0.8F), 0, 0, 1, 1, 0xFFFFFFFF, FxDraw.FULL));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            for (int i = 1; i < Math.min(9, s.trail.size()); i++) {
                Vector3f q = s.trail.get(i);
                FxDraw.billboard(b, p, cam, q.x, q.y, q.z, 0.32F - i * 0.03F, 0, FxDraw.col(ManoirMobs.SPECTRE, 0.55F * (1.0F - i / 9.0F)));
            }
        });
    }
}
