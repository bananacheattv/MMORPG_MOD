package com.mmorpg.entity.feu;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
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
 * Magmasaure : grand saurien de basalte de la famille de feu, lent et tres resistant. Avance sur sa cible et la broie.
 * <ul>
 *   <li>Morsure (1,0 s) : recule la tete gueule ouverte puis la projette (frappe a 0,45 s), brulure.</li>
 *   <li>Coup de queue (1,3 s) : pivote et fouette tout autour de lui avec sa massue (0,65 s) : degats, forte poussee.
 *       Il s'en sert quand on tourne autour de lui ou qu'on est trop pres.</li>
 *   <li>Crachat de lave (1,6 s) : la gorge enfle et rougeoie, il crache une boule de lave en cloche (0,9 s) qui eclate en
 *       flaque brulante (degats et brulure a qui reste dedans).</li>
 *   <li>Eruption (2,0 s) : se cabre en rugissant et retombe de tout son poids (1,25 s) : une onde de choc de 7 blocs
 *       part de lui (un saut au bon moment passe au-dessus) et des geysers de magma jaillissent sur son passage.</li>
 * </ul>
 */
public class MagmasaureEntity extends FlameCreature {
    /** Taille du modele (le rendu commun est a 0,5) ; les points d'ancrage ci-dessous sont a cette echelle. */
    public static final float RENDER_SCALE = 0.7F;
    private static final double K = RENDER_SCALE / 0.5;
    private static final double BITE_RANGE = 3.6;
    private int biteCooldown = 10, tailCooldown = 40, spitCooldown = 60, quakeCooldown = 120;
    private int flankTicks;

