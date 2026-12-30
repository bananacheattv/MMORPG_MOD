package com.mmorpg.client.model.donjon;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules teintees des boss de donjon (textures/particle/donjon/, en gris : la couleur vient de l'option). */
public final class DungeonParticles {
    private DungeonParticles() {
    }

    private static void tint(SingleQuadParticle p, ColorParticleOption o, float jitter, RandomSource r) {
        float k = 1.0F - jitter + r.nextFloat() * jitter;
        p.setColor(o.getRed() * k, o.getGreen() * k, o.getBlue() * k);
    }

    /** Eclat : saute, tournoie, rebondit au sol et s'immobilise avant de disparaitre. */
    public static final class Shard extends SingleQuadParticle {
        private float spin;

        Shard(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites, ColorParticleOption o) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa + (this.random.nextFloat() - 0.5F) * 0.12F;
            this.yd = ya + 0.1 + this.random.nextFloat() * 0.12F;
            this.zd = za + (this.random.nextFloat() - 0.5F) * 0.12F;
            this.gravity = 0.9F;
            this.friction = 0.97F;
            this.lifetime = 30 + this.random.nextInt(24);
            this.quadSize = 0.06F + this.random.nextFloat() * 0.08F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.8F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            tint(this, o, 0.25F, this.random);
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

    /** Lueur : monte en ondulant, se resserre (4 images) et s'eteint ; toujours lumineuse. */
    public static final class Glint extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        Glint(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites, ColorParticleOption o) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya + 0.005;
            this.zd = za;
            this.gravity = -0.002F;
            this.friction = 0.92F;
            this.hasPhysics = false;
            this.lifetime = 18 + this.random.nextInt(16);
            this.size0 = this.quadSize = 0.06F + this.random.nextFloat() * 0.07F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            tint(this, o, 0.15F, this.random);
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.3F + phase) * 0.002;
            this.zd += Mth.cos(this.age * 0.27F + phase) * 0.002;
            this.setSpriteFromAge(sprites);
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (t < 0.12F ? 0.5F + t * 4.0F : 1.0F - 0.3F * t);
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

    /** Poussiere : jaillit, s'etale en grossissant, retombe et se dissipe ; eclairee par le monde. */
    public static final class Dust extends SingleQuadParticle {
        private final float size0;

        Dust(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites, ColorParticleOption o) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.04F;
            this.friction = 0.86F;
            this.lifetime = 22 + this.random.nextInt(18);
            this.size0 = this.quadSize = 0.12F + this.random.nextFloat() * 0.12F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
            tint(this, o, 0.2F, this.random);
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F + 1.4F * t);
            this.alpha = (t > 0.45F ? (1.0F - t) / 0.55F : 1.0F) * 0.85F;
            this.oRoll = this.roll;
            this.roll += 0.02F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    /** Etincelle en croix : scintille sur place (4 images, taille qui pulse), derive lentement ; toujours lumineuse. */
    public static final class Spark extends SingleQuadParticle {
        private final SpriteSet sprites;
        private final float size0, phase;

        Spark(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites, ColorParticleOption o) {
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
            tint(this, o, 0.1F, this.random);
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

    public record ShardProvider(SpriteSet sprites) implements ParticleProvider<ColorParticleOption> {
        @Override
        public Particle createParticle(ColorParticleOption o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Shard(l, x, y, z, xa, ya, za, sprites, o);
        }
    }

    public record GlintProvider(SpriteSet sprites) implements ParticleProvider<ColorParticleOption> {
        @Override
        public Particle createParticle(ColorParticleOption o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Glint(l, x, y, z, xa, ya, za, sprites, o);
        }
    }

    public record DustProvider(SpriteSet sprites) implements ParticleProvider<ColorParticleOption> {
        @Override
        public Particle createParticle(ColorParticleOption o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Dust(l, x, y, z, xa, ya, za, sprites, o);
        }
    }

    public record SparkProvider(SpriteSet sprites) implements ParticleProvider<ColorParticleOption> {
        @Override
        public Particle createParticle(ColorParticleOption o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Spark(l, x, y, z, xa, ya, za, sprites, o);
        }
    }
}
