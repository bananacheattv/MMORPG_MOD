package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.EnumSet;

/**
 * Serpyre : serpent de feu de la famille de feu. Garde ses distances (4 a 7 blocs), le cou dresse.
 * <ul>
 *   <li>Morsure (1,1 s) : arme le cou en S puis se detend (0,55 s) jusqu'a 4 blocs devant lui : morsure brulante.</li>
 *   <li>Souffle de flammes (1,8 s) : se dresse, capuchon ouvert, et crache un jet de flammes d'une seconde (cone de 6 blocs)
 *       en suivant lentement sa cible : brule tant qu'on reste dedans.</li>
 *   <li>Fouir (2,8 s) : plonge sous terre (insaisissable), le sol se fend sous la cible (alerte d'une seconde), puis il
 *       jaillit a cet endroit (2,1 s) dans une gerbe de feu qui projette en l'air.</li>
 * </ul>
 */
public class SerpyreEntity extends FlameCreature {
    public static final float RENDER_SCALE = 0.75F;
    private static final double K = RENDER_SCALE / 0.5;
    private static final int BURROW_HIDE = 18, BURROW_MARK = 20, BURROW_MOVE = 40;
    private int biteCooldown = 20, breathCooldown = 50, burrowCooldown = 120;
    private @Nullable Vec3 emerge;

