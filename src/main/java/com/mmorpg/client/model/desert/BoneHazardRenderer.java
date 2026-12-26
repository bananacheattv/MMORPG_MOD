package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.desert.BoneHazardEntity;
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

/**
 * Zones au sol de la famille des squelettes du desert.
 * <ul>
 *   <li>Hurlement : anneau d'ame a crocs (texture) qui s'elargit avec le front de l'onde, mur d'ame translucide sur le
 *       front, echo plus pale derriere, disque qui s'eteint.</li>
 *   <li>Pluie de fleches : cible de bronze qui tourne et se resserre au sol (de plus en plus vive), puis des fleches d'os
 *       tombent du ciel et restent plantees un instant.</li>
 * </ul>
 */
public class BoneHazardRenderer extends EntityRenderer<BoneHazardEntity, BoneHazardRenderer.State> {
    private static final Identifier HOWL = MMORPG.id("textures/entity/chacalos/onde.png");
    private static final Identifier TARGET = MMORPG.id("textures/entity/sablarcos/cible.png");
    private static final Identifier ARROW = MMORPG.id("textures/entity/sablarcos/fleche.png");
    private static final Identifier WALL = MMORPG.id("textures/entity/vautros/paroi.png");
    private static final Identifier SPIRAL = MMORPG.id("textures/entity/vautros/spirale.png");
    private static final Identifier GLYPHS = MMORPG.id("textures/entity/embaumos/glyphes.png");
    private static final Identifier CLOUD = MMORPG.id("textures/entity/embaumos/nuage.png");
    private static final Identifier POOL = MMORPG.id("textures/entity/scorpios/flaque.png");
    private static final Identifier QUICK = MMORPG.id("textures/entity/pharaos/sables.png");
    private static final Identifier SPIKE = MMORPG.id("textures/entity/pharaos/pic.png");
    private static final Identifier RAY = MMORPG.id("textures/entity/pharaos/rayon.png");
    private static final int SOUL = 0x3CC9BB, PALE = 0x8AF0E2, VENOM = 0x62D06A;

    public static class State extends EntityRenderState {
        int kind, life, seed;
        float radius, age;
    }

    public BoneHazardRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(BoneHazardEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(BoneHazardEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.kind = e.kind();
        s.life = e.life();
        s.radius = e.radius();
        s.age = e.tickCount + partial;
        s.seed = e.getId();
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.kind == BoneHazardEntity.HOWL) howl(s, ps, out);
        else if (s.kind == BoneHazardEntity.ARROW_RAIN) rain(s, ps, out);
        else if (s.kind == BoneHazardEntity.VENOM_POOL) pool(s, ps, out);
        else if (s.kind == BoneHazardEntity.SANDSTORM) storm(s, ps, out);
        else if (s.kind == BoneHazardEntity.CURSE) curse(s, ps, out);
        else if (s.kind == BoneHazardEntity.RITUAL) ritual(s, ps, out);
        else if (s.kind == BoneHazardEntity.QUICKSAND) quicksand(s, ps, out);
        else if (s.kind == BoneHazardEntity.SPIKE) spike(s, ps, out, camera);
        else if (s.kind == BoneHazardEntity.SUNRAY) sunray(s, ps, out);
        super.submit(s, ps, out, camera);
    }

