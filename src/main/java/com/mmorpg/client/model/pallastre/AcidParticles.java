package com.mmorpg.client.model.pallastre;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.RandomSource;

/** Particules texturees de l'acide du Pallastre (textures pixel art dans textures/particle/acide/), toujours lumineuses. */
public final class AcidParticles {
    private AcidParticles() {
    }

    private abstract static class Glowing extends SingleQuadParticle {
        protected final SpriteSet sprites;

        Glowing(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.first());
            this.sprites = sprites;
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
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

    /** Goutte : tombe avec la gravite, s'arrete au sol, retrecit. */
    public static final class Drop extends Glowing {
        Drop(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites);
            this.gravity = 0.9F;
            this.friction = 0.98F;
            this.lifetime = 14 + this.random.nextInt(14);
            this.quadSize = 0.06F + this.random.nextFloat() * 0.07F;
            this.setSprite(sprites.get(this.random));
        }

        @Override
        public void tick() {
            super.tick();
            if (this.onGround) {
                this.xd *= 0.5;
                this.zd *= 0.5;
                this.quadSize *= 0.85F;
            }
            if (this.age > this.lifetime * 0.7F) this.alpha = 1.0F - (this.age - this.lifetime * 0.7F) / (this.lifetime * 0.3F);
        }
    }

    /** Bulle de flaque : apparait, grossit puis eclate (images dans l'ordre). */
    public static final class Bubble extends Glowing {
        Bubble(ClientLevel level, double x, double y, double z, SpriteSet sprites) {
            super(level, x, y, z, 0, 0, 0, sprites);
            this.gravity = 0;
            this.hasPhysics = false;
            this.lifetime = 12 + this.random.nextInt(12);
            this.quadSize = 0.08F + this.random.nextFloat() * 0.12F;
            this.yd = 0.002;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(this.sprites);
        }
    }

    /** Lueur : suit sa vitesse sans gravite, s'eteint en retrecissant. */
    public static final class Glow extends Glowing {
        private final float size0;

        Glow(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites);
            this.gravity = 0;
            this.friction = 0.92F;
            this.hasPhysics = false;
            this.lifetime = 8 + this.random.nextInt(8);
            this.size0 = this.quadSize = 0.05F + this.random.nextFloat() * 0.06F;
            this.setSprite(sprites.get(this.random));
        }

        @Override
        public void tick() {
            super.tick();
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F - t * 0.7F);
            this.alpha = 1.0F - t * t;
        }
    }

    /** Gerbe d'impact : animation complete en 8 images, grande, sans mouvement. */
    public static final class Splash extends Glowing {
        Splash(ClientLevel level, double x, double y, double z, SpriteSet sprites) {
            super(level, x, y, z, 0, 0, 0, sprites);
            this.gravity = 0;
            this.hasPhysics = false;
            this.lifetime = 9;
            this.quadSize = 0.55F + this.random.nextFloat() * 0.2F;
            this.setSpriteFromAge(sprites);
        }

        @Override
        public void tick() {
            super.tick();
            this.setSpriteFromAge(this.sprites);
        }
    }

    public record DropProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Drop(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record BubbleProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Bubble(l, x, y, z, sprites);
        }
    }

    public record GlowProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Glow(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SplashProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Splash(l, x, y, z, sprites);
        }
    }
}
