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
 * Djinnar : djinn de la famille de feu, lanceur de sorts qui flotte sur un tourbillon de flammes. Garde ses distances
 * (6 a 10 blocs) et se derobe quand on le serre de pres.
 * <ul>
 *   <li>Fouet de flammes (1,0 s) : arme le bras derriere la tete et cingle devant lui (frappe a 0,5 s) : arc de feu de
 *       5 blocs a 120 degres, brulure et recul.</li>
 *   <li>Orbes de feu (1,6 s) : trois orbes naissent et tournent autour de lui, puis il les jette (1,0 s) ; elles
 *       s'inflechissent vers la cible (virage doux, on peut les esquiver) et explosent en petite zone qui brule.</li>
 *   <li>Colonne de feu (1,8 s) : le sol rougeoie sous la cible (1,1 s) puis une seconde fois la ou elle s'est enfuie ;
 *       chaque cercle jaillit en colonne de flammes 1,1 s plus tard (degats, projection, brulure).</li>
 *   <li>Mirage (1,2 s) : se ratatine dans son tourbillon et disparait en fumee (0,6 s), puis reapparait dans le dos de sa
 *       cible et ricane.</li>
 * </ul>
 */
public class DjinnarEntity extends FlameCreature {
    private static final double WHIP_RANGE = 5.0;
    private int whipCooldown = 20, orbCooldown = 40, pillarCooldown = 70, mirageCooldown = 120;
    private boolean hitRecently;

