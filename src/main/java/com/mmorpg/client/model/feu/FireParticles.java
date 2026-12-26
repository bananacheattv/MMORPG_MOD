package com.mmorpg.client.model.feu;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille de feu (textures/particle/feu/). */
public final class FireParticles {
    private FireParticles() {
    }

    /** Braise : etincelle qui monte en tourbillonnant, rapetisse et s'eteint ; toujours lumineuse. */
    public static final class Ember extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        Ember(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya + 0.02;
            this.zd = za;
            this.gravity = -0.01F;
            this.friction = 0.94F;
            this.hasPhysics = false;
            this.lifetime = 18 + this.random.nextInt(22);
            this.size0 = this.quadSize = 0.035F + this.random.nextFloat() * 0.045F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.45F + phase) * 0.004;
            this.zd += Mth.cos(this.age * 0.4F + phase) * 0.004;
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F - 0.6F * t);
            this.alpha = t > 0.7F ? (1.0F - t) / 0.3F : 1.0F;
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

    /** Langue de flamme : monte vite en se tordant, passe de la flamme vive a la braise (4 images) ; lumineuse. */
    public static final class Flame extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0;

        Flame(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya + 0.015;
            this.zd = za;
            this.gravity = -0.006F;
            this.friction = 0.9F;
            this.hasPhysics = false;
            this.lifetime = 10 + this.random.nextInt(8);
            this.size0 = this.quadSize = 0.12F + this.random.nextFloat() * 0.12F;
            this.roll = this.oRoll = (this.random.nextFloat() - 0.5F) * 0.5F;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (t < 0.15F ? 0.6F + t * 2.6F : 1.0F - 0.5F * t);
            this.alpha = t > 0.6F ? (1.0F - t) / 0.4F : 1.0F;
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

    /** Fumee noire : monte, gonfle, tourne lentement et se dissipe ; eclairee par le monde. */
    public static final class Smoke extends SingleQuadParticle {
        private final float size0, spin;

        Smoke(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya + 0.01;
            this.zd = za;
            this.gravity = -0.004F;
            this.friction = 0.9F;
            this.hasPhysics = false;
            this.lifetime = 28 + this.random.nextInt(20);
            this.size0 = this.quadSize = 0.15F + this.random.nextFloat() * 0.12F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.06F;
            float g = 0.75F + this.random.nextFloat() * 0.25F;
            this.setColor(g, g, g);
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 1.8F * t);
            this.alpha = 0.85F * (t < 0.15F ? t / 0.15F : t > 0.5F ? (1.0F - t) / 0.5F : 1.0F);
            this.oRoll = this.roll;
            this.roll += spin;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    /** Flocon de cendre : retombe en voletant, se pose et s'efface. */
    public static final class Ash extends SingleQuadParticle {
        private final float phase;

        Ash(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa + (this.random.nextFloat() - 0.5F) * 0.04F;
            this.yd = ya + 0.03;
            this.zd = za + (this.random.nextFloat() - 0.5F) * 0.04F;
            this.gravity = 0.04F;
            this.friction = 0.9F;
            this.lifetime = 40 + this.random.nextInt(30);
            this.quadSize = 0.04F + this.random.nextFloat() * 0.04F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.25F + phase) * 0.003;
            this.oRoll = this.roll;
            if (!this.onGround) this.roll += 0.08F;
            float t = (float) this.age / this.lifetime;
            this.alpha = t > 0.75F ? (1.0F - t) / 0.25F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    public record EmberProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Ember(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record FlameProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Flame(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SmokeProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Smoke(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record AshProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Ash(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