    public MagmasaureEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "magmasaure", MagmasaureAnims.LENGTH_TICKS, MagmasaureAnims.STRIKE_TICKS);
        this.xpReward = 14;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new BruteGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private Vec3 forward(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        return new Vec3(-Mth.sin(yaw), 0, Mth.cos(yaw));
    }

    /** Bout du museau (monde). */
    public Vec3 muzzle(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(1.5 * K)).add(0, 0.62 * K, 0);
    }

    /** Gorge (monde), qui enfle avant le crachat. */
    public Vec3 throat(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.85 * K)).add(0, 0.6 * K, 0);
    }

    /** Bouche de la i-eme cheminee dorsale (monde), de la nuque (0) a la croupe (3). */
    public Vec3 vent(float partial, int i) {
        return this.getPosition(partial).add(forward(partial).scale((10 - 8 * i) / 32.0 * K)).add(0, (i < 2 ? 1.27 : 1.2) * K, 0);
    }

    /** Massue au bout de la queue (monde). */
    public Vec3 club(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(-1.75 * K)).add(0, 0.6 * K, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MagmasaureAnims.QUEUE -> tailCooldown = 70 + random.nextInt(30);
            case MagmasaureAnims.CRACHAT -> {
                spitCooldown = 110 + random.nextInt(40);
                playSound(FireFamilyRegistry.SND_MAG_THROAT.get(), 1.3F, 1.0F);
            }
            case MagmasaureAnims.ERUPTION -> {
                quakeCooldown = 220 + random.nextInt(60);
                playSound(FireFamilyRegistry.SND_MAG_REAR.get(), 2.0F, 1.0F);
            }
            default -> biteCooldown = 24 + random.nextInt(10);
        }
        biteCooldown = Math.max(biteCooldown, 14);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == MagmasaureAnims.QUEUE && tick == 9) playSound(FireFamilyRegistry.SND_MAG_TAIL.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == MagmasaureAnims.QUEUE ? 0.0F : beforeStrike ? 6.0F : 2.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MagmasaureAnims.MORSURE -> bite(level, target);
            case MagmasaureAnims.QUEUE -> tail(level);
            case MagmasaureAnims.CRACHAT -> spit(level, target);
            case MagmasaureAnims.ERUPTION -> quake(level);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 m = muzzle(1.0F);
        playSound(FireFamilyRegistry.SND_MAG_BITE.get(), 1.3F, 0.9F + random.nextFloat() * 0.15F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), m.x, m.y, m.z, 8, 0.2, 0.15, 0.2, 0.08);
        if (t == null || t.distanceToSqr(m) > BITE_RANGE * BITE_RANGE || !canHurt(this, t)) return;
        RpgCombat.mobHit(this, t, 1.3);
        ignite(t, 2.0F);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), t.getX(), t.getY() + t.getBbHeight() * 0.5, t.getZ(), 6, 0.2, 0.3, 0.2, 0.03);
    }

    private void tail(ServerLevel level) {
        Vec3 c = club(1.0F);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), c.x, c.y, c.z, 12, 0.4, 0.2, 0.4, 0.12);
        level.sendParticles(FireFamilyRegistry.ASH.get(), getX(), getY() + 0.2, getZ(), 18, 2.0, 0.1, 2.0, 0.04);
        boolean hit = false;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(4.2, 1.0, 4.2), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            if (d.length() > 4.2 + e.getBbWidth() * 0.5) continue;
            RpgCombat.mobHit(this, e, 1.0);
            Vec3 push = d.lengthSqr() > 1.0E-4 ? d.normalize().scale(1.1) : forward(1.0F).scale(-1.1);
            e.push(push.x, 0.35, push.z);
            e.needsSync = true;
            hit = true;
        }
        if (hit) playSound(FireFamilyRegistry.SND_MAG_IMPACT.get(), 1.4F, 0.9F + random.nextFloat() * 0.15F);
    }

    private void spit(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 from = muzzle(1.0F).add(0, 0.3, 0);
        Vec3 aim = t != null ? t.position() : position().add(forward(1.0F).scale(8));
        Vec3 d = aim.subtract(from);
        double flat = Math.sqrt(d.x * d.x + d.z * d.z);
        double g = FireShotEntity.LAVA_GRAVITY, speed = Mth.clamp(flat * 0.075 + 0.35, 0.45, 1.2);
        double time = Math.max(1.0, flat / speed);
        double vy = (d.y + 0.5 * g * time * time) / time;                 // tir en cloche : retombe sur la cible
        FireShotEntity s = new FireShotEntity(FireFamilyRegistry.FIRE_SHOT.get(), level);
        s.setup(this, FireShotEntity.LAVA, 0.8, null);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(flat > 0.01 ? d.x / flat * speed : 0, vy, flat > 0.01 ? d.z / flat * speed : 0);
        level.addFreshEntity(s);
        playSound(FireFamilyRegistry.SND_MAG_SPIT.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(FireFamilyRegistry.FLAME.get(), from.x, from.y, from.z, 10, 0.15, 0.15, 0.15, 0.06);
    }

    private void quake(ServerLevel level) {
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        h.setup(this, FireHazardEntity.QUAKE, 7.0F, FireHazardEntity.QUAKE_TICKS + 14, 1.1);
        Vec3 f = muzzle(1.0F);
        h.setPos(getX() + (f.x - getX()) * 0.5, getY() + 0.05, getZ() + (f.z - getZ()) * 0.5);
        level.addFreshEntity(h);
        playSound(FireFamilyRegistry.SND_MAG_ERUPT.get(), 2.2F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(FireFamilyRegistry.ASH.get(), getX(), getY() + 0.2, getZ(), 30, 1.5, 0.1, 1.5, 0.06);
        for (int i = 0; i < 4; i++) {
            Vec3 v = vent(1.0F, i);
            level.sendParticles(FireFamilyRegistry.FLAME.get(), v.x, v.y + 0.2, v.z, 8, 0.1, 0.4, 0.1, 0.12);
        }
        addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 30, 1), this);
    }

    @Override
    protected void clientTick() {
        FireFamilyFx.magmasaureTick(this);
    }

    @Override
    protected void clientDeathTick() {
        FireFamilyFx.magmasaureDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_MAG_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_MAG_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_MAG_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(FireFamilyRegistry.SND_MAG_STEP.get(), 0.6F, 0.85F + random.nextFloat() * 0.2F);
    }

    @Override
    protected float getSoundVolume() {
        return 1.4F;
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (biteCooldown > 0) biteCooldown--;
        if (tailCooldown > 0) tailCooldown--;
        if (spitCooldown > 0) spitCooldown--;
        if (quakeCooldown > 0) quakeCooldown--;
    }

    /** Avance sur la cible ; mord de face, balaie de la queue quand on est sur ses flancs, crache de loin, entre en eruption. */
    private final class BruteGoal extends Goal {
        private int repath;

        BruteGoal() {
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
            getLookControl().setLookAt(t, 20.0F, 20.0F);
            double d = distanceTo(t);
            boolean sees = getSensing().hasLineOfSight(t);
            if (d > 3.0 && --repath <= 0) {
                repath = 8;
                getNavigation().moveTo(t, 1.0);
            } else if (d <= 3.0) {
                getNavigation().stop();
            }
            Vec3 to = t.position().subtract(position()).multiply(1, 0, 1);
            boolean front = to.lengthSqr() < 1.0E-4 || to.normalize().dot(forward(1.0F)) > 0.4;
            flankTicks = !front && d < 4.6 ? flankTicks + 1 : 0;
            if (!sees) return;
            if (quakeCooldown <= 0 && d < 6.0) startAttack(MagmasaureAnims.ERUPTION, t);
            else if (tailCooldown <= 0 && d < 4.6 && (flankTicks > 10 || d < 2.2)) startAttack(MagmasaureAnims.QUEUE, t);
            else if (biteCooldown <= 0 && d < BITE_RANGE + 0.6 && front) startAttack(MagmasaureAnims.MORSURE, t);
            else if (spitCooldown <= 0 && d > 5.0 && d < 15.0) startAttack(MagmasaureAnims.CRACHAT, t);
        }
    }
}
