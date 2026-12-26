package com.mmorpg.client.model.end;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille de l'End (textures/particle/end/). */
public final class EndParticles {
    private EndParticles() {
    }

    /** Flammeche de neant : monte en ondulant, se consume (4 images), toujours lumineuse. */
    public static final class VoidWisp extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        VoidWisp(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya + 0.01;
            this.zd = za;
            this.gravity = -0.004F;
            this.friction = 0.92F;
            this.hasPhysics = false;
            this.lifetime = 16 + this.random.nextInt(14);
            this.size0 = this.quadSize = 0.08F + this.random.nextFloat() * 0.08F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.35F + phase) * 0.003;
            this.zd += Mth.cos(this.age * 0.3F + phase) * 0.003;
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (t < 0.1F ? 0.5F + t * 5.0F : 1.0F - 0.35F * t);
            this.alpha = t > 0.75F ? (1.0F - t) / 0.25F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.FULL_BRIGHT;
        }
    }

    /** Grosse flamme de neant (souffle, boule) : file, enfle en roulant, passe du blanc au violet sombre (4 images) et se dissipe. */
    public static final class VoidFlame extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, spin;

        VoidFlame(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = -0.01F;
            this.friction = 0.9F;
            this.hasPhysics = true;
            this.lifetime = 10 + this.random.nextInt(7);
            this.size0 = this.quadSize = 0.08F + this.random.nextFloat() * 0.07F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.3F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 2.6F * t);
            this.alpha = t > 0.55F ? (1.0F - t) / 0.45F : 1.0F;
            this.oRoll = this.roll;
            this.roll += spin;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.FULL_BRIGHT;
        }
    }

    /** Etincelle d'etoile : croix lumineuse qui scintille sur place (4 images, taille qui pulse), deriver lentement. */
    public static final class StarSpark extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        StarSpark(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.0F;
            this.friction = 0.85F;
            this.hasPhysics = false;
            this.lifetime = 10 + this.random.nextInt(14);
            this.size0 = this.quadSize = 0.05F + this.random.nextFloat() * 0.06F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            this.quadSize = size0 * (0.7F + 0.5F * Math.abs(Mth.sin(this.age * 0.9F + phase)));
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.FULL_BRIGHT;
        }
    }

    /** Poussiere de pierre de l'End : jaillit, s'etale en grossissant, retombe et se dissipe ; eclairee par le monde. */
    public static final class EndDust extends SingleQuadParticle {
        private final float size0;

        EndDust(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.05F;
            this.friction = 0.86F;
            this.lifetime = 18 + this.random.nextInt(16);
            this.size0 = this.quadSize = 0.1F + this.random.nextFloat() * 0.1F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            float tint = 0.9F + this.random.nextFloat() * 0.1F;
            this.setColor(tint, tint, tint * (0.92F + this.random.nextFloat() * 0.08F));
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 1.2F * t);
            this.alpha = t > 0.5F ? (1.0F - t) / 0.5F : 1.0F;
            this.oRoll = this.roll;
            this.roll += 0.02F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    /** Eclat d'obsidienne : saute, tournoie, rebondit au sol et s'immobilise avant de disparaitre. */
    public static final class ObsidianChip extends SingleQuadParticle {
        private float spin;

        ObsidianChip(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa + (this.random.nextFloat() - 0.5F) * 0.12F;
            this.yd = ya + 0.12 + this.random.nextFloat() * 0.12F;
            this.zd = za + (this.random.nextFloat() - 0.5F) * 0.12F;
            this.gravity = 0.9F;
            this.friction = 0.97F;
            this.lifetime = 30 + this.random.nextInt(20);
            this.quadSize = 0.06F + this.random.nextFloat() * 0.06F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.8F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.oRoll = this.roll;
            if (this.onGround) {
                this.xd *= 0.6;
                this.zd *= 0.6;
                this.spin *= 0.5F;
            }
            this.roll += spin;
            float t = (float) this.age / this.lifetime;
            this.alpha = t > 0.8F ? (1.0F - t) / 0.2F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    public record VoidWispProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new VoidWisp(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record VoidFlameProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new VoidFlame(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record StarSparkProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new StarSpark(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record EndDustProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new EndDust(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record ObsidianChipProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new ObsidianChip(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
