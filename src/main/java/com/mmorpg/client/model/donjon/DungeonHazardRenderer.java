package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.donjon.DungeonHazardEntity;
import com.mmorpg.entity.donjon.GeodraxEntity;
import com.mmorpg.entity.donjon.MorvranEntity;
import org.joml.Quaternionf;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.Random;

/**
 * Zones au sol des boss de donjon, dessinees selon leur aspect ({@link DungeonHazardEntity#style()}).
 * <ul>
 *   <li>Stalactite (Geodrax) : cercle fissure qui tourne et clignote de plus en plus vite, ombre qui grossit ; la stalactite
 *       tombe les 7 derniers ticks, se fiche dans le sol, puis s'y enfonce.</li>
 *   <li>Ligne de cristaux (Geodrax) : chaque prisme jaillit a son tour (2 ticks, leger rebond), reste, puis rentre.</li>
 *   <li>Onde de resonance (Geodrax) : anneau et rideau de lumiere qui s'etendent au ras du sol (hauteur d'un saut).</li>
 *   <li>Fissures (Geodrax) : etoile de failles lumineuses qui s'ouvre et s'eteint lentement.</li>
 * </ul>
 */
public class DungeonHazardRenderer extends EntityRenderer<DungeonHazardEntity, DungeonHazardRenderer.State> {
    private static final Identifier GEO_CIRCLE = tex("geodrax/cercle"), GEO_STALACTITE = tex("geodrax/stalactite"),
            GEO_SPIKE = tex("geodrax/pointe"), GEO_WAVE = tex("geodrax/onde"), GEO_CRACKS = tex("geodrax/fissures");
    private static final Identifier GAL_BALL = tex("morvran/boulet"), GAL_TARGET = tex("morvran/cercle_canon"), GAL_FOAM = tex("morvran/ecume"),
            GAL_POOL = tex("morvran/flaque"), GAL_SPLASH = tex("morvran/eclaboussure");

    public static class State extends EntityRenderState {
        int kind, style, life, delay, seed;
        float radius, age, yaw;
    }

    private static Identifier tex(String path) {
        return MMORPG.id("textures/entity/" + path + ".png");
    }

