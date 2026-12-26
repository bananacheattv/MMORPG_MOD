package com.mmorpg.client.fx;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * Dessine les effets de competences. Chaque effet superpose plusieurs couches : lumiere (textures HD additives), matiere
 * (fumee, poussiere, roche, brulure : translucides eclairees par le monde) et particules (etincelles etirees, braises, eclats),
 * pour eviter l'aspect « cercle plat ». Les particules continuent quelques ticks apres l'effet ({@link SkillFxEntity#LINGER}).
 */
public class SkillFxRenderer extends EntityRenderer<SkillFxEntity, SkillFxRenderer.State> {
    private static final int DUST = 0xC2B49A, SMOKE_GREY = 0x8E8A86, WHITE_HOT = 0xFFF6E0;

    public static class State extends EntityRenderState {
        FxKind kind = FxKind.RING;
        int color, life, seed;
        float radius, yaw, age, followHeight;
        /** Lacet du corps suivi (degres), anim de vrille comprise ; NaN si aucune entite vivante n'est suivie. */
        float bodyYaw = Float.NaN;
        Vector3f off = new Vector3f();
        final List<Vector3f> points = new ArrayList<>();
        final List<Vector3f> history = new ArrayList<>();
    }

    public SkillFxRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(SkillFxEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(SkillFxEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.color = e.color();
        s.life = e.life();
        s.radius = e.radius();
        s.yaw = e.yaw();
        s.seed = e.getId();
        s.age = e.tickCount + partial;
        s.off.set(0, 0, 0);
        s.followHeight = 1.8f;
        s.history.clear();
        s.points.clear();
        s.bodyYaw = Float.NaN;
        Entity f = e.followId() >= 0 ? e.level().getEntity(e.followId()) : null;
        if (f instanceof net.minecraft.world.entity.LivingEntity le) {
            float spin = CastAnimations.yawOffset(le.getId());
            if (!Float.isNaN(spin)) s.bodyYaw = Mth.rotLerp(partial, le.yBodyRotO, le.yBodyRot) + spin;
        }
        if (f != null) {
            Vec3 fp = f.getPosition(partial);
            s.off.set((float) (fp.x - s.x), (float) (fp.y - s.y), (float) (fp.z - s.z));
            s.followHeight = f.getBbHeight();
            for (Vec3 h : e.history) s.history.add(new Vector3f((float) (h.x - fp.x), (float) (h.y - fp.y), (float) (h.z - fp.z)));
        }
        for (Vec3 p : e.relativePoints()) s.points.add(new Vector3f((float) p.x, (float) p.y, (float) p.z));
    }

    @Override
    public void submit(State s, PoseStack poseStack, SubmitNodeCollector out, CameraRenderState camera) {
        float t = Mth.clamp(s.age / Math.max(1, s.life), 0f, 1f);
        Quaternionf cam = camera.orientation;
        boolean main = s.age <= s.life + 0.5f;
        poseStack.pushPose();
        poseStack.translate(s.off.x, s.off.y, s.off.z);
        Fx f = new Fx(s, poseStack, out, cam, t, main);
        switch (s.kind) {
            case RING -> ring(f);
            case SHOCKWAVE -> shockwave(f);
            case CIRCLE -> circle(f);
            case PILLAR -> pillar(f);
            case SLASH -> slash(f);
            case WHIRL -> whirl(f);
            case AURA -> aura(f);
            case DOME -> dome(f);
            case CHAIN -> chain(f);
            case BEAM -> beam(f);
            case BURST -> burst(f);
            case NOVA -> nova(f);
            case CRACKS -> cracks(f);
            case HALO -> halo(f);
            case BLINK -> blink(f);
            case MARK -> mark(f);
            case TRAIL -> trail(f);
            case SHIELD -> shield(f);
            case STORM -> storm(f);
            case SPIN_ARC -> spinArc(f);
        }
        poseStack.popPose();
        super.submit(s, poseStack, out, camera);
    }

    /** Contexte d'un rendu : etat, pile, collecteur, camera, avancement t (0..1), et si l'effet principal est encore visible. */
    private record Fx(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam, float t, boolean main) {
        long seed(int salt) {
            return s.seed * 7919L + salt;
        }

        /** Particules lumineuses (additif). */
        void glowParts(Identifier tex, FxPart.Look look, int salt, int n, float master, FxPart.Init init) {
            out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) -> FxPart.draw(b, p, cam, seed(salt), n, s.age, master, look, true, FxDraw.FULL, init));
        }

        /** Particules de matiere (fumee, poussiere, roche) eclairees par le monde. */
        void matterParts(Identifier tex, FxPart.Look look, int salt, int n, float master, FxPart.Init init) {
            out.submitCustomGeometry(ps, FxDraw.smoky(tex), (p, b) -> FxPart.draw(b, p, cam, seed(salt), n, s.age, master, look, false, s.lightCoords, init));
        }

        void groundGlow(Identifier tex, float y, float half, float rot, int rgb, float alpha) {
            if (alpha <= 0.003f) return;
            out.submitCustomGeometry(ps, FxDraw.additive(tex), (p, b) -> FxDraw.ground(b, p, 0, y, 0, half, rot, FxDraw.col(rgb, alpha)));
        }

        void groundDecal(Identifier tex, float half, float rot, float alpha) {
            if (alpha <= 0.003f) return;
            out.submitCustomGeometry(ps, FxDraw.decal(tex), (p, b) -> FxDraw.groundL(b, p, 0, 0.02f, 0, half, rot, FxDraw.colA(0xFFFFFF, alpha), s.lightCoords));
        }

        void flash(float x, float y, float z, float size, int rgb, float alpha) {
            if (alpha <= 0.003f) return;
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> FxDraw.billboard(b, p, cam, x, y, z, size, 0, FxDraw.col(rgb, alpha)));
        }
    }

    // ------------------------------------------------------------------------------------------ briques communes

    /** Bouffees de poussiere chassees vers l'exterieur depuis un cercle de rayon r0. */
    private static void dustRing(Fx f, int salt, int n, float r0, float speed, float bornMax, int rgb, float alpha) {
        f.matterParts(FxDraw.SMOKE, FxPart.Look.SHEET, salt, n, 1, (r, i, p) -> {
            float a = Mth.TWO_PI * i / n + r.nextFloat() * 0.5f, cs = Mth.cos(a), sn = Mth.sin(a);
            float rr = r0 * (0.75f + r.nextFloat() * 0.35f);
            p.x = cs * rr;
            p.z = sn * rr;
            p.y = 0.15f + r.nextFloat() * 0.25f;
            float v = speed * (0.6f + r.nextFloat() * 0.7f);
            p.vx = cs * v;
            p.vz = sn * v;
            p.vy = 0.015f + r.nextFloat() * 0.04f;
            p.drag = 0.14f;
            p.life = 16 + r.nextFloat() * 14;
            p.born = r.nextFloat() * bornMax;
            p.s0 = 0.35f + r.nextFloat() * 0.3f;
            p.s1 = p.s0 * (2.2f + r.nextFloat());
            p.roll = r.nextFloat() * Mth.TWO_PI;
            p.spin = (r.nextFloat() - 0.5f) * 0.05f;
            p.color = rgb;
            p.alpha = alpha * (0.6f + 0.4f * r.nextFloat());
        });
    }

    /** Gerbe d'etincelles etirees (avec gravite), depuis (x, y, z). */
    private static void sparks(Fx f, int salt, int n, float x, float y, float z, float speed, float up, float bornMax, int rgb) {
        f.glowParts(FxDraw.STREAK, FxPart.Look.STREAK, salt, n, 1, (r, i, p) -> {
            float a = r.nextFloat() * Mth.TWO_PI, el = up + (r.nextFloat() - 0.3f) * 0.9f;
            float v = speed * (0.4f + r.nextFloat() * 0.8f);
            p.x = x;
            p.y = y;
            p.z = z;
            p.vx = Mth.cos(a) * Mth.cos(el) * v;
            p.vz = Mth.sin(a) * Mth.cos(el) * v;
            p.vy = Mth.sin(el) * v;
            p.drag = 0.09f;
            p.grav = 0.028f;
            p.floor = 0.03f;
            p.life = 7 + r.nextFloat() * 9;
            p.born = r.nextFloat() * bornMax;
            p.s0 = 0.1f + r.nextFloat() * 0.06f;
            p.s1 = 0.03f;
            p.color = r.nextFloat() < 0.4f ? WHITE_HOT : rgb;
        });
    }

    /** Eclats de roche projetes qui retombent au sol. */
    private static void debris(Fx f, int salt, int n, float r0, float bornMax) {
        f.matterParts(FxDraw.ROCK, FxPart.Look.POINT, salt, n, 1, (r, i, p) -> {
            float a = r.nextFloat() * Mth.TWO_PI, rr = r0 * r.nextFloat();
            p.x = Mth.cos(a) * rr;
            p.z = Mth.sin(a) * rr;
            p.y = 0.1f;
            float v = 0.07f + r.nextFloat() * 0.16f;
            p.vx = Mth.cos(a) * v;
            p.vz = Mth.sin(a) * v;
            p.vy = 0.22f + r.nextFloat() * 0.25f;
            p.grav = 0.05f;
            p.drag = 0.02f;
            p.floor = 0.06f;
            p.life = 20 + r.nextFloat() * 10;
            p.born = r.nextFloat() * bornMax;
            p.s0 = p.s1 = 0.07f + r.nextFloat() * 0.13f;
            p.roll = r.nextFloat() * Mth.TWO_PI;
            p.spin = (r.nextFloat() - 0.5f) * 0.6f;
            p.color = 0xFFFFFF;
        });
    }

    /** Points de lumiere qui montent en flottant (magie, soins, benedictions). */
    private static void motes(Fx f, int salt, int n, float radius, float y0, float rise, float bornMax, int rgb, float master) {
        f.glowParts(FxDraw.GLOW, FxPart.Look.POINT, salt, n, master, (r, i, p) -> {
            float a = r.nextFloat() * Mth.TWO_PI, rr = radius * Mth.sqrt(r.nextFloat());
            p.x = Mth.cos(a) * rr;
            p.z = Mth.sin(a) * rr;
            p.y = y0 + r.nextFloat() * 0.4f;
            p.vy = rise * (0.6f + r.nextFloat() * 0.8f);
            p.vx = (r.nextFloat() - 0.5f) * 0.02f;
            p.vz = (r.nextFloat() - 0.5f) * 0.02f;
            p.life = 14 + r.nextFloat() * 16;
            p.born = r.nextFloat() * bornMax;
            p.s0 = 0.08f + r.nextFloat() * 0.1f;
            p.s1 = 0.02f;
            p.color = r.nextFloat() < 0.35f ? 0xFFFFFF : rgb;
        });
    }

    /** Flammes animees qui montent (planche FLAME). */
    private static void flames(Fx f, int salt, int n, float radius, float y0, float bornMax, int rgb, float size, float master) {
        f.glowParts(FxDraw.FLAME, FxPart.Look.SHEET, salt, n, master, (r, i, p) -> {
            float a = r.nextFloat() * Mth.TWO_PI, rr = radius * (0.5f + 0.5f * r.nextFloat());
            p.x = Mth.cos(a) * rr;
            p.z = Mth.sin(a) * rr;
            p.y = y0 + r.nextFloat() * 0.3f;
            p.vy = 0.05f + r.nextFloat() * 0.05f;
            p.drag = 0.05f;
            p.life = 10 + r.nextFloat() * 8;
            p.born = r.nextFloat() * bornMax;
            p.s0 = size * (0.7f + 0.5f * r.nextFloat());
            p.s1 = p.s0 * 0.6f;
            p.roll = (r.nextFloat() - 0.5f) * 0.3f;
            p.color = rgb;
        });
    }

    /** Fumee qui s'eleve depuis une zone (apres explosion, sol brule). */
    private static void smokeRise(Fx f, int salt, int n, float radius, float y0, float bornMax, int rgb, float alpha, float size) {
        f.matterParts(FxDraw.SMOKE, FxPart.Look.SHEET, salt, n, 1, (r, i, p) -> {
            float a = r.nextFloat() * Mth.TWO_PI, rr = radius * Mth.sqrt(r.nextFloat());
            p.x = Mth.cos(a) * rr;
            p.z = Mth.sin(a) * rr;
            p.y = y0 + r.nextFloat() * 0.3f;
            p.vx = Mth.cos(a) * 0.02f;
            p.vz = Mth.sin(a) * 0.02f;
            p.vy = 0.03f + r.nextFloat() * 0.04f;
            p.drag = 0.04f;
            p.life = 20 + r.nextFloat() * 16;
            p.born = r.nextFloat() * bornMax;
            p.s0 = size * (0.6f + 0.4f * r.nextFloat());
            p.s1 = p.s0 * 2.4f;
            p.roll = r.nextFloat() * Mth.TWO_PI;
            p.spin = (r.nextFloat() - 0.5f) * 0.04f;
            p.color = rgb;
            p.alpha = alpha;
        });
    }

    private static int mix(int a, int b, float k) {
        int r = (int) Mth.lerp(k, (a >> 16) & 255, (b >> 16) & 255), g = (int) Mth.lerp(k, (a >> 8) & 255, (b >> 8) & 255);
        int bl = (int) Mth.lerp(k, a & 255, b & 255);
        return (r << 16) | (g << 8) | bl;
    }

    /** Apparition rapide puis disparition sur la fin. */
    private static float fadeInOut(State s, float t, float in, float out) {
        return Math.min(Mth.clamp(s.age / Math.max(0.01f, in), 0f, 1f), Mth.clamp((1 - t) / out, 0f, 1f));
    }

    private static Vector3f forward(float yawDeg) {
        float y = yawDeg * Mth.DEG_TO_RAD;
        return new Vector3f(-Mth.sin(y), 0, Mth.cos(y));
    }

    private static Vector3f left(float yawDeg) {
        float y = yawDeg * Mth.DEG_TO_RAD;
        return new Vector3f(Mth.cos(y), 0, Mth.sin(y));
    }

    // ------------------------------------------------------------------------------------------ effets

    /** Anneau d'impact : front d'energie fin et dechire, poussiere chassee, quelques etincelles (plus de disque plat). */
    private void ring(Fx f) {
        State s = f.s();
        float t = f.t(), e = FxDraw.ease(t);
        if (f.main()) {
            float r = s.radius * (0.3f + 0.75f * e);
            f.groundGlow(FxDraw.SHOCK, 0.06f, r, s.seed, s.color, (1 - t) * 0.45f);
            f.groundGlow(FxDraw.RING, 0.07f, r * 1.02f, s.seed * 0.7f, mix(s.color, 0xFFFFFF, 0.3f), (1 - t) * (1 - t) * 0.5f);
        }
        dustRing(f, 1, Math.min(22, 8 + (int) (s.radius * 3)), s.radius * 0.35f, 0.09f + s.radius * 0.03f, 3, mix(DUST, s.color, 0.15f), 0.45f);
        motes(f, 2, 10, s.radius * 0.8f, 0.05f, 0.05f, Math.max(1, s.life * 0.5f), s.color, 0.9f);
    }

    /** Onde de choc : flash, front poudreux qui s'etend, mur d'energie bas, fissures, brulure, roches projetees, poussiere. */
    private void shockwave(Fx f) {
        State s = f.s();
        float t = f.t(), e = FxDraw.ease(t);
        float r = s.radius * (0.2f + 0.85f * e);
        f.groundDecal(FxDraw.SCORCH, s.radius * 0.55f, s.seed, 0.85f * Mth.clamp((s.life + SkillFxEntity.LINGER - s.age) / 10f, 0, 1));
        f.groundGlow(FxDraw.CRACK, 0.05f, s.radius * 0.7f, s.seed * 1.3f, s.color, Math.max(0, 1 - t * 1.2f) * 0.95f);
        if (f.main()) {
            f.groundGlow(FxDraw.SHOCK, 0.07f, r, s.seed, s.color, (1 - t) * 0.55f);
            f.groundGlow(FxDraw.RING, 0.08f, r * 1.01f, s.seed + 2, mix(s.color, 0xFFFFFF, 0.35f), (1 - t) * (1 - t) * 0.55f);
            float h = 1.3f * (1 - t) * (0.6f + 0.4f * Math.min(1, s.radius / 4));
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WAVE),
                    (p, b) -> FxDraw.cylinder(b, p, 0, 0, 0, r * 0.9f, h, 40, s.seed * 0.13f, FxDraw.col(s.color, (1 - t) * 0.45f)));
            f.flash(0, 0.4f, 0, s.radius * 0.9f * (1 - t), WHITE_HOT, Math.max(0, 1 - t * 3) * 0.7f);
        }
        dustRing(f, 1, Math.min(30, 12 + (int) (s.radius * 4)), s.radius * 0.25f, 0.16f + s.radius * 0.04f, 4, DUST, 0.6f);
        debris(f, 2, Math.min(18, 6 + (int) (s.radius * 2.5f)), s.radius * 0.5f, 3);
        sparks(f, 3, 16, 0, 0.3f, 0, 0.45f, 0.7f, 2, s.color);
        smokeRise(f, 4, 6, s.radius * 0.4f, 0.1f, 6, SMOKE_GREY, 0.35f, 0.6f);
    }

    /** Cercle magique : runes HD tournant en sens contraires, lueur au sol, particules qui s'elevent, colonne de lumiere tenue. */
    private void circle(Fx f) {
        State s = f.s();
        float t = f.t();
        float sc = FxDraw.ease(Math.min(1, s.age / 6f));
        float a = fadeInOut(s, t, 2, 0.25f);
        float r = s.radius * sc;
        if (f.main()) {
            f.groundGlow(FxDraw.GLOW, 0.03f, r * 1.1f, 0, s.color, a * 0.45f);
            f.groundGlow(FxDraw.RUNES, 0.05f, r, s.age * 0.035f, s.color, a);
            f.groundGlow(FxDraw.RUNES, 0.055f, r * 0.55f, -s.age * 0.06f, mix(s.color, 0xFFFFFF, 0.45f), a * 0.8f);
            float pulse = 0.5f + 0.5f * Mth.sin(s.age * 0.35f);
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, r * 0.92f, 0.9f + 0.4f * pulse, 40, s.age * 0.01f, FxDraw.col(s.color, a * 0.35f)));
        }
        motes(f, 1, 30, s.radius * 0.95f, 0.05f, 0.06f, Math.max(1, s.life - 8), s.color, 1);
    }

    /** Colonne de lumiere : coeur blanc, volutes qui montent en spirale, flash et anneau d'impact au sol. */
    private void pillar(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = fadeInOut(s, t, 2, 0.4f);
        float h = 9f * FxDraw.ease(Math.min(1, s.age / 3f));
        if (f.main()) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WAVE), (p, b) -> {
                FxDraw.cylinder(b, p, 0, 0, 0, s.radius, h, 28, s.age * 0.04f, FxDraw.col(s.color, a * 0.3f));
                FxDraw.cylinder(b, p, 0, 0, 0, s.radius * 0.6f, h * 0.95f, 20, -s.age * 0.07f, FxDraw.col(mix(s.color, 0xFFFFFF, 0.3f), a * 0.4f));
                FxDraw.cylinder(b, p, 0, 0, 0, s.radius * 0.22f, h, 12, s.age * 0.1f, FxDraw.col(0xFFFFFF, a * 0.6f));
            });
            f.groundGlow(FxDraw.SHOCK, 0.06f, s.radius * (1.3f + 1.2f * FxDraw.ease(Math.min(1, s.age / 8f))), s.seed, s.color, 0.6f * a * Math.max(0, 1 - s.age / 10f));
            f.groundGlow(FxDraw.GLOW, 0.05f, s.radius * 2.2f, 0, s.color, a * 0.4f);
            f.flash(0, 0.5f, 0, s.radius * 2.5f, WHITE_HOT, Math.max(0, 1 - s.age / 4f) * 0.6f);
        }
        f.glowParts(FxDraw.GLOW, FxPart.Look.POINT, 1, 36, 1, (r, i, p) -> {
            float ang = i * 0.9f, rad = s.radius * (0.7f + 0.5f * r.nextFloat());
            p.x = Mth.cos(ang) * rad;
            p.z = Mth.sin(ang) * rad;
            p.y = r.nextFloat() * 0.5f;
            p.vy = 0.18f + r.nextFloat() * 0.12f;
            p.vx = -Mth.sin(ang) * 0.06f;
            p.vz = Mth.cos(ang) * 0.06f;
            p.life = 14 + r.nextFloat() * 10;
            p.born = r.nextFloat() * Math.max(1, s.life - 6);
            p.s0 = 0.14f;
            p.s1 = 0.03f;
            p.color = r.nextFloat() < 0.5f ? 0xFFFFFF : s.color;
        });
        dustRing(f, 2, 12, s.radius, 0.12f, 2, DUST, 0.4f);
    }

    /** Arc de lame : croissant HD au bord tranchant, eclats qui s'en detachent. */
    private void slash(Fx f) {
        State s = f.s();
        float t = f.t();
        float head = 70 - 140 * FxDraw.ease(Math.min(1, t * 2.2f));
        float tail = Math.min(70, head + 110);
        float a = 1 - t * t;
        Vector3f fwd = forward(s.yaw), lft = left(s.yaw);
        Vector3f e2 = new Vector3f(lft).mul(Mth.cos(0.35f)).add(0, Mth.sin(0.35f), 0);
        Vector3f c = new Vector3f(0, 1.15f, 0);
        if (f.main()) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.SLASH), (p, b) -> {
                int chunks = 8;
                for (int i = 0; i < chunks; i++) {
                    float k0 = (float) i / chunks, k1 = (float) (i + 1) / chunks;
                    float a0 = (tail + (head - tail) * k0) * Mth.DEG_TO_RAD, a1 = (tail + (head - tail) * k1) * Mth.DEG_TO_RAD;
                    float al = a * (0.15f + 0.85f * k1 * k1);
                    FxDraw.arc(b, p, c, fwd, e2, s.radius - 1.1f, s.radius, a0, a1, 3, FxDraw.col(s.color, al));
                    FxDraw.arc(b, p, c, fwd, e2, s.radius - 0.35f, s.radius + 0.1f, a0, a1, 3, FxDraw.col(0xFFFFFF, al * 0.8f));
                }
            });
        }
        float hr = head * Mth.DEG_TO_RAD;
        Vector3f tip = new Vector3f(fwd).mul(Mth.cos(hr) * s.radius).add(new Vector3f(e2).mul(Mth.sin(hr) * s.radius)).add(c);
        if (f.main()) f.flash(tip.x, tip.y, tip.z, 0.6f, s.color, a * 0.8f);
        sparks(f, 1, 12, tip.x, tip.y, tip.z, 0.3f, 0.2f, 4, s.color);
    }

    /** Lames tournoyantes : volutes de vent a plusieurs hauteurs, croissants, poussiere aux pieds. */
    private void whirl(Fx f) {
        State s = f.s();
        float t = f.t();
        float rot = -s.age * 0.55f;
        float a = Math.min(1, (1 - t) * 3) * Math.min(1, s.age / 2);
        Vector3f e1 = new Vector3f(1, 0, 0), e2 = new Vector3f(0, 0, 1);
        if (f.main()) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WISP), (p, b) -> {
                for (int k = 0; k < 5; k++) {
                    float y = 0.3f + k * 0.38f, a0 = rot * (1 + k * 0.12f) + k * 1.3f, rr = s.radius * (0.65f + 0.08f * k);
                    FxDraw.arc(b, p, new Vector3f(0, y, 0), e1, e2, rr - 0.35f, rr, a0, a0 + 2.6f, 14, FxDraw.col(mix(s.color, 0xFFFFFF, 0.5f), a * 0.55f));
                }
            });
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.SLASH), (p, b) -> {
                for (int k = 0; k < 2; k++) {
                    float a0 = rot + k * Mth.PI;
                    FxDraw.arc(b, p, new Vector3f(0, 1.0f, 0), e1, e2, s.radius - 0.9f, s.radius, a0 + 2.3f, a0, 16, FxDraw.col(s.color, a));
                }
            });
        }
        dustRing(f, 1, 18, s.radius * 0.6f, 0.06f, Math.max(1, s.life - 4), DUST, 0.45f);
    }

    /** Aura : flammes animees qui montent autour du corps, braises, lueur douce au sol. */
    private void aura(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = fadeInOut(s, t, 4, 0.12f);
        if (f.main()) f.groundGlow(FxDraw.GLOW, 0.05f, 1.4f, 0, s.color, a * 0.55f);
        flames(f, 1, 40, 0.65f, 0.0f, Math.max(1, s.life - 10), s.color, 0.42f, a > 0 ? 1 : 0);
        f.glowParts(FxDraw.GLOW, FxPart.Look.POINT, 2, 26, 1, (r, i, p) -> {
            float ang = r.nextFloat() * Mth.TWO_PI;
            p.x = Mth.cos(ang) * 0.5f;
            p.z = Mth.sin(ang) * 0.5f;
            p.y = 0.2f + r.nextFloat();
            p.vy = 0.05f + r.nextFloat() * 0.06f;
            p.vx = Mth.cos(ang) * 0.02f;
            p.vz = Mth.sin(ang) * 0.02f;
            p.life = 10 + r.nextFloat() * 12;
            p.born = r.nextFloat() * Math.max(1, s.life - 6);
            p.s0 = 0.07f;
            p.s1 = 0.02f;
            p.color = mix(s.color, 0xFFFFFF, 0.5f);
        });
    }

    /** Dome : alveoles HD, bord lumineux qui pulse, ondulation a l'apparition, reflets qui glissent. */
    private void dome(Fx f) {
        State s = f.s();
        float t = f.t();
        if (!f.main()) return;
        float a = fadeInOut(s, t, 4, 0.12f) * (0.32f + 0.1f * Mth.sin(s.age * 0.25f));
        float grow = FxDraw.ease(Math.min(1, s.age / 6f));
        float r = s.radius * grow * (1 + 0.04f * Mth.sin(s.age * 0.6f) * Math.max(0, 1 - s.age / 12f));
        f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.HEX), (p, b) -> {
            FxDraw.sphere(b, p, 0, 0.9f, 0, r, 10, 20, s.age * 0.015f, FxDraw.col(s.color, a));
            FxDraw.sphere(b, p, 0, 0.9f, 0, r * 0.97f, 8, 16, -s.age * 0.02f, FxDraw.col(mix(s.color, 0xFFFFFF, 0.5f), a * 0.35f));
        });
        f.groundGlow(FxDraw.GLOW, 0.04f, r * 1.3f, 0, s.color, a * 1.2f);
        f.groundGlow(FxDraw.RING, 0.05f, r * 1.02f, s.age * 0.03f, s.color, a * 1.6f);
        if (s.age < 8) f.flash(0, 0.9f, 0, r * 1.4f, s.color, (1 - s.age / 8f) * 0.6f);
        motes(f, 1, 14, r * 0.9f, 0.1f, 0.03f, Math.max(1, s.life - 10), s.color, 0.8f);
    }

    /** Chaine d'eclairs : arcs qui crepitent, flash et gerbe d'etincelles a chaque cible. */
    private void chain(Fx f) {
        State s = f.s();
        float t = f.t();
        if (s.points.size() < 2) return;
        float a = 1 - t * t;
        int flick = (int) (s.age / 2);
        if (f.main()) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.BEAM), (p, b) -> {
                for (int i = 0; i + 1 < s.points.size(); i++) {
                    FxDraw.bolt(b, p, f.cam(), s.points.get(i), s.points.get(i + 1), s.seed * 31L + flick * 7L + i, 0.16f,
                            FxDraw.col(s.color, a), FxDraw.col(0xFFFFFF, a));
                    FxDraw.bolt(b, p, f.cam(), s.points.get(i), s.points.get(i + 1), s.seed * 17L + flick * 13L + i, 0.07f,
                            FxDraw.col(s.color, a * 0.6f), FxDraw.col(0xFFFFFF, a * 0.6f));
                }
            });
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.GLOW), (p, b) -> {
                for (Vector3f v : s.points) FxDraw.billboard(b, p, f.cam(), v.x, v.y, v.z, 0.9f + 0.3f * Mth.sin(s.age * 2), 0, FxDraw.col(s.color, a));
            });
        }
        for (int k = 1; k < s.points.size(); k++) {
            Vector3f v = s.points.get(k);
            sparks(f, 10 + k, 8, v.x, v.y, v.z, 0.35f, 0.3f, 2, s.color);
        }
    }

    /** Rayon : filaments qui defilent, coeur blanc, impact eclatant au bout. */
    private void beam(Fx f) {
        State s = f.s();
        float t = f.t();
        if (s.points.size() < 2) return;
        Vector3f from = s.points.get(0), to = s.points.get(s.points.size() - 1);
        float w = s.radius * (1 - t * t);
        if (f.main()) {
            float u = -s.age * 0.25f, len = from.distance(to) / 3f;
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.BEAM), (p, b) -> {
                FxDraw.ribbon(b, p, f.cam(), from, to, w * 1.4f, w * 1.4f, u, u + len, FxDraw.col(s.color, (1 - t) * 0.7f), FxDraw.col(s.color, (1 - t) * 0.7f));
                FxDraw.ribbon(b, p, f.cam(), from, to, w * 0.4f, w * 0.4f, -u, -u + len, FxDraw.col(0xFFFFFF, 1 - t), FxDraw.col(0xFFFFFF, 1 - t));
            });
            f.flash(to.x, to.y, to.z, w * 3.5f, s.color, 1 - t);
            f.flash(from.x, from.y, from.z, w * 2f, s.color, (1 - t) * 0.7f);
        }
        sparks(f, 1, 14, to.x, to.y, to.z, 0.35f, 0.3f, Math.max(1, s.life - 3), s.color);
    }

    /** Explosion : flash, boule de feu animee en couches, etincelles projetees, fumee qui monte, brulure au sol. */
    private void burst(Fx f) {
        State s = f.s();
        float t = f.t();
        float rad = s.radius;
        if (f.main()) {
            f.flash(0, 0, 0, rad * 2.2f, WHITE_HOT, Math.max(0, 1 - s.age / 3f));
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.BURST), (p, b) -> {
                for (int k = 0; k < 3; k++) {
                    float kt = Mth.clamp(t * (1.0f + k * 0.15f), 0, 0.999f);
                    float[] uv = FxDraw.frame((int) (kt * 16));
                    int c = k == 0 ? mix(s.color, WHITE_HOT, 0.5f) : s.color;
                    FxDraw.billboardUV(b, p, f.cam(), 0, 0.1f * k, 0, rad * (1.1f + 0.35f * k), s.seed + k * 2.1f, uv[0], uv[1], uv[2], uv[3],
                            FxDraw.col(c, 1 - k * 0.2f), FxDraw.FULL);
                }
            });
        }
        sparks(f, 1, 18, 0, 0, 0, 0.35f + rad * 0.1f, 0.4f, 1.5f, s.color);
        smokeRise(f, 2, 7, rad * 0.4f, -0.2f, 4, SMOKE_GREY, 0.45f, rad * 0.55f);
        if (rad >= 1.5f) {
            f.groundDecal(FxDraw.SCORCH, rad * 0.6f, s.seed, 0.7f * Mth.clamp((s.life + SkillFxEntity.LINGER - s.age) / 10f, 0, 1));
            debris(f, 3, 8, rad * 0.4f, 2);
        }
    }

    /** Nova de glace : pics HD qui jaillissent, brume froide chassee, givre au sol, eclats scintillants. */
    private void nova(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = 1 - t;
        f.groundGlow(FxDraw.CRACK, 0.05f, s.radius * 0.9f, s.seed, mix(s.color, 0xFFFFFF, 0.3f), Math.max(0, 1 - t * 1.1f) * 0.8f);
        if (f.main()) {
            f.groundGlow(FxDraw.SHOCK, 0.06f, s.radius * FxDraw.ease(t), s.seed, s.color, a * 0.5f);
            RandomSource r = RandomSource.create(s.seed);
            int n = 20;
            float grow = Mth.sin(Math.min(1, t * 2.5f) * Mth.HALF_PI) * (t > 0.7f ? (1 - t) / 0.3f : 1);
            float[] rr = new float[n], hh = new float[n], tilt = new float[n];
            for (int i = 0; i < n; i++) {
                rr[i] = 0.75f + 0.25f * r.nextFloat();
                hh[i] = 0.8f + 0.7f * r.nextFloat();
                tilt[i] = 0.15f + 0.3f * r.nextFloat();
            }
            f.out().submitCustomGeometry(f.ps(), FxDraw.translucent(FxDraw.SHARD), (p, b) -> {
                float rad = s.radius * Math.min(1, t * 1.6f);
                for (int i = 0; i < n; i++) {
                    float ang = Mth.TWO_PI * i / n;
                    float x = Mth.cos(ang) * rad * rr[i], z = Mth.sin(ang) * rad * rr[i];
                    float h = 1.5f * grow * hh[i], w = 0.2f + 0.1f * hh[i];
                    float tx = Mth.cos(ang) * tilt[i] * h, tz = Mth.sin(ang) * tilt[i] * h;
                    int c = FxDraw.colA(0xFFFFFF, Math.min(1, a * 2));
                    FxDraw.quad(b, p, new Vector3f(x - w * Mth.sin(ang), 0, z + w * Mth.cos(ang)), new Vector3f(x + w * Mth.sin(ang), 0, z - w * Mth.cos(ang)),
                            new Vector3f(x + tx + w * Mth.sin(ang) * 0.1f, h, z + tz), new Vector3f(x + tx - w * Mth.sin(ang) * 0.1f, h, z + tz), 0, 0, 1, 1, c);
                    FxDraw.quad(b, p, new Vector3f(x - w * Mth.cos(ang), 0, z - w * Mth.sin(ang)), new Vector3f(x + w * Mth.cos(ang), 0, z + w * Mth.sin(ang)),
                            new Vector3f(x + tx, h, z + tz), new Vector3f(x + tx, h, z + tz), 0, 0, 1, 1, c);
                }
            });
        }
        dustRing(f, 1, 24, s.radius * 0.3f, 0.14f + s.radius * 0.03f, 3, mix(0xE6F4FF, s.color, 0.2f), 0.55f);
        motes(f, 2, 20, s.radius, 0.1f, 0.04f, 8, 0xE8FAFF, 1);
    }

    /** Fissures : reseau HD qui s'ouvre, lueur qui palpite, poussiere et braises qui s'echappent. */
    private void cracks(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = t < 0.6f ? 1 : (1 - t) / 0.4f;
        float open = FxDraw.ease(Math.min(1, t * 5));
        if (f.main()) {
            f.groundGlow(FxDraw.CRACK, 0.05f, s.radius * open, s.seed, s.color, a * (0.85f + 0.15f * Mth.sin(s.age * 0.8f)));
            f.groundGlow(FxDraw.GLOW, 0.04f, s.radius * 0.6f, 0, s.color, a * 0.35f);
        }
        f.groundDecal(FxDraw.SCORCH, s.radius * 0.5f, s.seed * 0.3f, 0.6f * Mth.clamp((s.life + SkillFxEntity.LINGER - s.age) / 10f, 0, 1));
        motes(f, 1, 16, s.radius * 0.8f, 0.02f, 0.07f, Math.max(1, s.life * 0.7f), s.color, 1);
        smokeRise(f, 2, 5, s.radius * 0.6f, 0, 6, DUST, 0.35f, 0.5f);
    }

    /** Benediction : anneau dore au-dessus de la tete, rayons de lumiere, particules qui montent autour du corps. */
    private void halo(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = fadeInOut(s, t, 4, 0.2f);
        if (f.main()) {
            f.groundGlow(FxDraw.RING, s.followHeight + 0.45f, 0.42f, -s.age * 0.12f, s.color, a);
            f.groundGlow(FxDraw.GLOW, s.followHeight + 0.45f, 0.7f, 0, s.color, a * 0.5f);
            f.groundGlow(FxDraw.GLOW, 0.05f, s.radius * 1.1f, 0, s.color, a * 0.45f);
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0, 0, s.radius * 0.7f, s.followHeight + 0.8f, 32, s.age * 0.01f, FxDraw.col(s.color, a * 0.12f)));
        }
        motes(f, 1, 26, s.radius * 0.8f, 0.0f, 0.07f, Math.max(1, s.life - 10), s.color, 1);
    }

    /** Teleportation : etincelles aspirees vers le centre, eclair de lumiere, bouffee de fumee magique. */
    private void blink(Fx f) {
        State s = f.s();
        float t = f.t();
        if (f.main()) f.flash(0, 1, 0, 1.6f * Mth.sin(t * Mth.PI), s.color, 1);
        f.glowParts(FxDraw.STREAK, FxPart.Look.STREAK, 1, 24, 1, (r, i, p) -> {
            Vector3f d = new Vector3f(r.nextFloat() - 0.5f, r.nextFloat() - 0.5f, r.nextFloat() - 0.5f).normalize();
            float rr = s.radius * (0.8f + 0.4f * r.nextFloat());
            p.x = d.x * rr;
            p.y = 1 + d.y * rr;
            p.z = d.z * rr;
            float life = Math.max(4, s.life * (0.6f + 0.3f * r.nextFloat()));
            p.vx = -d.x * rr / life * 1.3f;
            p.vy = -d.y * rr / life * 1.3f;
            p.vz = -d.z * rr / life * 1.3f;
            p.life = life;
            p.s0 = 0.1f;
            p.s1 = 0.05f;
            p.color = r.nextFloat() < 0.4f ? 0xFFFFFF : s.color;
        });
        smokeRise(f, 2, 6, 0.5f, 0.3f, 3, mix(s.color, 0x404060, 0.6f), 0.4f, 0.55f);
    }

    /** Marque runique au-dessus d'une creature. */
    private void mark(Fx f) {
        State s = f.s();
        if (!f.main()) return;
        float a = fadeInOut(s, f.t(), 3, 0.2f);
        float y = s.followHeight + 0.65f + 0.1f * Mth.sin(s.age * 0.2f);
        f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.MARK), (p, b) -> FxDraw.billboard(b, p, f.cam(), 0, y, 0, 0.36f, 0, FxDraw.col(s.color, a)));
        f.flash(0, y, 0, 0.7f, s.color, a * 0.45f);
    }

    /** Trainee de vitesse : volutes de vent et poussiere derriere le lanceur. */
    private void trail(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = 1 - t;
        if (f.main() && s.history.size() > 1) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.BEAM), (p, b) -> {
                for (int i = 0; i + 1 < s.history.size(); i++) {
                    float k0 = 1 - i / 10f, k1 = 1 - (i + 1) / 10f;
                    Vector3f h0 = new Vector3f(s.history.get(i)).add(0, 1.0f, 0), h1 = new Vector3f(s.history.get(i + 1)).add(0, 1.0f, 0);
                    FxDraw.ribbon(b, p, f.cam(), h0, h1, 0.55f * k0, 0.55f * k1, 0, 1, FxDraw.col(s.color, a * 0.5f * k0), FxDraw.col(s.color, a * 0.5f * k1));
                    Vector3f l0 = new Vector3f(s.history.get(i)).add(0, 0.35f, 0), l1 = new Vector3f(s.history.get(i + 1)).add(0, 0.35f, 0);
                    FxDraw.ribbon(b, p, f.cam(), l0, l1, 0.35f * k0, 0.35f * k1, 0, 1, FxDraw.col(0xFFFFFF, a * 0.35f * k0), FxDraw.col(0xFFFFFF, a * 0.35f * k1));
                }
            });
        }
        if (!s.history.isEmpty()) {
            List<Vector3f> hist = new ArrayList<>(s.history);
            f.matterParts(FxDraw.SMOKE, FxPart.Look.SHEET, 1, 14, 1, (r, i, p) -> {
                Vector3f h = hist.get(Math.min(hist.size() - 1, i % hist.size()));
                p.x = h.x + (r.nextFloat() - 0.5f) * 0.4f;
                p.y = h.y + 0.2f;
                p.z = h.z + (r.nextFloat() - 0.5f) * 0.4f;
                p.vy = 0.02f;
                p.life = 14;
                p.born = 0;
                p.s0 = 0.3f;
                p.s1 = 0.8f;
                p.roll = r.nextFloat() * 6;
                p.color = DUST;
                p.alpha = 0.4f;
            });
        }
    }

    /** Bouclier projete : blason HD, alveoles, eclats sur le choc. */
    private void shield(Fx f) {
        State s = f.s();
        float t = f.t();
        Vector3f fwd = forward(s.yaw), lft = left(s.yaw);
        float sc = s.radius * (0.6f + 0.4f * FxDraw.ease(Math.min(1, t * 3)));
        float a = 1 - t;
        Vector3f c = new Vector3f(fwd).mul(1.1f + 0.4f * FxDraw.ease(t)).add(0, 1.1f, 0);
        Vector3f l = new Vector3f(lft).mul(sc), u = new Vector3f(0, sc, 0);
        if (f.main()) {
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.SHIELD), (p, b) -> FxDraw.quad(b, p,
                    new Vector3f(c).add(l).sub(u), new Vector3f(c).sub(l).sub(u), new Vector3f(c).sub(l).add(u), new Vector3f(c).add(l).add(u),
                    0, 0, 1, 1, FxDraw.col(s.color, a)));
            Vector3f l2 = new Vector3f(l).mul(1.25f), u2 = new Vector3f(u).mul(1.25f);
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.HEX), (p, b) -> FxDraw.quad(b, p,
                    new Vector3f(c).add(l2).sub(u2), new Vector3f(c).sub(l2).sub(u2), new Vector3f(c).sub(l2).add(u2), new Vector3f(c).add(l2).add(u2),
                    0, 0, 1, 1, FxDraw.col(s.color, a * 0.35f)));
            f.flash(c.x, c.y, c.z, sc * 1.8f, s.color, a * 0.5f * Math.max(0, 1 - s.age / 5f) + a * 0.15f);
        }
        sparks(f, 1, 14, c.x, c.y, c.z, 0.3f, 0.2f, 2, s.color);
    }

    /** Orage : nuages animes sombres qui tournent, eclairs avec flash, pluie fine. */
    private void storm(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = fadeInOut(s, t, 6, 0.2f);
        float y = 5.5f;
        f.matterParts(FxDraw.SMOKE, FxPart.Look.SHEET, 1, 26, a, (r, i, p) -> {
            float ang = r.nextFloat() * Mth.TWO_PI, rad = s.radius * (0.2f + 0.8f * r.nextFloat());
            p.x = Mth.cos(ang) * rad;
            p.z = Mth.sin(ang) * rad;
            p.y = y + r.nextFloat() * 0.8f;
            p.vx = -Mth.sin(ang) * 0.04f;
            p.vz = Mth.cos(ang) * 0.04f;
            p.life = 26;
            p.born = r.nextFloat() * Math.max(1, s.life - 20);
            p.s0 = 1.4f + r.nextFloat();
            p.s1 = p.s0 * 1.3f;
            p.roll = r.nextFloat() * 6;
            p.spin = 0.01f;
            p.color = 0x3A3A48;
            p.alpha = 0.85f;
        });
        f.glowParts(FxDraw.STREAK, FxPart.Look.STREAK, 2, 40, a * 0.5f, (r, i, p) -> {
            float ang = r.nextFloat() * Mth.TWO_PI, rad = s.radius * Mth.sqrt(r.nextFloat());
            p.x = Mth.cos(ang) * rad;
            p.z = Mth.sin(ang) * rad;
            p.y = y - 0.3f;
            p.vy = -0.6f;
            p.floor = 0.05f;
            p.life = 9;
            p.born = r.nextFloat() * Math.max(1, s.life - 9);
            p.s0 = p.s1 = 0.03f;
            p.color = 0x9FB4D8;
        });
        if (f.main() && ((int) s.age) % 6 < 2) {
            RandomSource r = RandomSource.create(s.seed + (int) (s.age / 6));
            float ang = r.nextFloat() * Mth.TWO_PI, rad = r.nextFloat() * s.radius;
            Vector3f top = new Vector3f(Mth.cos(ang) * rad * 0.5f, y, Mth.sin(ang) * rad * 0.5f);
            Vector3f bottom = new Vector3f(Mth.cos(ang) * rad, 0, Mth.sin(ang) * rad);
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.BEAM), (p, b) -> FxDraw.bolt(b, p, f.cam(), top, bottom, s.seed + (long) s.age, 0.2f,
                    FxDraw.col(s.color, a), FxDraw.col(0xFFFFFF, a)));
            f.flash(bottom.x, 0.3f, bottom.z, 1.6f, s.color, a);
            f.flash(top.x, y, top.z, 3.5f, s.color, a * 0.5f);
            f.groundGlow(FxDraw.CRACK, 0.05f, 1.2f, s.age, s.color, a * 0.8f);
        }
    }

    /**
     * Trainee de lame en vrille : la tete de l'arc suit la lame du lanceur (lacet du corps + rotation de l'animation),
     * croissant HD qui s'efface sur ~300 degres, volutes de vent, poussiere soulevee et etincelles au bout de la lame.
     */
    private void spinArc(Fx f) {
        State s = f.s();
        float t = f.t();
        float a = fadeInOut(s, t, 1.5f, 0.25f);
        // lame tendue a droite et un peu devant : direction = avant + 60 degres vers la droite
        // le corps tourne vers la gauche (lacet decroissant) : la trainee reste du cote des angles croissants
        float head = Float.isNaN(s.bodyYaw) ? -s.age * 1.75f : (s.bodyYaw + 150f) * Mth.DEG_TO_RAD;
        float span = 5.0f * Math.min(1, s.age / 3f);
        Vector3f e1 = new Vector3f(1, 0, 0), e2 = new Vector3f(0, 0, 1);
        Vector3f c1 = new Vector3f(0, 1.05f, 0), c2 = new Vector3f(0, 0.55f, 0);
        if (f.main()) {
            int chunks = 10;
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.SLASH), (p, b) -> {
                for (int i = 0; i < chunks; i++) {
                    float k0 = (float) i / chunks, k1 = (float) (i + 1) / chunks;
                    float a0 = head + span * (1 - k0), a1 = head + span * (1 - k1);
                    float al = a * k1 * k1;
                    FxDraw.arc(b, p, c1, e1, e2, s.radius - 1.2f, s.radius, a0, a1, 4, FxDraw.col(s.color, al));
                    FxDraw.arc(b, p, c1, e1, e2, s.radius - 0.35f, s.radius + 0.1f, a0, a1, 4, FxDraw.col(0xFFFFFF, al * 0.85f));
                }
            });
            f.out().submitCustomGeometry(f.ps(), FxDraw.additive(FxDraw.WISP), (p, b) -> {
                for (int i = 0; i < chunks; i++) {
                    float k0 = (float) i / chunks, k1 = (float) (i + 1) / chunks;
                    float a0 = head + span * 0.8f * (1 - k0) + 0.3f, a1 = head + span * 0.8f * (1 - k1) + 0.3f;
                    FxDraw.arc(b, p, c2, e1, e2, s.radius - 0.9f, s.radius - 0.3f, a0, a1, 4, FxDraw.col(mix(s.color, 0xFFFFFF, 0.5f), a * k1 * 0.5f));
                }
            });
            float tx = Mth.cos(head) * s.radius, tz = Mth.sin(head) * s.radius;
            f.flash(tx, 1.05f, tz, 0.55f, 0xFFFFFF, a * 0.9f);
            f.flash(tx, 1.05f, tz, 1.2f, s.color, a * 0.6f);
            f.groundGlow(FxDraw.SHOCK, 0.06f, s.radius * (0.85f + 0.2f * t), head, s.color, a * 0.35f);
        }
        // etincelles arrachees au bout de la lame (le long du trajet de la tete)
        float headRate = Float.isNaN(s.bodyYaw) ? -1.75f : 0;
        f.glowParts(FxDraw.STREAK, FxPart.Look.STREAK, 1, 30, 1, (r, i, p) -> {
            float born = r.nextFloat() * Math.max(1, s.life - 3);
            float ang = (Float.isNaN(s.bodyYaw) ? born * headRate : head + (s.age - born) * 0.9f) + r.nextFloat() * 0.3f;
            float rr = s.radius * (0.85f + r.nextFloat() * 0.2f);
            p.x = Mth.cos(ang) * rr;
            p.z = Mth.sin(ang) * rr;
            p.y = 0.8f + r.nextFloat() * 0.5f;
            float v = 0.18f + r.nextFloat() * 0.2f;
            p.vx = (Mth.sin(ang) + Mth.cos(ang) * 0.6f) * v;
            p.vz = (-Mth.cos(ang) + Mth.sin(ang) * 0.6f) * v;
            p.vy = 0.05f + r.nextFloat() * 0.1f;
            p.drag = 0.1f;
            p.grav = 0.025f;
            p.floor = 0.03f;
            p.life = 6 + r.nextFloat() * 6;
            p.born = born;
            p.s0 = 0.09f;
            p.s1 = 0.03f;
            p.color = r.nextFloat() < 0.5f ? WHITE_HOT : s.color;
        });
        dustRing(f, 2, 22, s.radius * 0.5f, 0.09f, Math.max(1, s.life - 3), DUST, 0.5f);
    }
}
