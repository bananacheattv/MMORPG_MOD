package com.mmorpg.client.model.donjonmob.galion;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.client.model.donjonmob.MobShotRenderer;
import com.mmorpg.entity.donjonmob.galion.BrumelinAnims;
import com.mmorpg.entity.donjonmob.galion.BrumelinEntity;
import com.mmorpg.entity.donjonmob.galion.CrabesqueAnims;
import com.mmorpg.entity.donjonmob.galion.CrabesqueEntity;
import com.mmorpg.entity.donjonmob.galion.GalionMobs;
import com.mmorpg.entity.donjonmob.galion.GoelandeAnims;
import com.mmorpg.entity.donjonmob.galion.GoelandeEntity;
import com.mmorpg.entity.donjonmob.galion.MortierAnims;
import com.mmorpg.entity.donjonmob.galion.MortierEntity;
import com.mmorpg.entity.donjonmob.galion.NoyeurAnims;
import com.mmorpg.entity.donjonmob.galion.NoyeurEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs du Galion des Brumes : rendus, couches de modele et peintres des tirs et des zones. */
public final class GalionMobsClient {
    private static final Identifier ESTOC = tex("estoc"), GOUTTES = tex("gouttes"), HARPON = tex("harpon"), CORDE = tex("corde"),
            VAGUE = tex("vague"), ECUME = tex("ecume"), FLAQUE = tex("flaque_eau"),
            CLAQUE = tex("claque"), TOURBILLON = tex("tourbillon"), BULLE = tex("bulle"),
            BOMBE = tex("bombe"), EXPLOSION = tex("explosion"), FUMEE = tex("fumee_poudre"), BRULURE = tex("brulure"), CIBLE = tex("cible"),
            VOLUTE = tex("volute"), GRIFFES = tex("griffes"), MOUETTE = tex("mouette"), PLUME = tex("plume"), ONDE_CRI = tex("onde_cri"), VENT = tex("vent"),
            GRIFFES_ARC = tex("griffes_arc"), LAMBEAU = tex("lambeau"), BROUILLARD = tex("brouillard_sol");