    public DungeonHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(DungeonHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(DungeonHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.style = e.style();
        s.life = e.life();
        s.delay = e.delay();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
        s.yaw = e.getYRot();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        switch (s.style) {
            case DungeonHazardEntity.GEO_STALACTITE -> stalactite(s, ps, out);
            case DungeonHazardEntity.GEO_SPIKES -> spikes(s, ps, out);
            case DungeonHazardEntity.GEO_WAVE -> wave(s, ps, out);
            case DungeonHazardEntity.GEO_CRACKS -> cracks(s, ps, out, GEO_CRACKS, GeodraxEntity.AME, GeodraxEntity.PALE);
            case DungeonHazardEntity.GAL_BOULET -> cannonball(s, ps, out, camera.orientation);
            case DungeonHazardEntity.GAL_VAGUE -> swell(s, ps, out);
            case DungeonHazardEntity.GAL_FLAQUE -> pool(s, ps, out);
            case DungeonHazardEntity.GAL_BRUME -> mist(s, ps, out, camera.orientation);
            case DungeonHazardEntity.GAL_FRACAS -> cracks(s, ps, out, GAL_SPLASH, MorvranEntity.GHOST, MorvranEntity.PALE);
            default -> {
            }
        }
        super.submit(s, ps, out, camera);
    }

    /** Deux quads croises verticaux de largeur w entre y0 et y1 (texture entiere, v = 0 en haut). */
    private static void crossed(com.mojang.blaze3d.vertex.VertexConsumer b, PoseStack.Pose p, float x, float z, float y0, float y1, float w,
                                float rot, float lean, int col) {
        for (int j = 0; j < 2; j++) {
            float c = Mth.cos(rot + j * Mth.HALF_PI) * w, sn = Mth.sin(rot + j * Mth.HALF_PI) * w;
            float lx = Mth.cos(rot) * lean, lz = Mth.sin(rot) * lean;
            FxDraw.quad(b, p, new Vector3f(x - c, y0, z - sn), new Vector3f(x + c, y0, z + sn), new Vector3f(x + c + lx, y1, z + sn + lz),
                    new Vector3f(x - c + lx, y1, z - sn + lz), 0, 0, 1, 1, col);
        }
    }

    private void stalactite(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.4F));
            out.submitCustomGeometry(ps, FxDraw.additive(GEO_CIRCLE), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.03F, FxDraw.col(GeodraxEntity.AME, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.6F * warn), -t * 0.05F, FxDraw.col(GeodraxEntity.PALE, 0.3F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->                 // ombre de la stalactite qui approche
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.3F + 0.7F * warn), 0, FxDraw.colA(0x000000, 0.55F * warn)));
        }
        float fall = d - 7;
        if (t < fall) return;
        float k = Mth.clamp((t - fall) / 7.0F, 0.0F, 1.0F);
        float y = 9.0F * (1.0F - k * k);                                                   // chute acceleree
        float sink = t > d ? Mth.clamp((t - d - 14) / (s.life - d - 14.0F), 0.0F, 1.0F) : 0.0F;
        float h = 2.6F, base = y - 0.7F - sink * 2.4F;
        float rot = (s.seed % 13) * 0.4F, lean = t >= d ? 0.18F : 0.0F;
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_STALACTITE), (p, b) ->
                crossed(b, p, 0, 0, base + h, base, 0.42F, rot, lean, FxDraw.colA(0xFFFFFF, sink > 0.8F ? (1 - sink) * 5 : 1.0F)));
        if (t >= d) {
            float flash = Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.4F, 0, FxDraw.col(GeodraxEntity.PALE, 0.8F * flash)));
            out.submitCustomGeometry(ps, FxDraw.additive(GEO_CRACKS), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.1F, rot, FxDraw.col(GeodraxEntity.AME, (0.5F + 0.5F * flash) * fade)));
        }
    }

    private void spikes(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = Math.max(1, (int) (s.radius / DungeonHazardEntity.LINE_STEP));
        Random rnd = new Random(s.seed * 17L);
        float fadeAll = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_SPIKE), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.8F, hgt = 1.2F + rnd.nextFloat() * 0.9F + Math.min(i, 8) * 0.06F;
                float w = 0.26F + rnd.nextFloat() * 0.14F, lean = (rnd.nextFloat() - 0.5F) * 0.6F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - s.delay - i;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.12F : up < 3 ? 1.12F - 0.12F * (up - 2) : 1.0F;
                k *= Mth.clamp((s.life - 10 - t) / 10.0F + 1.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float x = dx * dd - dz * side, z = dz * dd + dx * side;
                crossed(b, p, x, z, -0.25F, hgt * k - 0.25F, w, rot, lean * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                float fresh = Mth.clamp(1.0F - (t - s.delay - i) / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, dx * dd, 0.05F, dz * dd, 0.8F, 0, FxDraw.col(GeodraxEntity.AME, (0.25F + 0.5F * fresh) * fadeAll));
            }
            // annonce : trainee lumineuse au sol, devant la pointe qui progresse
            float head = Mth.clamp(t - s.delay, 0, n);
            for (int i = (int) head; i < Math.min(n, head + 4); i++) {
                float dd = (float) (1.2 + i * DungeonHazardEntity.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.04F, dz * dd, 0.5F, 0, FxDraw.col(GeodraxEntity.PALE, 0.25F * (1 - (i - head) / 4.0F)));
            }
        });
    }

    private void wave(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        boolean hurts = s.kind == DungeonHazardEntity.WAVE;
        float hgt = hurts ? 0.85F : 0.5F;
        out.submitCustomGeometry(ps, FxDraw.additive(GEO_WAVE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.02F, FxDraw.col(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.4F, 0, r * 0.97F, -t * 0.03F, FxDraw.col(0xFFFFFF, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.93F, hgt, Math.max(24, (int) (r * 6)), t * 0.05F, FxDraw.col(GeodraxEntity.AME, 0.8F * fade)));
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F, 0, FxDraw.col(GeodraxEntity.PALE, 0.7F * (1 - t / 8.0F))));
    }

    private void cracks(State s, PoseStack ps, SubmitNodeCollector out, Identifier tex, int color, int flashColor) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float flash = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
        float rot = (s.seed % 11) * 0.57F;
        out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, rot, FxDraw.col(color, (0.55F + 0.45F * flash) * fade)));
        out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                FxDraw.ground(b, p, 0, 0.035F, 0, s.radius * open * 0.9F, rot + 0.8F, FxDraw.colA(0x000000, 0.5F * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.2F, 0, FxDraw.col(flashColor, 0.6F * flash)));
    }

    // ------------------------------------------------------------------------------------------ Morvran

    /** Boulet fantome : barre de navire qui tourne et clignote, ombre qui grossit ; le boulet arrive en cloche du large les
     *  12 derniers ticks (lueur, trainee), puis eclaboussure et fissures. */
    private void cannonball(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(GAL_TARGET), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.04F, FxDraw.col(MorvranEntity.GHOST, (0.45F + 0.5F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * open * (1.0F - 0.65F * warn), -t * 0.06F, FxDraw.col(MorvranEntity.PALE, 0.35F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.6F * warn), 0, FxDraw.colA(0x000000, 0.5F * warn)));
            float fly = d - 12;
            if (t >= fly) {
                float k = Mth.clamp((t - fly) / 12.0F, 0.0F, 1.0F);
                float rot = (s.seed % 8) * 0.785F;
                float dx = Mth.cos(rot) * 9.0F * (1 - k), dz = Mth.sin(rot) * 9.0F * (1 - k);
                float y = 0.4F + 10.0F * (1 - k) * (0.6F + 0.4F * (1 - k));
                float k2 = Math.max(0.0F, k - 0.12F);
                float px = Mth.cos(rot) * 9.0F * (1 - k2), pz = Mth.sin(rot) * 9.0F * (1 - k2), py = 0.4F + 10.0F * (1 - k2) * (0.6F + 0.4F * (1 - k2));
                out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                    FxDraw.billboard(b, p, cam, dx, y, dz, 1.3F, 0, FxDraw.col(MorvranEntity.GHOST, 0.6F));
                    FxDraw.ribbon(b, p, cam, new Vector3f(px, py, pz), new Vector3f(dx, y, dz), 0.05F, 0.3F, 0, 1,
                            FxDraw.col(MorvranEntity.DEEP, 0.0F), FxDraw.col(MorvranEntity.GHOST, 0.7F));
                });
                out.submitCustomGeometry(ps, FxDraw.translucent(GAL_BALL), (p, b) ->
                        FxDraw.billboard(b, p, cam, dx, y, dz, 0.55F, t * 0.3F, 0xFFFFFFFF));
            }
        } else {
            float k = Mth.clamp((t - d) / 10.0F, 0.0F, 1.0F), flash = 1.0F - k;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.5F, 0, FxDraw.col(MorvranEntity.PALE, 0.8F * flash)));
            out.submitCustomGeometry(ps, FxDraw.additive(GAL_SPLASH), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.05F, 0, r * (0.7F + 0.6F * FxDraw.ease(k)), (s.seed % 9) * 0.7F,
                            FxDraw.col(MorvranEntity.GHOST, (0.4F + 0.6F * flash) * fade)));
            out.submitCustomGeometry(ps, FxDraw.decal(FxDraw.CRACK), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * 0.9F, (s.seed % 7) * 0.9F, FxDraw.colA(0x000000, 0.55F * fade)));
            if (t < d + 6) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * (0.4F + k * 1.4F), 1.6F * flash, 20, 0, FxDraw.col(MorvranEntity.PALE, 0.6F * flash)));
        }
    }

    /** Lame de fond : mur d'eau translucide qui s'etend au ras du pont (hauteur d'un saut), crete d'ecume, ressac derriere. */
    private void swell(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = Math.max(1, s.delay);
        float k = FxDraw.ease(Mth.clamp(t / d, 0.0F, 1.0F));
        float fade = t <= d ? 1.0F : Mth.clamp(1.0F - (t - d) / 8.0F, 0.0F, 1.0F);
        if (fade <= 0) return;
        float r = Math.max(0.3F, s.radius * k);
        boolean hurts = s.kind == DungeonHazardEntity.WAVE;
        float hgt = hurts ? 0.95F : 0.55F;
        out.submitCustomGeometry(ps, FxDraw.additive(GAL_FOAM), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.06F, 0, r, t * 0.015F, FxDraw.col(0xFFFFFF, 0.95F * fade));
            FxDraw.ground(b, p, 0, hgt * 0.9F, 0, r * 0.985F, -t * 0.02F, FxDraw.col(0xFFFFFF, 0.55F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.97F, hgt, Math.max(24, (int) (r * 6)), t * 0.04F, FxDraw.colA(0x2A8A90, 0.55F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.95F, hgt * 1.1F, Math.max(24, (int) (r * 6)), -t * 0.05F, FxDraw.col(MorvranEntity.GHOST, 0.7F * fade));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.88F, hgt * 0.55F, Math.max(24, (int) (r * 6)), t * 0.07F, FxDraw.col(MorvranEntity.PALE, 0.35F * fade));
        });
        if (t < 8) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.07F, 0, 3.0F, 0, FxDraw.col(MorvranEntity.PALE, 0.7F * (1 - t / 8.0F))));
    }

    /** Flaque d'eau noire : s'etale, frissonne (cercles d'ecume qui partent du centre), luit faiblement, se resorbe. */
    private void pool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 20.0F, 0.0F, 1.0F);
        float r = s.radius * open, rot = (s.seed % 13) * 0.48F;
        boolean hurts = s.kind == DungeonHazardEntity.POOL && t >= s.delay;
        out.submitCustomGeometry(ps, FxDraw.translucent(GAL_POOL), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F + (s.seed % 5) * 0.002F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.92F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(GAL_FOAM), (p, b) -> {
            for (int i = 0; i < 2; i++) {
                float ph = ((t * 0.025F) + i * 0.5F) % 1.0F;
                FxDraw.ground(b, p, 0, 0.045F, 0, r * (0.2F + 0.75F * ph), rot + i, FxDraw.col(MorvranEntity.GHOST, 0.3F * (1 - ph) * fade));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.05F, 0, FxDraw.col(MorvranEntity.DEEP, (hurts ? 0.45F + 0.15F * Mth.sin(t * 0.3F) : 0.25F) * fade)));
    }

    /** Nappe de brume : volutes grises qui roulent et montent lentement, voile au ras du sol. */
    private void mist(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 12.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float r = s.radius;
        Random rnd = new Random(s.seed * 31L);
        out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.SMOKE), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.1F, 0, r * 1.1F * open, t * 0.01F, FxDraw.colA(MorvranEntity.MIST, 0.35F * fade));
            int n = 6 + (int) (r * 2);
            for (int i = 0; i < n; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI + t * 0.012F * (rnd.nextBoolean() ? 1 : -1);
                float rr = (0.25F + 0.75F * rnd.nextFloat()) * r * open, h = 0.5F + rnd.nextFloat() * 1.6F + t * 0.01F;
                float size = 1.4F + rnd.nextFloat() * 1.6F;
                FxDraw.billboard(b, p, cam, Mth.cos(a) * rr, h, Mth.sin(a) * rr, size, a + t * 0.02F,
                        FxDraw.colA(MorvranEntity.MIST, (0.22F + 0.12F * rnd.nextFloat()) * fade * open));
            }
        });
    }
}
