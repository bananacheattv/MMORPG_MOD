package com.mmorpg.client.model.glace;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille des glaces (textures/particle/glace/). */
public final class GlaceParticles {
    private GlaceParticles() {
    }

    /** Flocon : tombe lentement en se balancant et en tournant, se pose et fond. */
    public static final class Flake extends SingleQuadParticle {
        private final float phase, spin;

        Flake(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya - 0.01;
            this.zd = za;
            this.gravity = 0.012F;
            this.friction = 0.9F;
            this.lifetime = 40 + this.random.nextInt(30);
            this.quadSize = 0.05F + this.random.nextFloat() * 0.05F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.15F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.15F + phase) * 0.002;
            this.zd += Mth.cos(this.age * 0.13F + phase) * 0.002;
            this.oRoll = this.roll;
            if (!this.onGround) this.roll += spin;
            float t = (float) this.age / this.lifetime;
            this.alpha = t > 0.8F ? (1.0F - t) / 0.2F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.pack(14, 15);
        }
    }

    /** Bouffee de neige poudreuse : jaillit, s'etale en grossissant, retombe doucement et se dissipe. */
    public static final class SnowPuff extends SingleQuadParticle {
        private final float size0;

        SnowPuff(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.03F;
            this.friction = 0.86F;
            this.lifetime = 20 + this.random.nextInt(16);
            this.size0 = this.quadSize = 0.12F + this.random.nextFloat() * 0.12F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            float tint = 0.92F + this.random.nextFloat() * 0.08F;
            this.setColor(tint * 0.97F, tint * 0.99F, tint);
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 1.4F * t);
            this.alpha = t > 0.4F ? (1.0F - t) / 0.6F : 1.0F;
            this.oRoll = this.roll;
            this.roll += 0.02F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    /** Eclat de glace : saute, tournoie, rebondit au sol, s'immobilise et fond. */
    public static final class IceShard extends SingleQuadParticle {
        private float spin;

        IceShard(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa + (this.random.nextFloat() - 0.5F) * 0.14F;
            this.yd = ya + 0.12 + this.random.nextFloat() * 0.14F;
            this.zd = za + (this.random.nextFloat() - 0.5F) * 0.14F;
            this.gravity = 0.9F;
            this.friction = 0.97F;
            this.lifetime = 26 + this.random.nextInt(20);
            this.quadSize = 0.06F + this.random.nextFloat() * 0.07F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.9F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.oRoll = this.roll;
            if (this.onGround) {
                this.xd *= 0.5;
                this.zd *= 0.5;
                this.spin *= 0.4F;
            }
            this.roll += spin;
            float t = (float) this.age / this.lifetime;
            this.alpha = t > 0.75F ? (1.0F - t) / 0.25F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.pack(13, 15);
        }
    }

    /** Paillette de givre : etoile lumineuse qui scintille (4 images de l'eclat au point) en derivant, toujours lumineuse. */
    public static final class FrostSpark extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        FrostSpark(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.0F;
            this.friction = 0.9F;
            this.hasPhysics = false;
            this.lifetime = 12 + this.random.nextInt(12);
            this.size0 = this.quadSize = 0.06F + this.random.nextFloat() * 0.07F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (0.75F + 0.35F * Mth.sin(this.age * 1.3F + phase)) * (1.0F - 0.4F * t);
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

    /** Souffle glace : volute de brume froide qui part, ralentit, se dilate et s'efface en montant. */
    public static final class FrostBreath extends SingleQuadParticle {
        private final float size0;

        FrostBreath(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = -0.01F;
            this.friction = 0.88F;
            this.hasPhysics = false;
            this.lifetime = 16 + this.random.nextInt(10);
            this.size0 = this.quadSize = 0.08F + this.random.nextFloat() * 0.06F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 3.0F * t);
            this.alpha = 0.7F * (1.0F - t);
            this.oRoll = this.roll;
            this.roll += 0.03F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.pack(12, 15);
        }
    }

    public record FlakeProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Flake(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SnowPuffProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new SnowPuff(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record IceShardProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new IceShard(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record FrostSparkProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new FrostSpark(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record FrostBreathProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new FrostBreath(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