    public DjinnarEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "djinnar", DjinnarAnims.LENGTH_TICKS, DjinnarAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new CasterGoal());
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

    /** Main (monde) : droite (true) ou gauche, a hauteur de hanche quand les bras pendent. */
    public Vec3 hand(float partial, boolean right) {
        Vec3 f = forward(partial), side = new Vec3(-f.z, 0, f.x).scale(right ? -0.55 : 0.55);
        return this.getPosition(partial).add(side).add(f.scale(0.2)).add(0, 0.85, 0);
    }

    /** Coeur de magma (pendentif, monde). */
    public Vec3 heart(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(0.2)).add(0, 1.38, 0);
    }

    /** Pointe du tourbillon de flammes (monde), au ras du sol derriere lui. */
    public Vec3 tailTip(float partial) {
        return this.getPosition(partial).add(forward(partial).scale(-0.3)).add(0, 0.08, 0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case DjinnarAnims.FOUET -> whipCooldown = 36 + random.nextInt(16);
            case DjinnarAnims.ORBES -> {
                orbCooldown = 110 + random.nextInt(40);
                playSound(FireFamilyRegistry.SND_DJINN_ORBS.get(), 1.2F, 1.0F);
            }
            case DjinnarAnims.COLONNE -> {
                pillarCooldown = 150 + random.nextInt(50);
                playSound(FireFamilyRegistry.SND_DJINN_PILLAR.get(), 1.2F, 1.0F);
            }
            case DjinnarAnims.MIRAGE -> {
                mirageCooldown = 160 + random.nextInt(60);
                playSound(FireFamilyRegistry.SND_DJINN_VANISH.get(), 1.2F, 1.0F);
            }
            default -> {
            }
        }
        whipCooldown = Math.max(whipCooldown, 12);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        if (anim == DjinnarAnims.ORBES && (tick == 23 || tick == 26)) throwOrb(level, target, tick == 23 ? 1 : 2);
        if (anim == DjinnarAnims.COLONNE && tick == 30 && target != null) pillar(level, target.position(), 1.6F);
        if (anim == DjinnarAnims.FOUET && tick == 7) playSound(FireFamilyRegistry.SND_DJINN_WHIP.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        if (anim == DjinnarAnims.MIRAGE && tick == 16) playSound(FireFamilyRegistry.SND_DJINN_LAUGH.get(), 1.2F, 1.0F + random.nextFloat() * 0.1F);
        super.onAttackTick(level, anim, tick, target);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == DjinnarAnims.MIRAGE ? 0.0F : beforeStrike ? 10.0F : 4.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case DjinnarAnims.FOUET -> whip(level, target);
            case DjinnarAnims.ORBES -> throwOrb(level, target, 0);
            case DjinnarAnims.COLONNE -> pillar(level, target != null ? target.position() : position().add(forward(1.0F).scale(5)), 1.9F);
            case DjinnarAnims.MIRAGE -> mirage(level, target);
            default -> {
            }
        }
    }

    private void whip(ServerLevel level, @Nullable LivingEntity t) {
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        h.setup(this, FireHazardEntity.WHIP, (float) WHIP_RANGE, FireHazardEntity.WHIP_TICKS, 0.0);
        h.setPos(getX(), getY() + 0.9, getZ());
        h.setYRot(getYRot());
        level.addFreshEntity(h);
        Vec3 f = forward(1.0F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(WHIP_RANGE, 1.5, WHIP_RANGE), e -> canHurt(this, e))) {
            Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
            double dist = d.length();
            if (dist > WHIP_RANGE + e.getBbWidth() * 0.5 || (dist > 0.6 && d.normalize().dot(f) < 0.5)) continue;   // 120 degres devant lui
            RpgCombat.mobHit(this, e, 1.0);
            ignite(e, 3.0F);
            Vec3 push = dist > 0.01 ? d.normalize().scale(0.5) : f.scale(0.5);
            e.push(push.x, 0.2, push.z);
            e.needsSync = true;
            level.sendParticles(FireFamilyRegistry.FLAME.get(), e.getX(), e.getY() + e.getBbHeight() * 0.6, e.getZ(), 6, 0.2, 0.3, 0.2, 0.03);
        }
    }

    private void throwOrb(ServerLevel level, @Nullable LivingEntity t, int i) {
        Vec3 f = forward(1.0F), side = new Vec3(-f.z, 0, f.x);
        Vec3 from = position().add(0, 2.4, 0).add(side.scale((i - 1) * 0.7)).add(f.scale(0.3));
        Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.55, 0) : from.add(f.scale(10));
        Vec3 dir = aim.subtract(from).normalize().add(side.scale((i - 1) * 0.35)).add(0, 0.15, 0).normalize();   // part en eventail puis s'inflechit
        FireShotEntity s = new FireShotEntity(FireFamilyRegistry.FIRE_SHOT.get(), level);
        s.setup(this, FireShotEntity.ORB, 0.7, t);
        s.setPos(from.x, from.y, from.z);
        s.setDeltaMovement(dir.scale(0.55));
        level.addFreshEntity(s);
        playSound(FireFamilyRegistry.SND_DJINN_SHOT.get(), 1.0F, 0.9F + i * 0.08F);
    }

    private void pillar(ServerLevel level, Vec3 at, float radius) {
        FireHazardEntity h = new FireHazardEntity(FireFamilyRegistry.FIRE_HAZARD.get(), level);
        h.setup(this, FireHazardEntity.PILLAR, radius, FireHazardEntity.PILLAR_TICKS, 1.2);
        h.setPos(at.x, at.y + 0.02, at.z);
        level.addFreshEntity(h);
    }

    private void mirage(ServerLevel level, @Nullable LivingEntity t) {
        Vec3 old = position();
        level.sendParticles(FireFamilyRegistry.SMOKE.get(), old.x, old.y + 1.0, old.z, 30, 0.4, 0.7, 0.4, 0.04);
        level.sendParticles(FireFamilyRegistry.EMBER.get(), old.x, old.y + 1.0, old.z, 20, 0.3, 0.6, 0.3, 0.1);
        Vec3 dest = null;
        if (t != null) {
            Vec3 look = Vec3.directionFromRotation(0, t.getYRot());
            for (double a : new double[]{0, 40, -40, 80, -80, 180}) {           // dans le dos de la cible, sinon sur un cote
                Vec3 off = look.yRot((float) Math.toRadians(a)).scale(-2.8);
                Vec3 p = t.position().add(off);
                if (level.noCollision(this, getBoundingBox().move(p.subtract(position())))) {
                    dest = p;
                    break;
                }
            }
        }
        if (dest != null) {
            teleportTo(dest.x, dest.y, dest.z);
            if (t != null) {
                float yaw = (float) (Mth.atan2(t.getZ() - dest.z, t.getX() - dest.x) * Mth.RAD_TO_DEG) - 90.0F;
                setYRot(yaw);
                yBodyRot = yHeadRot = yaw;
            }
        }
        level.sendParticles(FireFamilyRegistry.FLAME.get(), getX(), getY() + 0.6, getZ(), 24, 0.35, 0.6, 0.35, 0.05);
        level.sendParticles(FireFamilyRegistry.SMOKE.get(), getX(), getY() + 1.0, getZ(), 12, 0.3, 0.5, 0.3, 0.02);
        playSound(FireFamilyRegistry.SND_DJINN_APPEAR.get(), 1.2F, 1.0F);
        whipCooldown = 0;                                                     // et il cingle aussitot
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt) hitRecently = true;
        return hurt;
    }

    @Override
    protected void clientTick() {
        FireFamilyFx.djinnarTick(this);
    }

    @Override
    protected void clientDeathTick() {
        FireFamilyFx.djinnarDeath(this);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return FireFamilyRegistry.SND_DJINN_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return FireFamilyRegistry.SND_DJINN_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return FireFamilyRegistry.SND_DJINN_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
    }

    // ------------------------------------------------------------------------------------------ IA

    @Override
    protected void serverTick(ServerLevel level) {
        if (whipCooldown > 0) whipCooldown--;
        if (orbCooldown > 0) orbCooldown--;
        if (pillarCooldown > 0) pillarCooldown--;
        if (mirageCooldown > 0) mirageCooldown--;
    }

    /** Garde ses distances, cingle de pres, lance ses orbes et ses colonnes de loin, se derobe quand on le serre. */
    private final class CasterGoal extends Goal {
        private int repath;

        CasterGoal() {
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
                repath = 8;
                if (d > 10.0 || !sees) getNavigation().moveTo(t, 1.0);
                else if (d < 4.0 && mirageCooldown > 0) {                          // recule
                    Vec3 away = position().subtract(t.position()).multiply(1, 0, 1).normalize().scale(5.0).add(position());
                    getNavigation().moveTo(away.x, away.y, away.z, 1.1);
                } else getNavigation().stop();
            }
            if (!sees) return;
            if (mirageCooldown <= 0 && (d < 3.0 || hitRecently && random.nextInt(4) == 0)) startAttack(DjinnarAnims.MIRAGE, t);
            else if (whipCooldown <= 0 && d < WHIP_RANGE) startAttack(DjinnarAnims.FOUET, t);
            else if (pillarCooldown <= 0 && d > 4.0 && d < 16.0) startAttack(DjinnarAnims.COLONNE, t);
            else if (orbCooldown <= 0 && d > 4.0 && d < 18.0) startAttack(DjinnarAnims.ORBES, t);
            hitRecently = false;
        }
    }
}