    public SerpyreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "serpyre", SerpyreAnims.LENGTH_TICKS, SerpyreAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new StalkGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.7));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Gueule (monde), cou dresse. */
    public Vec3 mouth(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.68 * K)).add(0, 0.7 * K, 0);
    }

    /** Bout de la queue (monde). */
    public Vec3 tailTip(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(-2.2 * K)).add(0, 0.12 * K, 0);
    }

    /** Sous terre (fouir) : invisible et insaisissable. */
    public boolean burrowed() {
        int a = level().isClientSide() ? clientAttack() : attack;
        if (a != SerpyreAnims.FOUIR) return false;
        float t = level().isClientSide() ? animMillis(a) / 50.0F : attackTick;
        return t >= BURROW_HIDE && t < strikeTick(SerpyreAnims.FOUIR);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (burrowed() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        return super.hurtServer(level, source, amount);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case SerpyreAnims.SOUFFLE -> {
                breathCooldown = 130 + random.nextInt(50);
                playSound(FireFamilyRegistry.SND_SNAKE_HOOD.get(), 1.2F, 1.0F);
            }
            case SerpyreAnims.FOUIR -> {
                burrowCooldown = 240 + random.nextInt(80);
                emerge = null;
            }
            default -> {
                biteCooldown = 30 + random.nextInt(15);
                playSound(FireFamilyRegistry.SND_SNAKE_HISS.get(), 1.0F, 1.1F);
            }
        }
        biteCooldown = Math.max(biteCooldown, 16);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == SerpyreAnims.SOUFFLE) {
            int s = strikeTick(anim);
            if (tick > s && tick <= s + 20 && tick % 3 == 0) breath(level);
        } else if (anim == SerpyreAnims.FOUIR) {
            if (tick == 8) playSound(FireFamilyRegistry.SND_SNAKE_DIG.get(), 1.3F, 1.0F);
            if (tick == 14) level.sendParticles(FireFamilyRegistry.ASH.get(), getX(), getY() + 0.2, getZ(), 30, 0.6, 0.1, 0.6, 0.08);
            if (tick == BURROW_MARK) mark(level, target);
            if (tick == BURROW_MOVE && emerge != null) {
                snapTo(emerge.x, emerge.y, emerge.z, getYRot(), 0.0F);
                getNavigation().stop();
            }
        }
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == SerpyreAnims.SOUFFLE) return beforeStrike ? 8.0F : 2.5F;     // le jet suit lentement : on peut le contourner
        return attack == SerpyreAnims.FOUIR ? 0.0F : beforeStrike ? 10.0F : 2.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case SerpyreAnims.MORSURE -> bite(level);
            case SerpyreAnims.SOUFFLE -> playSound(FireFamilyRegistry.SND_SNAKE_BREATH.get(), 1.6F, 1.0F);
            case SerpyreAnims.FOUIR -> burst(level);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level) {
        Vec3 f = forward(1.0F);
        setDeltaMovement(getDeltaMovement().add(f.scale(0.35)));
        playSound(FireFamilyRegistry.SND_SNAKE_BITE.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        Vec3 m = mouth(1.0F).add(f.scale(1.6));
        level.sendParticles(FireFamilyRegistry.EMBER.get(), m.x, m.y, m.z, 8, 0.2, 0.2, 0.2, 0.1);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(4.5, 1.5, 4.5), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > 4.2 || d.length() < 1.0E-3 || d.normalize().dot(f) < 0.75) continue;
            RpgCombat.mobHit(this, e, 1.3);
            ignite(e, 2.5F);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 6, 0.2, 0.2, 0.2, 0.03);
        }
    }

    /** Jet de flammes : cone de 6 blocs et 22 degres devant la gueule. */
    private void breath(ServerLevel level) {
        Vec3 o = mouth(1.0F), f = forward(1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(6.5, 2.5, 6.5), e -> canHurt(this, e))) {
            Vec3 d = e.position().add(0, e.getBbHeight() * 0.5, 0).subtract(o);
            double l = d.length();
            if (l > 6.2 || l < 1.0E-3 || d.normalize().dot(f) < 0.93 - 0.1 * (1.0 - l / 6.2)) continue;
            RpgCombat.mobHit(this, e, 0.3);
            ignite(e, 3.0F);
        }
    }

    private void mark(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 at = t != null ? t.position() : position().add(forward(1.0F).scale(5));
        emerge = at;
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        h.setup(this, FireHazardEntity.EMERGE, 1.6F, FireHazardEntity.PILLAR_TICKS, 1.2);
        h.setPos(at.x, at.y + 0.02, at.z);
        level.addFreshEntity(h);
        level.playSound(null, at.x, at.y, at.z, FireFamilyRegistry.SND_SNAKE_RUMBLE.get(), net.minecraft.sounds.SoundSource.HOSTILE, 1.4F, 1.0F);
    }

    private void burst(ServerLevel level) {
        playSound(FireFamilyRegistry.SND_SNAKE_EMERGE.get(), 1.8F, 1.0F);
        level.sendParticles(FireFamilyRegistry.ASH.get(), getX(), getY() + 0.3, getZ(), 24, 0.8, 0.2, 0.8, 0.12);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), getX(), getY() + 0.5, getZ(), 24, 0.6, 0.6, 0.6, 0.2);
    }

    @Override
    protected void clientTick() {
        FireFamilyFx.serpyreTick(this);
    }

    @Override
    protected void clientDeathTick() {
        FireFamilyFx.serpyreDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_SNAKE_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_SNAKE_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_SNAKE_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (random.nextInt(3) == 0) playSound(FireFamilyRegistry.SND_SNAKE_SLITHER.get(), 0.4F, 0.9F + random.nextFloat() * 0.2F);
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (breathCooldown > 0) breathCooldown--;
        if (burrowCooldown > 0) burrowCooldown--;
        setInvisible(burrowed());
    }

    /** Se tient a 4-7 blocs : mord a portee, crache le feu de pres, fouit quand la cible s'eloigne ou le serre de trop pres. */
    private final class StalkGoal extends Goal {
        private int repath;

        StalkGoal() {
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean canUse() {
            LivingEntity t = getTarget();
            return t != null && t.isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
        }

        @Override
        public void tick() {
            LivingEntity t = getTarget();
            if (t == null || busy()) return;
            getLookControl().setLookAt(t, 30.0F, 30.0F);
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            if (--repath <= 0) {
                repath = 10;
                if (d > 6.0) getNavigation().moveTo(t, 1.0);
                else if (d < 2.5) {
                    Vec3 away = position().add(position().subtract(t.position()).multiply(1, 0, 1).normalize().scale(4));
                    getNavigation().moveTo(away.x, away.y, away.z, 1.1);
                } else getNavigation().stop();
            }
            if (!sees) return;
            if (burrowCooldown <= 0 && (d > 8.0 || d < 2.2) && d < 16) startAttack(SerpyreAnims.FOUIR, t);
            else if (breathCooldown <= 0 && d < 5.5) startAttack(SerpyreAnims.SOUFFLE, t);
            else if (biteCooldown <= 0 && d < 4.4) startAttack(SerpyreAnims.MORSURE, t);
        }
    }
}
