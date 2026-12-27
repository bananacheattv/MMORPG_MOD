package com.mmorpg.entity.donjonmob;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Mob de donjon volant : vol maison sans gravite (vitesse pilotee par {@link #steer}, trainee de l'air), pas de degats de
 * chute, retombe au sol a la mort. Sans IA (vitrine), le mouvement continue et il revient a sa place. L'IA de poursuite
 * commune n'est pas utilisee : {@link #flight} pilote le vol et choisit les attaques.
 */
public abstract class FlyingDungeonMob extends DungeonMob {
    protected @Nullable Vec3 home;
    protected int dashTicks;

    protected FlyingDungeonMob(EntityType<? extends Monster> type, Level level, String key, int[] lengthTicks, int[] strikeTicks) {
        super(type, level, key, lengthTicks, strikeTicks);
        this.setNoGravity(true);
    }

    @Override
    protected void registerGoals() {
        this.targetSelector.addGoal(1, new net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal<>(this,
                net.minecraft.world.entity.player.Player.class, true));
    }

    @Override
    protected int chooseAttack(net.minecraft.world.entity.LivingEntity target, double distance) {
        return -1;
    }

    /** Trainee de l'air (multiplicateur de vitesse par tick). */
    protected double drag() {
        return dashTicks > 0 ? 0.98 : 0.86;
    }

    @Override
    public void travel(Vec3 input) {
        if (!this.isAlive()) {
            super.travel(input);
            return;
        }
        this.move(MoverType.SELF, this.getDeltaMovement());
        this.setDeltaMovement(this.getDeltaMovement().scale(drag()));
    }

    @Override
    protected boolean omnidirectionalAirMover() {
        return true;
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float multiplier, DamageSource source) {
        return false;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        this.setNoGravity(false);
        dashTicks = 0;
    }

    protected void steer(Vec3 desired, double accel, double max) {
        Vec3 d = desired.subtract(position());
        if (d.lengthSqr() < 0.04) return;
        Vec3 v = getDeltaMovement().add(d.normalize().scale(Math.min(accel, d.length() * 0.05)));
        if (v.length() > max) v = v.normalize().scale(max);
        setDeltaMovement(v);
    }

    protected void face(Vec3 at, float speed) {
        float yaw = (float) (Mth.atan2(at.z - getZ(), at.x - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        setYRot(Mth.approachDegrees(getYRot(), yaw, speed));
        yBodyRot = getYRot();
        yHeadRot = getYRot();
    }

    @Override
    protected final void serverTick(ServerLevel level) {
        if (home == null) home = position();
        flight(level);
        if (this.isNoAi()) travel(Vec3.ZERO);        // sans IA (vitrine), le moteur n'appelle pas travel
    }

    /** Vol, cooldowns et choix des attaques (serveur, chaque tick). */
    protected abstract void flight(ServerLevel level);
}
