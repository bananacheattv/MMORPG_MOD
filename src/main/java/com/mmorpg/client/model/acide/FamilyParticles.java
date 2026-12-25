package com.mmorpg.client.model.acide;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille du Pallastre (textures/particle/acide/), toujours lumineuses. */
public final class FamilyParticles {
    private FamilyParticles() {
    }

    /** Spore duveteuse : derive lentement en ondulant, scintille, s'eteint. */
    public static final class Spore extends SingleQuadParticle {
        private final float size0, phase;

        Spore(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = -0.002F;
            this.friction = 0.9F;
            this.hasPhysics = false;
            this.lifetime = 30 + this.random.nextInt(30);
            this.size0 = this.quadSize = 0.05F + this.random.nextFloat() * 0.07F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.2F + phase) * 0.002;
            this.zd += Mth.cos(this.age * 0.17F + phase) * 0.002;
            this.oRoll = this.roll;
            this.roll += 0.04F;
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (t < 0.15F ? t / 0.15F : 1.0F);
            this.alpha = (t > 0.7F ? (1.0F - t) / 0.3F : 1.0F) * (0.75F + 0.25F * Mth.sin(this.age * 0.6F + phase));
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

    /** Ecaille d'aile : suit sa vitesse puis virevolte en tombant doucement, scintille en tournant. */
    public static final class Scale extends SingleQuadParticle {
        private final float spin, phase;

        Scale(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya;
            this.zd = za;
            this.gravity = 0.04F;
            this.friction = 0.88F;
            this.lifetime = 24 + this.random.nextInt(24);
            this.quadSize = 0.04F + this.random.nextFloat() * 0.05F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.5F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.35F + phase) * 0.004;
            this.oRoll = this.roll;
            this.roll += spin;
            float t = (float) this.age / this.lifetime;
            this.alpha = (t > 0.7F ? (1.0F - t) / 0.3F : 1.0F) * (0.6F + 0.4F * Math.abs(Mth.sin(this.age * 0.5F + phase)));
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

    public record ScaleProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Scale(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record SporeProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Spore(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
