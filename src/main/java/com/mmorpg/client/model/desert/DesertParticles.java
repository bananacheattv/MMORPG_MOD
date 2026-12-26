package com.mmorpg.client.model.desert;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille des squelettes du desert (textures/particle/desert/). */
public final class DesertParticles {
    private DesertParticles() {
    }

    /** Flammeche d'ame : monte en ondulant, se consume (4 images de la langue de feu a la braise), toujours lumineuse. */
    public static final class SoulWisp extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        SoulWisp(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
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

    /** Bouffee de sable : jaillit, s'etale en grossissant, retombe et se dissipe ; eclairee par le monde. */
    public static final class SandPuff extends SingleQuadParticle {
        private final float size0;

        SandPuff(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.06F;
            this.friction = 0.86F;
            this.lifetime = 18 + this.random.nextInt(16);
            this.size0 = this.quadSize = 0.1F + this.random.nextFloat() * 0.1F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            float tint = 0.9F + this.random.nextFloat() * 0.1F;
            this.setColor(tint, tint * (0.95F + this.random.nextFloat() * 0.05F), tint * 0.92F);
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

    /** Eclat d'os : saute, tournoie, rebondit au sol et s'immobilise avant de disparaitre. */
    public static final class BoneChip extends SingleQuadParticle {
        private float spin;

        BoneChip(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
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

    /** Goutte de venin : tombe, s'ecrase au sol (s'aplatit et s'efface), legerement lumineuse. */
    public static final class VenomDrop extends SingleQuadParticle {
        private int splat = -1;
        private final float size0;

        VenomDrop(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.7F;
            this.friction = 0.96F;
            this.lifetime = 24 + this.random.nextInt(16);
            this.size0 = this.quadSize = 0.05F + this.random.nextFloat() * 0.05F;
        }

        @Override
        public void tick() {
            super.tick();
            if (this.onGround && splat < 0) {
                splat = this.age;
                this.lifetime = Math.min(this.lifetime, this.age + 8);
            }
            if (splat >= 0) {
                float k = (this.age - splat) / 8.0F;
                this.quadSize = size0 * (1.0F + k);
                this.alpha = 1.0F - k;
                this.xd = this.zd = 0;
            }
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.pack(12, 12);
        }
    }

    /** Bulle de venin : nait a la surface, gonfle (images 0 a 2), eclate (image 3). */
    public static final class VenomBubble extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0;

        VenomBubble(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.0F;
            this.friction = 0.8F;
            this.hasPhysics = false;
            this.lifetime = 10 + this.random.nextInt(10);
            this.size0 = this.quadSize = 0.06F + this.random.nextFloat() * 0.07F;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (0.5F + 0.7F * t);
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }

        @Override
        public int getLightCoords(float a) {
            return LightCoordsUtil.pack(13, 13);
        }
    }

    /** Poussiere maudite : derive lentement en montant, se dilate et s'effiloche (4 images). */
    public static final class CurseDust extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0;

        CurseDust(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya + 0.01;
            this.zd = za;
            this.gravity = -0.003F;
            this.friction = 0.9F;
            this.hasPhysics = false;
            this.lifetime = 22 + this.random.nextInt(18);
            this.size0 = this.quadSize = 0.12F + this.random.nextFloat() * 0.12F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 1.3F * t);
            this.alpha = t > 0.6F ? (1.0F - t) / 0.4F : 1.0F;
            this.oRoll = this.roll;
            this.roll += 0.03F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    public record CurseDustProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new CurseDust(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record VenomDropProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new VenomDrop(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record VenomBubbleProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new VenomBubble(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SoulWispProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new SoulWisp(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SandPuffProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new SandPuff(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record BoneChipProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new BoneChip(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
