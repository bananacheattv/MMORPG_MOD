package com.mmorpg.client.model.gobelin;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;

/** Particules texturees de la famille des gobelins (textures/particle/gobelin/). */
public final class GoblinParticles {
    private GoblinParticles() {
    }

    /** Eclat de terre et de pierre : projete, tombe, rebondit une fois au sol, tourne sur lui-meme. */
    public static final class Debris extends SingleQuadParticle {
        private final float spin;
        private boolean bounced;

        Debris(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa + (this.random.nextFloat() - 0.5F) * 0.06F;
            this.yd = ya;
            this.zd = za + (this.random.nextFloat() - 0.5F) * 0.06F;
            this.gravity = 1.1F;
            this.friction = 0.96F;
            this.hasPhysics = true;
            this.lifetime = 30 + this.random.nextInt(25);
            this.quadSize = 0.06F + this.random.nextFloat() * 0.08F;
            this.spin = (this.random.nextFloat() - 0.5F) * 0.6F;
            this.roll = this.oRoll = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            double before = this.yd;
            super.tick();
            this.oRoll = this.roll;
            if (this.onGround) {
                if (!bounced && before < -0.08) {
                    bounced = true;
                    this.yd = -before * 0.35;
                    this.xd *= 0.5;
                    this.zd *= 0.5;
                } else {
                    this.xd *= 0.6;
                    this.zd *= 0.6;
                }
            } else {
                this.roll += spin;
            }
            float t = (float) this.age / this.lifetime;
            this.alpha = t > 0.8F ? (1.0F - t) / 0.2F : 1.0F;
        }

        @Override
        public SingleQuadParticle.Layer getLayer() {
            return SingleQuadParticle.Layer.TRANSLUCENT;
        }
    }

    /** Braise : monte en vacillant, rapetisse et s'eteint, toujours lumineuse. */
    public static final class Ember extends SingleQuadParticle {
        private final float size0, phase;

        Ember(ClientLevel level, double x, double y, double z, double xa, double ya, double za, SpriteSet sprites) {
            super(level, x, y, z, xa, ya, za, sprites.get(level.getRandom()));
            this.xd = xa;
            this.yd = ya + 0.01;
            this.zd = za;
            this.gravity = -0.012F;
            this.friction = 0.92F;
            this.hasPhysics = false;
            this.lifetime = 18 + this.random.nextInt(22);
            this.size0 = this.quadSize = 0.035F + this.random.nextFloat() * 0.045F;
            this.phase = this.random.nextFloat() * Mth.TWO_PI;
        }

        @Override
        public void tick() {
            super.tick();
            this.xd += Mth.sin(this.age * 0.45F + phase) * 0.003;
            this.zd += Mth.cos(this.age * 0.4F + phase) * 0.003;
            float t = (float) this.age / this.lifetime;
            this.quadSize = size0 * (1.0F - 0.6F * t);
            this.alpha = (t > 0.6F ? (1.0F - t) / 0.4F : 1.0F) * (0.7F + 0.3F * Mth.sin(this.age * 0.9F + phase));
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

    public record DebrisProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Debris(l, x, y, z, xa, ya, za, sprites);
        }
    }

    public record EmberProvider(SpriteSet sprites) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType o, ClientLevel l, double x, double y, double z, double xa, double ya, double za, RandomSource r) {
            return new Ember(l, x, y, z, xa, ya, za, sprites);
        }
    }
}