    private void rain(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, r = s.radius, d = BoneHazardEntity.RAIN_DELAY;
        float fade = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        if (t < BoneHazardEntity.RAIN_HIT + 2) {              // cible annoncee
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            float pulse = 0.75F + 0.25F * Mth.sin(t * (0.4F + k * 0.8F));
            out.submitCustomGeometry(ps, FxDraw.translucent(TARGET), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (1.25F - 0.25F * FxDraw.ease(k)), t * 0.06F, FxDraw.colA(0xFFFFFF, Math.min(1.0F, 0.3F + k) * pulse)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.1F, 0, FxDraw.col(SOUL, 0.15F + 0.35F * k)));
        }
        if (t < d) return;
        net.minecraft.util.RandomSource rnd = net.minecraft.util.RandomSource.create(s.seed * 31L);
        out.submitCustomGeometry(ps, FxDraw.translucent(ARROW), (p, b) -> {
            for (int i = 0; i < 14; i++) {
                float a = rnd.nextFloat() * Mth.TWO_PI, k = (float) Math.sqrt(rnd.nextFloat()) * r;
                float delay = rnd.nextFloat() * BoneHazardEntity.RAIN_FALL;
                float fall = Mth.clamp((t - d - delay) / 3.0F, 0.0F, 1.0F);
                if (t - d - delay < 0) continue;
                float x = Mth.cos(a) * k, z = Mth.sin(a) * k, lean = (rnd.nextFloat() - 0.5F) * 0.3F;
                float y = 7.0F * (1.0F - fall) + 0.35F;            // tombe puis reste plantee (pointe dans le sol)
                Vector3f dir = new Vector3f(lean, -1.0F, lean * 0.5F).normalize();
                Vector3f tip = new Vector3f(x, y - 0.35F, z), tail = new Vector3f(dir).mul(-0.9F).add(tip);
                Vector3f s1 = new Vector3f(dir).cross(new Vector3f(1, 0, 0)).normalize().mul(0.12F), s2 = new Vector3f(dir).cross(s1).normalize().mul(0.12F);
                BoneShotRenderer.arrow(b, p, tip, tail, s1, s2, FxDraw.colA(0xFFFFFF, fade));
            }
        });
    }

    /** Flaque de venin : s'etale d'un coup (eclaboussure), ondule lentement, palpite au rythme des pulsations, seche a la fin. */
    private void pool(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 4.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F);
        float r = s.radius * (0.3F + 0.7F * grow) * (0.85F + 0.15F * fade);
        float pulse = 0.5F + 0.5F * Mth.cos((t % BoneHazardEntity.POOL_PULSE - 5) / BoneHazardEntity.POOL_PULSE * Mth.TWO_PI);
        float rot = (s.seed % 7) * 0.9F + t * 0.004F;
        out.submitCustomGeometry(ps, FxDraw.translucent(POOL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r, rot, FxDraw.colA(0xFFFFFF, 0.8F * fade));
            FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.7F + 0.04F * Mth.sin(t * 0.2F)), -rot * 1.3F + 1.0F, FxDraw.colA(0xFFFFFF, 0.35F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.15F, 0, FxDraw.col(VENOM, (0.18F + 0.22F * pulse) * fade)));
    }

    /** Tempete de sable : spirale au sol qui tourne vite, deux parois de sable en rotation inverse, lueur au pied. */
    private void storm(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / BoneHazardEntity.STORM_GROW, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        float r = s.radius * grow, a = grow * fade;
        if (a <= 0.01F) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIRAL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.05F, -t * 0.25F, FxDraw.colA(0xFFFFFF, 0.85F * a));
            FxDraw.ground(b, p, 0, 0.05F, 0, r * 0.6F, -t * 0.4F + 1.3F, FxDraw.colA(0xFFFFFF, 0.6F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.translucent(WALL), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.85F, 2.6F * grow, 24, t * 0.09F, FxDraw.colA(0xFFF0D8, 0.75F * a));
            FxDraw.cylinder(b, p, 0, 0.4F, 0, r * 0.55F, 3.6F * grow, 20, -t * 0.13F + 0.5F, FxDraw.colA(0xFFE8C8, 0.6F * a));
            FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 1.0F, 1.2F * grow, 28, t * 0.06F + 0.25F, FxDraw.colA(0xFFFFFF, 0.5F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.2F, 0, FxDraw.col(0xD6A76A, 0.25F * a)));
    }

    /** Nuage maudit : volutes sombres qui tournent lentement en sens contraires, lueur violacee qui palpite. */
    private void curse(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 14.0F, 0.0F, 1.0F), r = s.radius * (0.4F + 0.6F * grow);
        out.submitCustomGeometry(ps, FxDraw.translucent(CLOUD), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, r, t * 0.02F, FxDraw.colA(0xFFFFFF, 0.85F * fade));
            FxDraw.ground(b, p, 0, 0.3F, 0, r * 0.85F, -t * 0.03F + 2.0F, FxDraw.colA(0xFFFFFF, 0.45F * fade));
            FxDraw.ground(b, p, 0, 0.6F, 0, r * 0.6F, t * 0.04F + 4.0F, FxDraw.colA(0xFFFFFF, 0.25F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.1F, 0, FxDraw.col(0x6A4C8C, (0.25F + 0.1F * Mth.sin(t * 0.3F)) * fade)));
    }

    /** Cercle du rituel : glyphes d'ame qui s'allument en tournant, anneau interieur a contresens, mur d'ame qui jaillit au
     *  paroxysme puis tout s'eteint. */
    private void ritual(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 10.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F), r = s.radius * grow;
        float flare = Mth.clamp(1.0F - Math.abs(t - BoneHazardEntity.RITUAL_FLARE) / 6.0F, 0.0F, 1.0F);
        float a = (0.55F + 0.45F * flare) * fade;
        out.submitCustomGeometry(ps, FxDraw.additive(GLYPHS), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.04F, 0, r, t * 0.03F, FxDraw.col(0xFFFFFF, a));
            FxDraw.ground(b, p, 0, 0.05F, 0, r * 0.55F, -t * 0.06F, FxDraw.col(SOUL, 0.7F * a));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.15F, 0, FxDraw.col(SOUL, (0.2F + 0.5F * flare) * fade)));
        if (flare > 0.01F)
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                    FxDraw.cylinder(b, p, 0, 0.0F, 0, r * 0.97F, 2.2F * flare, 32, t * 0.08F, FxDraw.col(PALE, 0.7F * flare * fade)));
    }

    private void howl(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, front = BoneHazardEntity.howlFront(t, s.radius);
        float k = Mth.clamp(t / BoneHazardEntity.HOWL_TICKS, 0.0F, 1.0F);
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F) * (1.0F - 0.55F * k);
        if (fade <= 0.01F) return;
        float echo = BoneHazardEntity.howlFront(Math.max(0, t - 4), s.radius);
        out.submitCustomGeometry(ps, FxDraw.additive(HOWL), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.05F, 0, front, t * 0.04F, FxDraw.col(0xFFFFFF, fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, echo, -t * 0.03F, FxDraw.col(SOUL, 0.45F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, front * 1.05F, 0, FxDraw.col(SOUL, 0.35F * fade * (1.0F - k))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0.0F, 0, front * 0.92F, 0.9F * (1.0F - 0.5F * k), 28, t * 0.05F, FxDraw.col(PALE, 0.5F * fade)));
    }

    /** Sables mouvants : spirale de sable qui tourne et s'enfonce, deuxieme couche plus lente, ombre au centre. */
    private void quicksand(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, grow = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
        float fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F), r = s.radius * grow;
        if (r <= 0.01F) return;
        out.submitCustomGeometry(ps, FxDraw.translucent(QUICK), (p, b) -> {
            FxDraw.ground(b, p, 0, 0.03F, 0, r, -t * 0.08F, FxDraw.colA(0xFFFFFF, 0.9F * fade));
            FxDraw.ground(b, p, 0, 0.04F, 0, r * 0.65F, -t * 0.14F + 1.0F, FxDraw.colA(0xFFFFFF, 0.55F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.1F, 0, FxDraw.col(0xD6A76A, 0.18F * fade)));
    }

    /** Pic d'os : fissure lumineuse au sol pendant l'annonce, puis le pic (deux quads croises) jaillit, tremble et se retire. */
    private void spike(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        float t = s.age, d = BoneHazardEntity.SPIKE_DELAY, r = s.radius;
        if (t < d + 4) {
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.MARK), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (0.6F + 0.5F * k), s.seed * 0.7F, FxDraw.col(SOUL, 0.3F + 0.6F * k)));
        }
        if (t < d) return;
        float rise = FxDraw.ease(Mth.clamp((t - d) / 3.0F, 0.0F, 1.0F)), sink = Mth.clamp((s.life - t) / 8.0F, 0.0F, 1.0F);
        float h = 2.2F * rise * (0.2F + 0.8F * sink), w = 0.55F * r;
        if (h <= 0.02F) return;
        float lean = ((s.seed * 37) % 20 - 10) * 0.012F, rot = (s.seed % 9) * 0.4F;
        out.submitCustomGeometry(ps, FxDraw.translucent(SPIKE), (p, b) -> {
            for (int i = 0; i < 2; i++) {
                float a = rot + i * Mth.HALF_PI, cx = Mth.cos(a) * w, cz = Mth.sin(a) * w;
                Vector3f top0 = new Vector3f(-cx + lean, h, -cz), top1 = new Vector3f(cx + lean, h, cz);
                FxDraw.quad(b, p, new Vector3f(-cx, -0.1F, -cz), new Vector3f(cx, -0.1F, cz), top1, top0, 0, 0, 1, 1, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, r * 1.2F, 0, FxDraw.col(SOUL, 0.35F * sink)));
    }

    /** Rayon du jugement : cercle d'ame qui se resserre et s'avive, puis colonne de lumiere qui tombe du ciel et s'elargit. */
    private void sunray(State s, PoseStack ps, SubmitNodeCollector out) {
        float t = s.age, d = BoneHazardEntity.SUN_DELAY, r = s.radius;
        float fade = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        if (t < d + 2) {
            float k = Mth.clamp(t / d, 0.0F, 1.0F);
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.RUNES), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.04F, 0, r * (1.3F - 0.3F * k), t * 0.05F, FxDraw.col(SOUL, 0.35F + 0.55F * k)));
            out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.2F, 0, FxDraw.col(PALE, 0.15F + 0.35F * k)));
            if (t > d - 6) {                                         // le rayon descend
                float k2 = (t - (d - 6)) / 6.0F, top = 18.0F, bottom = top * (1.0F - k2);
                out.submitCustomGeometry(ps, FxDraw.additive(RAY), (p, b) ->
                        FxDraw.cylinder(b, p, 0, bottom, 0, r * 0.35F, top - bottom, 12, t * 0.2F, FxDraw.col(0xFFFFFF, 0.8F)));
            }
            return;
        }
        float k = Mth.clamp((t - d) / 4.0F, 0.0F, 1.0F), w = r * (0.25F + 0.35F * FxDraw.ease(k)) * (0.3F + 0.7F * fade);
        out.submitCustomGeometry(ps, FxDraw.additive(RAY), (p, b) -> {
            FxDraw.cylinder(b, p, 0, 0, 0, w, 18.0F, 16, t * 0.25F, FxDraw.col(0xFFFFFF, 0.6F * fade));
            FxDraw.cylinder(b, p, 0, 0, 0, w * 0.5F, 18.0F, 12, -t * 0.35F, FxDraw.col(PALE, 0.8F * fade));
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.WAVE), (p, b) ->
                FxDraw.cylinder(b, p, 0, 0, 0, r * (0.8F + 0.6F * k), 1.0F * (1.0F - k * 0.5F), 24, t * 0.1F, FxDraw.col(PALE, 0.7F * fade * (1.0F - k * 0.6F))));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, r * 1.5F, 0, FxDraw.col(SOUL, 0.6F * fade)));
    }
}
