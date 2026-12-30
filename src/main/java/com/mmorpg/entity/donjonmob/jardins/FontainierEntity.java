package com.mmorpg.entity.donjonmob.jardins;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Fontainier : colosse de marbre des Jardins Suspendus, une fontaine que l'eau anime encore. Lent et lourd, il tient a
 * distance tout ce qui l'approche.
 * <ul>
 *   <li>Jet (1,4 s, frappe 0,6 s) : rejette la tete en arriere puis crache par son mascaron un jet d'eau sous pression
 *       (6 blocs) qui repousse loin et trempe (lenteur).</li>
 *   <li>Geysers (1,6 s, frappe 0,8 s) : abat ses poings de bronze dans le sol ; trois geysers crevent le sol l'un apres
 *       l'autre jusque sous la cible (cercles annonces) et projettent en l'air.</li>
 *   <li>Raz (1,8 s, frappe 0,9 s) : ouvre les bras vers le ciel puis les rabat : un anneau d'eau deferle de ses pieds
 *       (5,5 blocs), a sauter.</li>
 * </ul>
 */
public class FontainierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 1.05F;
    /** Aspects : jet d'eau, geyser, raz (anneau), eclaboussure des poings, flaque a la mort. */
    public static final int STYLE_JET = 340, STYLE_GEYSER = 341, STYLE_RAZ = 342, STYLE_POINGS = 343, STYLE_FLAQUE = 344;
    /** Jet : duree de la projection (ticks apres la frappe) et portee. */
    private static final int JET_TICKS = 8;
    private static final double JET_RANGE = 6.0, RAZ_R = 5.5;
    private int jetCooldown = 20, geyserCooldown = 40, razCooldown = 60;
    private final Set<UUID> soaked = new HashSet<>();

    public FontainierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fontainier", FontainierAnims.LENGTH_TICKS, FontainierAnims.STRIKE_TICKS);
        this.xpReward = 18;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (razCooldown <= 0 && d < 4.5) return FontainierAnims.RAZ;
        if (jetCooldown <= 0 && d < 5.5) return FontainierAnims.JET;
        if (geyserCooldown <= 0 && d > 2.5 && d < 11.0) return FontainierAnims.GEYSERS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FontainierAnims.RAZ -> razCooldown = 150 + random.nextInt(50);
            case FontainierAnims.GEYSERS -> geyserCooldown = 110 + random.nextInt(40);
            default -> jetCooldown = 60 + random.nextInt(30);
        }
        jetCooldown = Math.max(jetCooldown, 24);
        soaked.clear();
        sound(JardinsMobs.SND_FON_RUMBLE.get(), 1.4F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == FontainierAnims.JET) return beforeStrike ? 10.0F : 2.5F;                   // le jet balaie un peu
        return beforeStrike ? 8.0F : 0.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == FontainierAnims.JET && tick > s && tick <= s + JET_TICKS) spray(level, tick - s);
        if (anim == FontainierAnims.RAZ && tick == s - 4) sound(JardinsMobs.SND_FON_RUMBLE.get(), 1.4F, 1.15F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FontainierAnims.JET -> {
                sound(JardinsMobs.SND_FON_JET.get(), 1.8F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_JET, mouth(), (float) JET_RANGE, JET_TICKS + 4, 0, 0.0)
                        .facing(getYRot()));
                spray(level, 0);
            }
            case FontainierAnims.GEYSERS -> geysers(level, target);
            case FontainierAnims.RAZ -> {
                sound(JardinsMobs.SND_FON_WAVE.get(), 1.8F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RAZ, position(), (float) RAZ_R, 20, 14, 0.9)
                        .effects(0.35, 30));
                splashAt(level, position(), 1.6, 24);
            }
            default -> {
            }
        }
    }

    /** Bouche du mascaron (monde). */
    private Vec3 mouth() {
        return local(1.0F, 0.75, 2.3, 0.0);
    }

    /** Le jet d'eau : cone etroit devant lui ; chaque proie est touchee une fois, repoussee loin et trempee. */
    private void spray(ServerLevel level, int k) {
        Vec3 m = mouth();
        Vec3 f = forward(1.0F);
        for (int i = 0; i < 4; i++) {                                                        // gerbe le long du jet
            double u = 0.6 + random.nextDouble() * (JET_RANGE - 0.6);
            Vec3 at = m.add(f.scale(u)).add(0, -0.9 * u / JET_RANGE, 0);
            level.sendParticles(ParticleTypes.SPLASH, at.x, at.y, at.z, 3, 0.25, 0.15, 0.25, 0.1);
        }
        for (LivingEntity e : cone(level, JET_RANGE, 0.8)) {
            if (!soaked.add(e.getUUID()) || !hit(e, 0.8)) continue;
            knock(e, position(), 1.5, 0.35);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            splashAt(level, at, 0.4, 10);
            level.playSound(null, at.x, at.y, at.z, JardinsMobs.SND_FON_SPLASH.get(), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        }
    }

    /** Les poings s'abattent : eclaboussure devant lui, puis trois geysers en ligne jusque sous la cible. */
    private void geysers(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 fists = local(1.0F, 1.5, 0.0, 0.0);
        sound(JardinsMobs.SND_FON_FISTS.get(), 1.8F, 0.9F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_POINGS, fists, 1.6F, 14, 0, 0.0).facing(getYRot()));
        splashAt(level, fists, 0.9, 16);
        for (LivingEntity e : around(level, fists, 1.6, 1.5)) if (hit(e, 0.6)) knock(e, position(), 0.6, 0.2);
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(7));
        Vec3 d = aim.subtract(position()).multiply(1, 0, 1);
        double len = Math.max(2.5, d.length());
        Vec3 dir = d.lengthSqr() < 0.01 ? forward(1.0F) : d.normalize();
        for (int k = 0; k < 3; k++) {
            double u = k == 2 ? len : 2.2 + (len - 2.2) * k / 2.0;
            Vec3 at = position().add(dir.scale(u)).add(0, aim.y - getY(), 0);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_GEYSER, at, k == 2 ? 1.8F : 1.4F, 34, 12 + 7 * k, k == 2 ? 1.1 : 0.8)
                    .effects(0.9, 20));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        if (h.style() == STYLE_GEYSER) {
            level.playSound(null, c.x, c.y, c.z, JardinsMobs.SND_FON_GEYSER.get(), getSoundSource(), 1.7F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(ParticleTypes.SPLASH, c.x, c.y + 0.3, c.z, 30, 0.5, 1.2, 0.5, 0.3);
            level.sendParticles(p(DungeonBossRegistry.DUST, JardinsMobs.TERRE), c.x, c.y + 0.1, c.z, 10, 0.6, 0.05, 0.6, 0.05);
        } else if (h.style() == STYLE_RAZ) {
            double r = RAZ_R * index / 14.0;
            for (int i = 0; i < 10; i++) {
                double a = random.nextDouble() * Math.PI * 2;
                level.sendParticles(ParticleTypes.SPLASH, c.x + Math.cos(a) * r, c.y + 0.4, c.z + Math.sin(a) * r, 2, 0.1, 0.1, 0.1, 0.1);
            }
        }
    }

    private void splashAt(ServerLevel level, Vec3 at, double spread, int n) {
        level.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.2, at.z, n, spread, 0.2, spread, 0.15);
        level.sendParticles(p(DungeonBossRegistry.GLINT, JardinsMobs.EAU), at.x, at.y + 0.3, at.z, n / 3, spread, 0.2, spread, 0.03);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (jetCooldown > 0) jetCooldown--;
        if (geyserCooldown > 0) geyserCooldown--;
        if (razCooldown > 0) razCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(3) == 0) {                                                       // l'eau deborde de la vasque
            double side = random.nextBoolean() ? 1 : -1;
            Vec3 c = local(1.0F, -0.1 + random.nextDouble() * 0.3, 2.4, side * (0.56 + random.nextDouble() * 0.1));
            level().addParticle(ParticleTypes.FALLING_WATER, c.x, c.y, c.z, 0, 0, 0);
        }
        if (random.nextInt(8) == 0) {
            Vec3 c = local(1.0F, 0.45, 1.85, 0.0);                                            // coeur d'eau qui luit
            level().addParticle(p(DungeonBossRegistry.GLINT, JardinsMobs.EAU), c.x, c.y, c.z, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FLAQUE, position(), 2.0F, 60, 0, 0.0));
        double w = getBbWidth() * 0.7;
        level.sendParticles(ParticleTypes.SPLASH, getX(), getY() + 0.6, getZ(), 30, w, 0.5, w, 0.2);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0xE8E4DA), getX(), getY() + 0.5, getZ(), 16, w, 0.5, w, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? JardinsMobs.SND_FON_RUMBLE.get() : JardinsMobs.SND_FON_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 100;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return JardinsMobs.SND_FON_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return JardinsMobs.SND_FON_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(JardinsMobs.SND_FON_STEP.get(), 0.8F, 0.85F + random.nextFloat() * 0.15F);
        if (random.nextInt(3) == 0) playSound(JardinsMobs.SND_FON_TRICKLE.get(), 0.5F, 1.0F);
    }

    @Override
    protected double preferredRange() {
        return 3.2;
    }
}