    private GalionMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/galion_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(GalionMobs.NOYEUR.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(NoyeurModel.LAYER), NoyeurModel.animations(), NoyeurAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "noyeur", NoyeurAnims.COUNT, 0.7F, NoyeurEntity.RENDER_SCALE));
        MobFxStyles.hazard(NoyeurEntity.STYLE_ESTOC, GalionMobsClient::thrustJet);
        MobFxStyles.shot(NoyeurEntity.STYLE_HARPON, GalionMobsClient::harpoon);
        MobFxStyles.hazard(NoyeurEntity.STYLE_RAPPEL, GalionMobsClient::reel);
        MobFxStyles.hazard(NoyeurEntity.STYLE_DEFERLANTE, GalionMobsClient::wave);
        MobFxStyles.hazard(NoyeurEntity.STYLE_GERBE, GalionMobsClient::splash);
        MobFxStyles.hazard(NoyeurEntity.STYLE_FLAQUE, GalionMobsClient::puddle);
        event.registerEntityRenderer(GalionMobs.CRABESQUE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(CrabesqueModel.LAYER), CrabesqueModel.animations(), CrabesqueAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "yeux", 0.3F),
                "crabesque", CrabesqueAnims.COUNT, 0.8F, CrabesqueEntity.RENDER_SCALE));
        MobFxStyles.hazard(CrabesqueEntity.STYLE_CLAQUE, GalionMobsClient::clawSnap);
        MobFxStyles.hazard(CrabesqueEntity.STYLE_TOURBILLON, GalionMobsClient::whirl);
        MobFxStyles.hazard(CrabesqueEntity.STYLE_SILLAGE, GalionMobsClient::foamTrail);
        MobFxStyles.shot(CrabesqueEntity.STYLE_BULLE, GalionMobsClient::bubble);
        MobFxStyles.hazard(CrabesqueEntity.STYLE_ECLAT, GalionMobsClient::bubblePop);
        event.registerEntityRenderer(GalionMobs.MORTIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(MortierModel.LAYER), MortierModel.animations(), MortierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "mortier", MortierAnims.COUNT, 0.5F, MortierEntity.RENDER_SCALE));
        MobFxStyles.shot(MortierEntity.STYLE_BOMBE, GalionMobsClient::shell);
        MobFxStyles.hazard(MortierEntity.STYLE_CIBLE, GalionMobsClient::target);
        MobFxStyles.hazard(MortierEntity.STYLE_EXPLOSION, GalionMobsClient::blast);
        MobFxStyles.hazard(MortierEntity.STYLE_BOUCHE, GalionMobsClient::muzzle);
        MobFxStyles.hazard(MortierEntity.STYLE_FAUCHE, GalionMobsClient::fireSwing);
        event.registerEntityRenderer(GalionMobs.GOELANDE.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(GoelandeModel.LAYER), GoelandeModel.animations(), GoelandeAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "goelande", GoelandeAnims.COUNT, 0.5F, GoelandeEntity.RENDER_SCALE));
        MobFxStyles.hazard(GoelandeEntity.STYLE_SILLAGE, GalionMobsClient::mistWake);
        MobFxStyles.hazard(GoelandeEntity.STYLE_GRIFFE, GalionMobsClient::talonRake);
        MobFxStyles.shot(GoelandeEntity.STYLE_MOUETTE, GalionMobsClient::ghostGull);
        MobFxStyles.hazard(GoelandeEntity.STYLE_ECLAT, GalionMobsClient::gullBurst);
        MobFxStyles.hazard(GoelandeEntity.STYLE_CRI, GalionMobsClient::screech);
        MobFxStyles.hazard(GoelandeEntity.STYLE_BOURRASQUE, GalionMobsClient::gust);
        MobFxStyles.hazard(GoelandeEntity.STYLE_PLUMES, GalionMobsClient::featherFall);
        event.registerEntityRenderer(GalionMobs.BRUMELIN.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(BrumelinModel.LAYER), BrumelinModel.animations(), BrumelinAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "brumelin", BrumelinAnims.COUNT, 0.45F, BrumelinEntity.RENDER_SCALE));
        MobFxStyles.hazard(BrumelinEntity.STYLE_TAILLADE, GalionMobsClient::clawArc);
        MobFxStyles.hazard(BrumelinEntity.STYLE_VOILE, GalionMobsClient::shroudTear);
        MobFxStyles.hazard(BrumelinEntity.STYLE_VOLUTE, GalionMobsClient::wraithWisp);
        MobFxStyles.hazard(BrumelinEntity.STYLE_GLAS, GalionMobsClient::bellToll);
        MobFxStyles.hazard(BrumelinEntity.STYLE_BROUILLARD, GalionMobsClient::fogBank);
        MobFxStyles.hazard(BrumelinEntity.STYLE_LINCEUL, GalionMobsClient::shroudFade);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(NoyeurModel.LAYER, NoyeurModel::createBodyLayer);
        event.registerLayerDefinition(CrabesqueModel.LAYER, CrabesqueModel::createBodyLayer);
        event.registerLayerDefinition(MortierModel.LAYER, MortierModel::createBodyLayer);
        event.registerLayerDefinition(GoelandeModel.LAYER, GoelandeModel::createBodyLayer);
        event.registerLayerDefinition(BrumelinModel.LAYER, BrumelinModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ aides

    /** Bande entre a et b, tournee vers la camera (u le long de a -> b). */
    static void strip(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, Vector3f a, Vector3f c, float w, float u0, float u1, int col) {
        Vector3f view = cam.transform(new Vector3f(0, 0, 1));
        Vector3f side = new Vector3f(c).sub(a).cross(view);
        if (side.lengthSquared() < 1e-6F) side.set(0, 1, 0);
        side.normalize(w);
        FxDraw.quad(b, p, new Vector3f(a).sub(side), new Vector3f(c).sub(side), new Vector3f(c).add(side), new Vector3f(a).add(side), u0, 0, u1, 1, col);
    }

    /** Panneau vertical qui tourne autour de l'axe y pour faire face a la camera (pied en (x, y, z)). */
    static void upright(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float w, float h, float u0, float u1, int col) {
        Vector3f r = cam.transform(new Vector3f(1, 0, 0));
        float l = Mth.sqrt(r.x * r.x + r.z * r.z);
        float rx = l < 1e-3F ? 1 : r.x / l * w, rz = l < 1e-3F ? 0 : r.z / l * w;
        FxDraw.quad(b, p, new Vector3f(x - rx, y, z - rz), new Vector3f(x + rx, y, z + rz), new Vector3f(x + rx, y + h, z + rz),
                new Vector3f(x - rx, y + h, z - rz), u0, 0, u1, 1, col);
    }

    /** Cordage : chapelet serre de pastilles le long de la polyligne. */
    static void rope(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, Vector3f[] pts, float w) {
        for (int i = 0; i + 1 < pts.length; i++) {
            Vector3f a = pts[i], c = pts[i + 1];
            float len = a.distance(c);
            int n = Math.max(1, (int) (len / (w * 0.9F)));
            for (int k = 0; k < n; k++) {
                float u = (float) k / n;
                FxDraw.billboardUV(b, p, cam, a.x + (c.x - a.x) * u, a.y + (c.y - a.y) * u, a.z + (c.z - a.z) * u, w, (i * 7 + k) * 0.9F,
                        0, 0, 1, 1, 0xFFFFFFFF, FxDraw.FULL);
            }
        }
    }

    /** Gouttes : image f (0..3) de la planche d'eclaboussure. */
    static void drops(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, int f, float roll, int col) {
        float u0 = Mth.clamp(f, 0, 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    // ------------------------------------------------------------------------------------------ peintres : Noyeur

    /** Estoc : un fuseau d'eau jaillit le long du harpon (2 ticks), s'etire et s'evapore ; gouttes projetees au bout. */
    private static void thrustJet(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        float len = s.radius * (0.55F + 0.45F * grow), back = -0.6F + 0.4F * grow;
        Vector3f a = new Vector3f(dx * back, 0, dz * back), c = new Vector3f(dx * len, -0.08F, dz * len);
        out.submitCustomGeometry(ps, FxDraw.additive(ESTOC), (p, b) -> {
            strip(b, p, cam, a, c, 0.28F * (1.0F - 0.3F * grow), 0, 1, FxDraw.col(0xFFFFFF, fade));
            strip(b, p, cam, a, c, 0.42F, 0, 1, FxDraw.col(GalionMobs.BRUME, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 13L);
            for (int i = 0; i < 4; i++) {
                float u = 0.7F + 0.3F * rnd.nextFloat(), off = (rnd.nextFloat() - 0.5F) * 0.5F;
                drops(b, p, cam, dx * len * u - dz * off, 0.1F * t - 0.03F * t * t, dz * len * u + dx * off, 0.32F + 0.1F * rnd.nextFloat(),
                        (int) (t * 0.8F), rnd.nextFloat() * 6, FxDraw.colA(0xFFFFFF, 0.85F * fade));
            }
        });
    }

    /** Harpon en vol : fer rouille et hampe oriente dans le sens du vol, la corde se deroule derriere jusqu'a la main. */
    private static void harpoon(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        if (s.age < 1.0F) return;                                                         // sens du vol pas encore recu
        Vector3f d = new Vector3f(s.dir).normalize();
        Vector3f tip = new Vector3f(d).mul(0.35F), tail = new Vector3f(d).mul(-1.25F);
        int n = s.trail.size();
        // la corde ne remonte pas plus loin que la main (les premieres positions du client sont peu fiables)
        float maxLen = Math.max(0.0F, s.age * NoyeurEntity.HARPOON_SPEED - 1.25F);
        java.util.List<Vector3f> line = new java.util.ArrayList<>();
        line.add(new Vector3f(tail));
        float run = 0.0F;
        for (int i = 0; i < n && run < maxLen; i++) {
            Vector3f h = s.trail.get(i);
            float sag = -0.05F * i * Math.min(1.0F, i / 3.0F);
            Vector3f q = new Vector3f(h.x, h.y + sag, h.z);
            if (q.dot(d) > -1.25F) continue;                                          // devant le talon : deja couvert
            Vector3f last = line.get(line.size() - 1);
            float seg = last.distance(q);
            if (run + seg > maxLen) {
                q = new Vector3f(last).lerp(q, (maxLen - run) / Math.max(seg, 1e-4F));
                seg = maxLen - run;
            }
            line.add(q);
            run += seg;
        }
        Vector3f[] pts = line.toArray(new Vector3f[0]);
        out.submitCustomGeometry(ps, FxDraw.translucent(CORDE), (p, b) -> rope(b, p, cam, pts, 0.045F));
        out.submitCustomGeometry(ps, FxDraw.translucent(HARPON), (p, b) -> strip(b, p, cam, tail, tip, 0.2F, 0, 1, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            for (int i = 1; i < Math.min(n, 5); i += 2) {
                Vector3f h = s.trail.get(i);
                drops(b, p, cam, h.x, h.y - 0.05F * i, h.z, 0.18F, i % 4, s.age + i, FxDraw.colA(0xFFFFFF, 0.7F * (1.0F - i / 5.0F)));
            }
        });
    }

    /**
     * Rappel : la corde, tendue de la main au point touche, se rembobine en 10 ticks en ramenant le harpon (fer en avant) ;
     * tendue et vibrante si elle ramene une proie, molle si elle revient a vide ; eclaboussure au point d'impact.
     */
    private static void reel(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        boolean caught = s.delay == 1;
        float ext = 1.0F - FxDraw.ease(Mth.clamp((t - 1.0F) / (s.life - 2.0F), 0.0F, 1.0F));
        float len = Math.max(0.3F, s.radius * ext);
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw), drop = -0.45F * ext;
        int n = 14;
        Vector3f[] pts = new Vector3f[n + 1];
        for (int i = 0; i <= n; i++) {
            float u = (float) i / n, dd = len * u;
            float sag = caught ? 0.06F * Mth.sin(u * Mth.PI) * Mth.sin(t * 3.1F) : -0.35F * Mth.sin(u * Mth.PI) * ext;
            pts[i] = new Vector3f(dx * dd, drop * u + sag, dz * dd);
        }
        Vector3f end = pts[n], dir = new Vector3f(dx, 0, dz);
        out.submitCustomGeometry(ps, FxDraw.translucent(CORDE), (p, b) -> rope(b, p, cam, pts, 0.045F));
        out.submitCustomGeometry(ps, FxDraw.translucent(HARPON), (p, b) ->
                strip(b, p, cam, new Vector3f(end).sub(new Vector3f(dir).mul(1.2F)), new Vector3f(end).add(new Vector3f(dir).mul(0.4F)), 0.2F, 0, 1,
                        0xFFFFFFFF));
        if (caught && t < 6) out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            for (int i = 0; i < 3; i++) {
                drops(b, p, cam, end.x + (i - 1) * 0.15F, end.y + 0.1F * i, end.z, 0.45F, (int) (t * 0.7F), i * 2.1F, FxDraw.colA(0xFFFFFF, 0.9F - t * 0.12F));
            }
        });
    }

    /**
     * Deferlante : une lame d'eau se leve au pied du Noyeur et court droit devant (1,1 bloc par tick, comme la zone) ; mur
     * d'eau vert-bleu a crete d'ecume (panneaux face camera, lisibles de cote comme de face), embruns a la crete, ecume qui
     * reste au sol dans son sillage puis se resorbe.
     */
    private static void wave(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int points = Math.max(1, (int) (s.radius / 1.1F));
        float run = points + 1.0F, u = Mth.clamp(t / run, 0.0F, 1.0F);
        float front = 0.6F + Math.min(t, run) * 1.1F;
        float rise = Mth.clamp(t / 2.0F, 0.0F, 1.0F), sink = t <= run ? 1.0F : Mth.clamp(1.0F - (t - run) / 4.0F, 0.0F, 1.0F);
        float h = 1.7F * rise * sink * (1.0F - 0.25F * u);
        float endFade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        // sillage d'ecume
        out.submitCustomGeometry(ps, FxDraw.translucent(ECUME), (p, b) -> {
            for (float d = 0.8F; d < front - 0.4F; d += 0.9F) {
                float age = t - (d - 0.6F) / 1.1F, a = Mth.clamp(1.0F - age / 16.0F, 0.0F, 1.0F) * endFade;
                if (a <= 0.02F) continue;
                FxDraw.ground(b, p, dx * d, 0.03F + d * 0.001F, dz * d, 1.25F, d * 1.7F + s.seed, FxDraw.colA(0xFFFFFF, 0.85F * a));
            }
        });
        if (h > 0.05F) {
            float sx = dz, sz = -dx;                                                     // cote de la lame
            out.submitCustomGeometry(ps, FxDraw.translucent(VAGUE), (p, b) -> {
                for (int k = -2; k <= 2; k++) {
                    float off = k * 0.55F, bob = 0.12F * Mth.sin(t * 1.4F + k * 1.7F), back = Math.abs(k) * 0.25F;
                    float hh = h * (1.0F - Math.abs(k) * 0.16F) + bob;
                    float x = dx * (front - back) + sx * off, z = dz * (front - back) + sz * off;
                    float u0 = ((k + 2) * 0.17F + t * 0.04F) % 0.5F;
                    upright(b, p, cam, x, -0.1F, z, 0.9F, hh, u0, u0 + 0.5F, FxDraw.colA(0xFFFFFF, 0.92F * endFade));
                }
            });
            out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
                Random rnd = new Random(s.seed * 17L + (int) t);
                for (int i = 0; i < 7; i++) {
                    float off = (rnd.nextFloat() - 0.5F) * 2.6F, up = h * (0.8F + 0.5F * rnd.nextFloat());
                    float x = dx * (front + 0.1F) + sx * off, z = dz * (front + 0.1F) + sz * off;
                    drops(b, p, cam, x, up, z, 0.3F + 0.2F * rnd.nextFloat(), rnd.nextInt(4), rnd.nextFloat() * 6, FxDraw.colA(0xFFFFFF, 0.85F * endFade));
                }
            });
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.billboard(b, p, cam, dx * front, h * 0.6F, dz * front, 1.4F, 0, FxDraw.col(GalionMobs.BRUME, 0.22F * sink)));
        }
    }

    /** Gerbe : le harpon frappe le pont, une colonne d'eau eclate puis retombe en couronne d'ecume qui s'elargit. */
    private static void splash(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float ring = s.radius * (0.4F + 0.6F * FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.translucent(ECUME), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, ring, s.seed * 0.7F, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        float col = t < 3 ? FxDraw.ease(t / 3.0F) : Mth.clamp(1.0F - (t - 3) / 7.0F, 0.0F, 1.0F);
        if (col > 0.02F) out.submitCustomGeometry(ps, FxDraw.translucent(VAGUE), (p, b) -> {
            upright(b, p, cam, 0, -0.1F, 0, 0.7F * (0.6F + 0.4F * col), 2.0F * col, 0.25F, 0.75F, FxDraw.colA(0xFFFFFF, 0.9F));
            upright(b, p, cam, 0.25F, -0.1F, -0.2F, 0.5F, 1.4F * col, 0.0F, 0.4F, FxDraw.colA(0xFFFFFF, 0.8F));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 19L);
            for (int i = 0; i < 12; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, sp = 0.08F + rnd.nextFloat() * 0.1F, vy = 0.25F + rnd.nextFloat() * 0.2F;
                float x = Mth.cos(ang) * sp * t, z = Mth.sin(ang) * sp * t, y = vy * t - 0.035F * t * t;
                if (y < -0.1F) continue;
                drops(b, p, cam, x, y, z, 0.3F + rnd.nextFloat() * 0.15F, (int) (t * 0.4F), ang, FxDraw.colA(0xFFFFFF, 0.9F * fade));
            }
        });
    }

    /** Flaque d'eau de mer : elle s'etale sous le noye (6 ticks), luit faiblement, puis seche. */
    private static void puddle(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, spread = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(FLAQUE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * spread, s.seed * 0.9F, FxDraw.colA(0xFFFFFF, 0.95F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * spread * 0.9F, 0, FxDraw.col(GalionMobs.BRUME, 0.15F * fade)));
    }

    // ------------------------------------------------------------------------------------------ peintres : Crabesque

    /** Claquement de pince : eclair en etoile qui jaillit (2 ticks) entre les machoires, eclats de carapace, s'eteint. */
    private static void clawSnap(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, pop = t < 2 ? FxDraw.ease(t / 2.0F) : 1.0F, fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float size = s.radius * (0.6F + 0.6F * pop);
        out.submitCustomGeometry(ps, FxDraw.additive(CLAQUE), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, size, s.seed * 0.7F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.billboard(b, p, cam, 0, 0, 0, size * 1.4F, s.seed * 0.7F + 0.6F, FxDraw.col(0xFF9A50, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) ->
                drops(b, p, cam, 0, 0.05F * t, 0, 0.5F, (int) (t * 0.6F), s.seed, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
    }

    /** Tourbillon de la toupie : spirale d'ecume qui tourne au sol sous le baril, rideau d'embruns en anneau. */
    private static void whirl(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, rot = -(s.yaw * Mth.DEG_TO_RAD + t * 0.8F), a = Mth.clamp((s.life - t) / 1.5F, 0.0F, 1.0F) * 0.75F;
        out.submitCustomGeometry(ps, FxDraw.translucent(TOURBILLON), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius, rot, FxDraw.colA(0xFFFFFF, a));
            FxDraw.ground(b, p, 0, 0.35F, 0, s.radius * 0.85F, rot * 1.3F + 1.0F, FxDraw.colA(0xFFFFFF, a * 0.6F));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            for (int i = 0; i < 8; i++) {
                float ang = rot + i * Mth.TWO_PI / 8, r = s.radius * 0.9F;
                drops(b, p, cam, Mth.cos(ang) * r, 0.25F + 0.2F * (i % 3), Mth.sin(ang) * r, 0.3F, i % 4, ang, FxDraw.colA(0xFFFFFF, a));
            }
        });
    }

    /** Sillage d'ecume laisse par la toupie : s'etale puis se resorbe. */
    private static void foamTrail(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, spread = 0.7F + 0.3F * FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 16.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ECUME), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F + (s.seed % 7) * 0.001F, 0, s.radius * spread, s.yaw * Mth.DEG_TO_RAD, FxDraw.colA(0xFFFFFF, 0.8F * fade)));
    }

    /** Bulle : sphere irisee qui ondule en derivant, petites bulles dans son sillage. */
    private static void bubble(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float wob = 1.0F + 0.08F * Mth.sin(s.age * 0.9F + s.seed), grow = Mth.clamp(s.age / 4.0F, 0.3F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BULLE), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.32F * wob * grow, 0.1F * Mth.sin(s.age * 0.5F), 0xFFFFFFFF);
            int n = Math.min(s.trail.size(), 8);
            for (int i = 2; i < n; i += 2) {
                Vector3f h = s.trail.get(i);
                FxDraw.billboard(b, p, cam, h.x, h.y + 0.05F * Mth.sin(i + s.age), h.z, 0.07F * (1.0F - i / 9.0F), 0, FxDraw.colA(0xFFFFFF, 0.8F));
            }
        });
    }

    /** Eclatement d'une bulle : anneau d'ecume qui s'ouvre et gouttes projetees. */
    private static void bubblePop(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 4.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.3F + 0.7F * u), 0, FxDraw.col(GalionMobs.ECUME, 0.6F * fade)));
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) ->
                drops(b, p, cam, 0, 0, 0, s.radius * 0.8F, (int) (t * 0.6F), s.seed, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
    }

    // ------------------------------------------------------------------------------------------ peintres : Mortier

    /** Image f (0..3) d'une planche de 4 en bande. */
    static void frame4(VertexConsumer b, PoseStack.Pose p, Quaternionf cam, float x, float y, float z, float size, int f, float roll, int col) {
        float u0 = Mth.clamp(f, 0, 3) * 0.25F;
        FxDraw.billboardUV(b, p, cam, x, y, z, size, roll, u0, 0, u0 + 0.25F, 1, col, FxDraw.FULL);
    }

    /** Bombe en vol : boule de fonte qui tourne, meche qui crache des etincelles, fil de fumee derriere. */
    private static void shell(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(BOMBE), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.22F, s.age * 0.5F, 0xFFFFFFFF));
        float flick = 0.7F + 0.3F * Mth.sin(s.age * 5.1F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0.2F, 0, 0.3F * flick, 0, FxDraw.col(0xFFB347, 0.9F)));
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            int n = Math.min(s.trail.size(), 9);
            for (int i = 1; i < n; i++) {
                Vector3f h = s.trail.get(i);
                float k = i / (float) n;
                frame4(b, p, cam, h.x, h.y + 0.1F * k, h.z, 0.12F + 0.25F * k, (i + s.seed) % 4, i * 1.3F, FxDraw.colA(0xFFFFFF, 0.6F * (1.0F - k)));
            }
        });
    }

    /** Cercle de visee : s'allume, se resserre et clignote de plus en plus vite jusqu'a l'impact. */
    private static void target(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = Math.max(1, s.delay), u = Mth.clamp(t / d, 0.0F, 1.0F);
        if (t > d + 1) return;
        float in = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), blink = 0.65F + 0.35F * Mth.sin(t * (0.6F + u * 2.2F));
        float r = s.radius * (1.25F - 0.25F * u);
        out.submitCustomGeometry(ps, FxDraw.additive(CIBLE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.05F, FxDraw.col(0xFFFFFF, in * blink));
            FxDraw.ground(b, p, 0, 0.055F, 0, s.radius * u, 0, FxDraw.col(0xFF6A2A, 0.5F * in * u));
        });
    }

    /** Explosion : boule de feu (4 images), eclair blanc, fumee qui monte et s'etale, brulure qui reste au sol. */
    private static void blast(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(BRULURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * 0.9F, s.yaw * Mth.DEG_TO_RAD, FxDraw.colA(0xFFFFFF, 0.9F * fade)));
        if (t < 9) out.submitCustomGeometry(ps, FxDraw.additive(EXPLOSION), (p, b) -> {
            float sz = s.radius * (0.55F + 0.12F * t);
            frame4(b, p, cam, 0, 0.6F + 0.06F * t, 0, sz, (int) (t / 2.2F), s.seed, FxDraw.col(0xFFFFFF, 1.0F));
            frame4(b, p, cam, 0.4F, 0.3F, 0.2F, sz * 0.6F, (int) (t / 2.2F), s.seed + 2, FxDraw.col(0xFFFFFF, 0.8F));
            frame4(b, p, cam, -0.4F, 0.35F, -0.2F, sz * 0.55F, (int) (t / 2.0F), s.seed + 4, FxDraw.col(0xFFFFFF, 0.8F));
        });
        if (t < 4) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0.6F, 0, s.radius * 1.6F, 0, FxDraw.col(0xFFF0C8, 0.8F * (1.0F - t / 4.0F)));
            FxDraw.ground(b, p, 0, 0.06F, 0, s.radius * 1.5F, 0, FxDraw.col(0xFF8A30, 0.6F * (1.0F - t / 4.0F)));
        });
        if (t < 5) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, 0.08F, 0, s.radius * (0.4F + 0.35F * t), 0, FxDraw.col(0xFFD8A0, 0.6F * (1.0F - t / 5.0F))));
        Random rnd = new Random(s.seed * 23L);
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            for (int i = 0; i < 9; i++) {
                float ang = rnd.nextFloat() * Mth.TWO_PI, sp = 0.02F + rnd.nextFloat() * 0.03F, rise = 0.03F + rnd.nextFloat() * 0.03F;
                float dl = 2 + rnd.nextFloat() * 4;
                float u = t - dl;
                if (u <= 0) continue;
                float a = Mth.clamp(u / 4.0F, 0.0F, 1.0F) * Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
                float r = sp * u * 8, y = 0.5F + rise * u * 6;
                frame4(b, p, cam, Mth.cos(ang) * r, Math.min(y, 2.6F), Mth.sin(ang) * r, 0.45F + 0.02F * u, i % 4, ang + u * 0.02F,
                        FxDraw.colA(0xFFFFFF, 0.6F * a));
            }
        });
    }

    /** Flamme de bouche : eclair orange tourne vers l'avant-haut et bouffee de fumee. */
    private static void muzzle(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age;
        if (t < 3) out.submitCustomGeometry(ps, FxDraw.additive(EXPLOSION), (p, b) ->
                frame4(b, p, cam, 0, 0.15F, 0, 0.55F * (1.0F + t * 0.3F), (int) t, s.seed, FxDraw.col(0xFFFFFF, 1.0F - t / 3.0F)));
        out.submitCustomGeometry(ps, FxDraw.translucent(FUMEE), (p, b) -> {
            for (int i = 0; i < 4; i++) {
                float u = Mth.clamp((t - i * 0.7F) / 10.0F, 0.0F, 1.0F);
                if (u <= 0) continue;
                frame4(b, p, cam, (i - 1.5F) * 0.12F, 0.2F + u * 0.9F, 0, 0.22F + 0.28F * u, (i + s.seed) % 4, i + u, FxDraw.colA(0xFFFFFF, 0.45F * (1.0F - u)));
            }
        });
    }

    /** Fauche du boutefeu : arc de feu horizontal devant lui, flammeches qui s'en detachent. */
    private static void fireSwing(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.SLASH), (p, b) -> {
            int n = 10;
            for (int i = 0; i < n; i++) {
                float a0 = -1.1F + 2.2F * i / n, a1 = -1.1F + 2.2F * (i + 1) / n;
                if ((i + 1) / (float) n > sweep) break;
                float r0 = s.radius * 0.45F, r1 = s.radius;
                Vector3f p0 = new Vector3f(fwd).mul(Mth.cos(a0)).add(new Vector3f(right).mul(Mth.sin(a0)));
                Vector3f p1 = new Vector3f(fwd).mul(Mth.cos(a1)).add(new Vector3f(right).mul(Mth.sin(a1)));
                float y = 0.75F;
                FxDraw.quad(b, p, new Vector3f(p0).mul(r0).add(0, y, 0), new Vector3f(p1).mul(r0).add(0, y, 0), new Vector3f(p1).mul(r1).add(0, y + 0.15F, 0),
                        new Vector3f(p0).mul(r1).add(0, y + 0.15F, 0), i / (float) n, 0, (i + 1) / (float) n, 1, FxDraw.col(0xFF9A3A, 0.9F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(EXPLOSION), (p, b) -> {
            Random rnd = new Random(s.seed * 29L);
            for (int i = 0; i < 6; i++) {
                float a = -1.1F + 2.2F * rnd.nextFloat();
                if ((a + 1.1F) / 2.2F > sweep) continue;
                float r = s.radius * (0.6F + 0.4F * rnd.nextFloat());
                frame4(b, p, cam, (fwd.x * Mth.cos(a) + right.x * Mth.sin(a)) * r, 0.8F + 0.05F * t, (fwd.z * Mth.cos(a) + right.z * Mth.sin(a)) * r,
                        0.25F, 2 + (i % 2), a, FxDraw.col(0xFFFFFF, 0.8F * fade));
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Goelande

    /** Sillage du rase-vagues : volutes de brume qui gonflent et s'effacent, filet de vent etire dans le sens du passage. */
    private static void mistWake(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / s.life, 0.0F, 1.0F)), fade = (1.0F - u) * Mth.clamp(t / 1.5F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 7L);
            for (int i = 0; i < 2; i++) {
                float ox = (rnd.nextFloat() - 0.5F) * 0.4F, oy = (rnd.nextFloat() - 0.5F) * 0.3F - 0.25F * u;
                FxDraw.billboard(b, p, cam, ox - dx * 0.3F * i, oy, -dz * 0.3F * i, s.radius * (0.55F + 0.9F * u), rnd.nextFloat() * 6 + t * 0.06F,
                        FxDraw.col(0xFFFFFF, 0.55F * fade));
            }
        });
        if (t < 9) out.submitCustomGeometry(ps, FxDraw.additive(VENT), (p, b) ->
                strip(b, p, cam, new Vector3f(-dx * 1.4F, 0.05F, -dz * 1.4F), new Vector3f(dx * 0.4F, 0.05F, dz * 0.4F), 0.32F, 0, 1,
                        FxDraw.col(0xFFFFFF, 0.8F * (1.0F - t / 9.0F))));
    }

    /** Griffures : trois entailles de brume qui s'ouvrent en 2 ticks sur la victime, eclair au centre. */
    private static void talonRake(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float roll = (s.seed % 2 == 0 ? 0.3F : -0.3F);
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.6F + 0.45F * open), roll, FxDraw.col(0xFFFFFF, fade)));
        if (t < 4) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F * (1.0F - t / 4.0F) + 0.3F, 0, FxDraw.col(GalionMobs.ECUME, 0.7F * (1.0F - t / 4.0F))));
    }

    /** Mouette spectrale : silhouette de brume aux ailes qui battent, halo, filets de brume dans son sillage. */
    private static void ghostGull(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        if (s.age < 1.0F) return;
        int f = ((int) (s.age * 0.9F) + s.seed) & 3;
        float grow = Mth.clamp(s.age / 4.0F, 0.4F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.8F * grow, 0, FxDraw.col(GalionMobs.BRUME, 0.35F)));
        out.submitCustomGeometry(ps, FxDraw.additive(MOUETTE), (p, b) -> frame4(b, p, cam, 0, 0, 0, 0.75F * grow, f, 0, FxDraw.col(0xFFFFFF, 1.0F)));
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            int n = Math.min(s.trail.size(), 8);
            for (int i = 1; i < n; i++) {
                Vector3f h = s.trail.get(i);
                FxDraw.billboard(b, p, cam, h.x, h.y - 0.08F, h.z, 0.34F * (1.0F - i / 9.0F), i * 1.3F + s.age * 0.1F,
                        FxDraw.col(0xFFFFFF, 0.45F * (1.0F - i / 8.0F)));
            }
        });
    }

    /** Eclatement d'une mouette : anneau de brume, volute qui gonfle et plumes qui s'eparpillent puis retombent en tournoyant. */
    private static void gullBurst(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        if (t < 8) {
            float f8 = 1.0F - t / 8.0F;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.3F + 1.1F * u), 0, FxDraw.col(GalionMobs.BRUME, 0.8F * f8)));
            out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) ->
                    FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * (0.5F + 1.0F * u), t * 0.1F, FxDraw.col(0xFFFFFF, 0.7F * f8)));
        }
        out.submitCustomGeometry(ps, FxDraw.translucent(PLUME), (p, b) -> {
            Random rnd = new Random(s.seed * 31L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = 0.5F + rnd.nextFloat() * 0.5F, ph = rnd.nextFloat() * 6;
                float out1 = sp * FxDraw.ease(Mth.clamp(t / 7.0F, 0.0F, 1.0F));
                float fall = 0.25F * u - 0.025F * Math.max(0.0F, t - 6.0F);
                float sway = 0.15F * Mth.sin(t * 0.35F + ph) * Mth.clamp(t / 6.0F, 0.0F, 1.0F);
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * out1 + sway, fall + (rnd.nextFloat() - 0.3F) * 0.3F, Mth.sin(a) * out1, 0.16F,
                        ph + t * 0.25F * (i % 2 == 0 ? 1 : -1), 0, 0, 1, 1, FxDraw.colA(0xFFFFFF, 0.95F * fade), FxDraw.FULL);
            }
        });
    }

    /** Cri : trois ondes qui partent du bec vers l'avant en s'elargissant. */
    private static void screech(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD, dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE_CRI), (p, b) -> {
            for (int k = 0; k < 3; k++) {
                float tk = t - k * 2.0F;
                if (tk < 0 || tk > s.life - 2) continue;
                float u = tk / (s.life - 2), d = 0.2F + 2.2F * u;
                FxDraw.billboard(b, p, cam, dx * d, 0, dz * d, 0.35F + s.radius * 0.6F * u, k * 0.7F, FxDraw.col(0xFFFFFF, 0.9F * (1.0F - u)));
            }
        });
    }

    /** Bourrasque : filets de vent qui fusent en eventail devant elle, volutes et embruns emportes. */
    private static void gust(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 7.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.additive(VENT), (p, b) -> {
            Random rnd = new Random(s.seed * 17L);
            for (int i = 0; i < 11; i++) {
                float a = yaw + (rnd.nextFloat() - 0.5F) * 1.2F, h = -0.6F + rnd.nextFloat() * 1.6F, sp = 0.7F + 0.3F * rnd.nextFloat();
                float dx = -Mth.sin(a), dz = Mth.cos(a), d = s.radius * (0.1F + 0.9F * u) * sp, len = 1.3F + rnd.nextFloat() * 0.8F;
                float drop = -0.25F * u * u;
                strip(b, p, cam, new Vector3f(dx * (d - len), h, dz * (d - len)), new Vector3f(dx * d, h + drop, dz * d), 0.22F + 0.12F * rnd.nextFloat(), 0, 1,
                        FxDraw.col(0xFFFFFF, 0.85F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 19L);
            for (int i = 0; i < 4; i++) {
                float a = yaw + (rnd.nextFloat() - 0.5F) * 1.0F, d = s.radius * (0.15F + 0.6F * u) * (0.6F + 0.4F * rnd.nextFloat());
                FxDraw.billboard(b, p, cam, -Mth.sin(a) * d, -0.2F + rnd.nextFloat() * 0.8F, Mth.cos(a) * d, 0.45F + 0.6F * u, rnd.nextFloat() * 6 + t * 0.08F,
                        FxDraw.col(0xFFFFFF, 0.2F * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(GOUTTES), (p, b) -> {
            Random rnd = new Random(s.seed * 23L);
            for (int i = 0; i < 6; i++) {
                float a = yaw + (rnd.nextFloat() - 0.5F) * 1.1F, d = s.radius * (0.2F + 0.75F * u) * (0.6F + 0.4F * rnd.nextFloat());
                drops(b, p, cam, -Mth.sin(a) * d, -0.3F + rnd.nextFloat() * 0.9F - 0.4F * u * u, Mth.cos(a) * d, 0.3F, (int) (t * 0.3F), rnd.nextFloat() * 6,
                        FxDraw.colA(0xFFFFFF, 0.8F * fade));
            }
        });
    }

    /** Mort : la Goelande eclate en plumes qui retombent lentement en se balancant, la brume se dissipe. */
    private static void featherFall(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 15.0F, 0.0F, 1.0F);
        if (t < 24) out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 41L);
            float f24 = 1.0F - t / 24.0F;
            for (int i = 0; i < 4; i++) {
                FxDraw.billboard(b, p, cam, (rnd.nextFloat() - 0.5F) * 0.8F, (rnd.nextFloat() - 0.5F) * 0.4F + 0.02F * t, (rnd.nextFloat() - 0.5F) * 0.8F,
                        0.7F + 0.06F * t, rnd.nextFloat() * 6, FxDraw.col(0xFFFFFF, 0.5F * f24));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(PLUME), (p, b) -> {
            Random rnd = new Random(s.seed * 43L);
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, sp = s.radius * (0.4F + 0.6F * rnd.nextFloat()), ph = rnd.nextFloat() * 6;
                float burst = FxDraw.ease(Mth.clamp(t / 8.0F, 0.0F, 1.0F));
                float y = 0.5F * burst * rnd.nextFloat() - 0.018F * Math.max(0.0F, t - 6.0F);
                float sway = 0.22F * Mth.sin(t * 0.18F + ph) * Mth.clamp((t - 4.0F) / 8.0F, 0.0F, 1.0F);
                FxDraw.billboardUV(b, p, cam, Mth.cos(a) * sp * burst + sway, Math.max(-0.75F, y), Mth.sin(a) * sp * burst, 0.18F,
                        ph + Mth.sin(t * 0.18F + ph) * 0.8F, 0, 0, 1, 1, FxDraw.colA(0xFFFFFF, 0.95F * fade), FxDraw.FULL);
            }
        });
    }

    // ------------------------------------------------------------------------------------------ peintres : Brumelin

    /**
     * Taillade : trois entailles de brume qui balaient l'arc devant lui en 2 ticks (delay : 0 = taillade de droite a gauche,
     * 1 = revers de gauche a droite, 2 = taillade descendante dans le dos).
     */
    private static void clawArc(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, sweep = FxDraw.ease(Mth.clamp(t / 2.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 5.0F, 0.0F, 1.0F);
        float yaw = s.yaw * Mth.DEG_TO_RAD;
        Vector3f fwd = new Vector3f(-Mth.sin(yaw), 0, Mth.cos(yaw)), right = new Vector3f(-Mth.cos(yaw), 0, -Mth.sin(yaw));
        Vector3f c, e1, e2;
        float a0, a1;
        if (s.delay == 2) {                                       // de haut en bas, dans le plan vertical devant lui
            c = new Vector3f(fwd).mul(0.3F).add(0, 1.0F, 0);
            e1 = new Vector3f(0, 1, 0);
            e2 = new Vector3f(fwd);
            a0 = -0.3F;
            a1 = 2.6F;
        } else {                                                  // a plat, legerement incline
            c = new Vector3f(0, 0.95F, 0);
            e1 = new Vector3f(fwd);
            e2 = new Vector3f(right).add(0, s.delay == 1 ? 0.25F : -0.25F, 0);
            a0 = s.delay == 1 ? -1.3F : 1.3F;
            a1 = -a0;
        }
        float end = a0 + (a1 - a0) * sweep;
        out.submitCustomGeometry(ps, FxDraw.additive(GRIFFES_ARC), (p, b) -> {
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.45F, s.radius, a0, end, 12, FxDraw.col(0xFFFFFF, fade));
            FxDraw.arc(b, p, c, e1, e2, s.radius * 0.5F, s.radius * 0.95F, a0, end, 12, FxDraw.col(GalionMobs.BRUME, 0.5F * fade));
        });
    }

    /** Le linceul se dechire en brume (delay 0) ou s'en reforme (delay 1) : volutes qui s'ouvrent ou se resserrent, lambeaux. */
    private static void shroudTear(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        boolean back = s.delay == 1;
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / (s.life * 0.6F), 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 6.0F, 0.0F, 1.0F);
        float spread = back ? 1.0F - u : u;
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 47L);
            for (int i = 0; i < 7; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, h = (rnd.nextFloat() - 0.4F) * 1.6F, r = s.radius * (0.15F + 0.85F * spread) * (0.5F + 0.5F * rnd.nextFloat());
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, h * (0.5F + 0.5F * spread), Mth.sin(a) * r, 0.7F + 0.4F * rnd.nextFloat(), rnd.nextFloat() * 6 + t * 0.1F,
                        FxDraw.col(0xFFFFFF, 0.45F * fade));
            }
        });
        if (!back) out.submitCustomGeometry(ps, FxDraw.translucent(LAMBEAU), (p, b) -> {
            Random rnd = new Random(s.seed * 53L);
            for (int i = 0; i < 6; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, r = s.radius * u * (0.6F + 0.6F * rnd.nextFloat()), h = (rnd.nextFloat() - 0.3F) * 1.4F + 0.3F * u;
                frame4(b, p, cam, Mth.cos(a) * r, h, Mth.sin(a) * r, 0.3F * (1.0F - 0.5F * u), i & 3, rnd.nextFloat() * 6 + t * 0.3F,
                        FxDraw.colA(0xFFFFFF, 0.9F * (1.0F - u)));
            }
        });
    }

    /** En route : volute de brume qui file, deux yeux qui luisent dedans. */
    private static void wraithWisp(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / s.life, 0.0F, 1.0F), grow = 0.6F + 0.6F * (t / s.life);
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, s.radius * grow, s.seed + t * 0.15F, FxDraw.col(0xFFFFFF, 0.6F * fade));
            FxDraw.billboard(b, p, cam, 0, 0.2F, 0, s.radius * grow * 0.7F, -s.seed - t * 0.1F, FxDraw.col(0xFFFFFF, 0.35F * fade));
        });
        if (t < 4) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            Vector3f r = cam.transform(new Vector3f(1, 0, 0)).mul(0.12F);
            float a = 1.0F - t / 4.0F;
            FxDraw.billboard(b, p, cam, -r.x, 0.15F, -r.z, 0.12F, 0, FxDraw.col(0xD6F2FC, a));
            FxDraw.billboard(b, p, cam, r.x, 0.15F, r.z, 0.12F, 0, FxDraw.col(0xD6F2FC, a));
        });
    }

    /** Coup de cloche : onde de brume qui part de la cloche et s'ouvre, eclair bref au battant. */
    private static void bellToll(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, u = FxDraw.ease(Mth.clamp(t / s.life, 0.0F, 1.0F)), fade = 1.0F - u;
        out.submitCustomGeometry(ps, FxDraw.additive(ONDE_CRI), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.3F + s.radius * u, s.delay * 0.8F, FxDraw.col(0xFFFFFF, 0.8F * fade));
            if (t > 3) FxDraw.billboard(b, p, cam, 0, 0, 0, 0.2F + s.radius * 0.6F * FxDraw.ease(Mth.clamp((t - 3) / s.life, 0.0F, 1.0F)), 1.3F,
                    FxDraw.col(0xFFFFFF, 0.5F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RING), (p, b) ->
                FxDraw.ground(b, p, 0, -2.6F + 0.02F * s.delay, 0, 0.5F + s.radius * 1.2F * u, s.delay, FxDraw.col(GalionMobs.BRUME, 0.45F * fade)));
        if (t < 3) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 0.6F, 0, FxDraw.col(0xD6F2FC, 0.8F * (1.0F - t / 3.0F))));
    }

    /** Banc de brouillard : une nappe laiteuse monte en 10 ticks, des volutes roulent lentement dessus, puis tout se dissipe. */
    private static void fogBank(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, rise = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F), k = rise * fade;
        out.submitCustomGeometry(ps, FxDraw.translucent(BROUILLARD), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * (0.7F + 0.4F * rise), t * 0.004F, FxDraw.colA(0xFFFFFF, 0.75F * k));
            FxDraw.ground(b, p, 0, 0.6F * rise, 0, s.radius * (0.6F + 0.3F * rise), -t * 0.006F + 1.3F, FxDraw.colA(0xFFFFFF, 0.45F * k));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 59L);
            for (int i = 0; i < 16; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.006F * (i % 2 == 0 ? 1 : -1), r = s.radius * Mth.sqrt(rnd.nextFloat()) * 0.9F;
                float h = (0.2F + 1.1F * rnd.nextFloat()) * rise + 0.08F * Mth.sin(t * 0.08F + i);
                FxDraw.billboard(b, p, cam, Mth.cos(a) * r, h, Mth.sin(a) * r, 0.9F + 0.6F * rnd.nextFloat(), rnd.nextFloat() * 6 + t * 0.02F,
                        FxDraw.col(0xFFFFFF, 0.22F * k));
            }
        });
    }

    /** Mort : la brume qui faisait tenir le linceul s'en echappe et monte en se dissipant. */
    private static void shroudFade(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, fade = Mth.clamp((s.life - t) / 15.0F, 0.0F, 1.0F) * Mth.clamp((t - 18.0F) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        out.submitCustomGeometry(ps, FxDraw.additive(VOLUTE), (p, b) -> {
            Random rnd = new Random(s.seed * 61L);
            for (int i = 0; i < 8; i++) {
                float ph = rnd.nextFloat(), cyc = ((t * 0.02F + ph) % 1.0F);
                float x = (rnd.nextFloat() - 0.5F) * s.radius, z = (rnd.nextFloat() - 0.5F) * s.radius;
                FxDraw.billboard(b, p, cam, x + 0.2F * Mth.sin(t * 0.1F + i), 0.2F + cyc * 1.6F, z, 0.5F + cyc * 0.8F, rnd.nextFloat() * 6 + t * 0.05F,
                        FxDraw.col(0xFFFFFF, 0.4F * fade * (1.0F - cyc)));
            }
        });
    }
}
