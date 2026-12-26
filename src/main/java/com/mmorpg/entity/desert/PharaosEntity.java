package com.mmorpg.entity.desert;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Pharaos, le Roi des Sables : boss de la famille des squelettes du desert, le pharaon momifie qui regne sur le Chacalos,
 * le Sablarcos, le Scorpios, le Vautros et l'Embaumos. Quatre phases (socle {@link RpgBoss} : recharges plus courtes,
 * renforts de la famille, enrage).
 * <ul>
 *   <li>Khopesh (phase 1, au contact) : arme son khopesh d'or et fauche un large cone devant lui.</li>
 *   <li>Tourbillon (phase 1, au contact) : bras ecartes, il tourne deux fois sur lui-meme ; trois coups circulaires qui repoussent.</li>
 *   <li>Cranes (phase 1, 4-24 blocs) : l'ankh crache trois cranes d'ame qui traquent la cible et eclatent.</li>
 *   <li>Sables (phase 1) : plante le sceptre ; des sables mouvants s'ouvrent sous la cible et autour.</li>
 *   <li>Obelisques (phase 2) : frappe le sol ; une ligne de pics d'os jaillit vers la cible (et un anneau autour de lui en phase 3).</li>
 *   <li>Reveil (phase 2) : bras au ciel, fait sortir des sables le Chacalos, le Sablarcos, le Scorpios et l'Embaumos.</li>
 *   <li>Jugement (phase 3) : s'eleve, le soleil d'ame grandit dans son dos ; des rayons s'abattent sur des cercles annonces.</li>
 * </ul>
 */
public class PharaosEntity extends RpgBoss {
    public static final int SOUL = 0x3CC9BB, GOLD = 0xF0D27A;
    private static final AnimSet ANIMS = new AnimSet(PharaosAnims.LENGTH_TICKS, PharaosAnims.STRIKE_TICKS, PharaosAnims.LOOPING,
            PharaosAnims.HOLD, PharaosAnims.KHOPESH, PharaosAnims.MORT, PharaosAnims.EVEIL);
    private int lastHurtAnim = -100;

    public PharaosEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "pharaos");
        this.xpReward = 90;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille du desert. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && BoneCreature.canHurt(this, e);
    }

    private Vec3 local(float partial, double forward, double side, double up) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        double fx = -Mth.sin(yaw), fz = Mth.cos(yaw);
        return new Vec3(p.x + fx * forward - fz * side, p.y + up, p.z + fz * forward + fx * side);
    }

    /** Boucle de l'ankh brandi (monde), devant a gauche. */
    public Vec3 ankh(float partial) {
        return local(partial, 1.3, 0.45, 2.7);
    }

    /** Coeur d'ame (monde), dans la cage thoracique. */
    public Vec3 heart(float partial) {
        return local(partial, 0.15, 0, 2.2);
    }

    /** Disque solaire (monde), dans le dos au-dessus des epaules. */
    public Vec3 sunDisc(float partial) {
        return local(partial, -0.35, 0, 2.95);
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(PharaosAnims.EVEIL);
        Scheduler.later((ServerLevel) level(), PharaosAnims.STRIKE_TICKS[PharaosAnims.EVEIL], () -> {
            if (isAlive()) playSound(DesertFamilyRegistry.SND_PHA_ROAR.get(), 2.5F, 1.0F);
        });
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "khopesh", PharaosAnims.KHOPESH, 70, 1, 0, 6, this::khopesh);
        move(out, "tourbillon", PharaosAnims.TOURBILLON, 170, 1, 0, 5, this::tourbillon);
        move(out, "cranes", PharaosAnims.CRANES, 120, 1, 4, 24, this::cranes);
        move(out, "sables", PharaosAnims.SABLES, 220, 1, 0, 20, this::sables);
        move(out, "obelisques", PharaosAnims.OBELISQUES, 190, 2, 3, 20, this::obelisques);
        move(out, "reveil", PharaosAnims.REVEIL, 420, 2, 0, 40, this::reveil);
        move(out, "jugement", PharaosAnims.JUGEMENT, 380, 3, 0, 40, this::jugement);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 1.5, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private void khopesh(ServerLevel level) {
        telegraphCone(level, 6.0, 70, PharaosAnims.STRIKE_TICKS[PharaosAnims.KHOPESH], DesertFamilyRegistry.SOUL_WISP.get());
        playThen(level, PharaosAnims.KHOPESH, () -> {
            Vec3 f = facing();
            sound(DesertFamilyRegistry.SND_PHA_KHOPESH.get(), 1.6F);
            fx(level, FxKind.SLASH, position().add(f.scale(2.2)).add(0, 1.6, 0), 4.0, GOLD, 10);
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), getX() + f.x * 2.5, getY() + 1.5, getZ() + f.z * 2.5, 14, 1.2, 0.3, 1.2, 0.05);
            hitCone(f, 6.0, 70, 1.3 * damageMultiplier(), e -> {
                knock(e, 0.8, 0.3);
                e.addEffect(new MobEffectInstance(MobEffects.WITHER, 60, 0), this);
            });
        });
    }

    private void tourbillon(ServerLevel level) {
        int s = playAnim(PharaosAnims.TOURBILLON);
        immobile(PharaosAnims.LENGTH_TICKS[PharaosAnims.TOURBILLON]);
        telegraph(level, position(), 4.5, SOUL, s);
        for (int k = 0; k < 3; k++) {
            Scheduler.later(level, s + 6 * k, () -> {
                if (!isAlive()) return;
                sound(DesertFamilyRegistry.SND_PHA_WHIRL.get(), 1.4F);
                fx(level, FxKind.WHIRL, position().add(0, 1.4, 0), 4.5, GOLD, 8);
                level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.2, getZ(), 14, 2.0, 0.05, 2.0, 0.08);
                hitCircle(position(), 4.5, 0.6 * damageMultiplier(), e -> knock(e, 1.0, 0.3));
            });
        }
    }

    private void cranes(ServerLevel level) {
        int s = playAnim(PharaosAnims.CRANES);
        sound(DesertFamilyRegistry.SND_PHA_SKULLS.get(), 1.6F);
        for (int k = 0; k < 3; k++) {
            int side = k == 0 ? 0 : k == 1 ? 1 : -1;
            Scheduler.later(level, s + 3 * k, () -> {
                if (!isAlive()) return;
                Vec3 o = ankh(1.0F);
                LivingEntity t = getTarget();
                Vec3 aim = t != null ? t.position().add(0, t.getBbHeight() * 0.5, 0) : o.add(facing().scale(8));
                Vec3 d = aim.subtract(o).normalize();
                Vec3 sideV = new Vec3(-d.z, 0, d.x).normalize().scale(0.45 * side);
                BoneShotEntity skull = new BoneShotEntity(DesertFamilyRegistry.BONE_SHOT.get(), level);
                skull.setup(this, BoneShotEntity.SKULL, 0.9 * damageMultiplier());
                skull.setPos(o.x, o.y, o.z);
                skull.setDeltaMovement(d.add(sideV).add(0, 0.25, 0).normalize().scale(BoneShotEntity.SKULL_SPEED));
                level.addFreshEntity(skull);
                level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), o.x, o.y, o.z, 8, 0.15, 0.15, 0.15, 0.06);
            });
        }
    }

    private void sables(ServerLevel level) {
        playThen(level, PharaosAnims.SABLES, () -> {
            sound(DesertFamilyRegistry.SND_PHA_SLAM.get(), 1.6F);
            sound(DesertFamilyRegistry.SND_PHA_SANDS.get(), 1.4F);
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.1, 0), 3.5, GOLD, 14);
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 20, 1.5, 0.05, 1.5, 0.06);
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 30)) if (p.position().distanceTo(aim()) > 3) spots.add(p.position());
            for (int i = 0; i < 2 + combatPhase() / 2; i++) spots.add(randomSpot(4));
            for (Vec3 p : spots) hazard(level, p, BoneHazardEntity.QUICKSAND, 3.0F, BoneHazardEntity.QUICK_TICKS, 0.25 * damageMultiplier());
        });
    }

    private void obelisques(ServerLevel level) {
        playThen(level, PharaosAnims.OBELISQUES, () -> {
            Vec3 dir = dirTo(aim());
            sound(DesertFamilyRegistry.SND_PHA_SLAM.get(), 2.0F);
            fx(level, FxKind.CRACKS, position().add(dir.scale(1.5)), 2.5, SOUL, 30);
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.1, 0), 3.0, GOLD, 12);
            for (int k = 0; k < 9; k++) {
                Vec3 p = position().add(dir.scale(2.2 + 1.6 * k));
                Scheduler.later(level, 2 * k, () -> {
                    if (isAlive()) hazard(level, p, BoneHazardEntity.SPIKE, 1.1F, BoneHazardEntity.SPIKE_TICKS, 1.0 * damageMultiplier());
                });
            }
            if (combatPhase() >= 3) {
                for (int k = 0; k < 10; k++) {
                    double a = k * Math.PI * 2 / 10;
                    hazard(level, position().add(Math.cos(a) * 3.2, 0, Math.sin(a) * 3.2), BoneHazardEntity.SPIKE, 1.0F, BoneHazardEntity.SPIKE_TICKS,
                            0.8 * damageMultiplier());
                }
            }
        });
    }

    private void reveil(ServerLevel level) {
        sound(DesertFamilyRegistry.SND_PHA_RISE.get(), 1.8F);
        playThen(level, PharaosAnims.REVEIL, () -> {
            Vec3 c = sunDisc(1.0F);
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y, c.z, 30, 0.6, 0.6, 0.6, 0.1);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 6.0, SOUL, 16);
            level.sendParticles(DesertFamilyRegistry.SAND_PUFF.get(), getX(), getY() + 0.1, getZ(), 30, 3.0, 0.05, 3.0, 0.05);
            summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
        });
    }

    private void jugement(ServerLevel level) {
        sound(DesertFamilyRegistry.SND_PHA_JUDGE.get(), 2.0F);
        immobile(PharaosAnims.LENGTH_TICKS[PharaosAnims.JUGEMENT]);
        playThen(level, PharaosAnims.JUGEMENT, () -> {
            Vec3 c = sunDisc(1.0F);
            level.sendParticles(DesertFamilyRegistry.SOUL_WISP.get(), c.x, c.y, c.z, 40, 0.5, 0.5, 0.5, 0.2);
            level.sendParticles(ParticleTypes.END_ROD, c.x, c.y, c.z, 20, 0.4, 0.4, 0.4, 0.15);
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 40)) if (p.position().distanceTo(aim()) > 1) spots.add(p.position());
            for (int i = 0; i < 4 + 2 * combatPhase(); i++) spots.add(randomSpot(3));
            for (int i = 0; i < spots.size(); i++) {
                Vec3 p = spots.get(i);
                Scheduler.later(level, i % 4 * 5, () -> {
                    if (isAlive()) hazard(level, p, BoneHazardEntity.SUNRAY, 2.2F, BoneHazardEntity.SUN_TICKS, 1.2 * damageMultiplier());
                });
            }
        });
    }

    private void hazard(ServerLevel level, Vec3 at, int kind, float radius, int life, double mult) {
        BoneHazardEntity h = new BoneHazardEntity(DesertFamilyRegistry.BONE_HAZARD.get(), level);
        h.setup(this, kind, radius, life, mult);
        Vec3 g = ground(level, at);
        h.setPos(g.x, g.y + 0.02, g.z);
        level.addFreshEntity(h);
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 1.0, at.z);
        for (int i = 0; i < 8 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    // ------------------------------------------------------------------------------------------ reactions, effets

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 30) {
            lastHurtAnim = tickCount;
            playAnim(PharaosAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) DesertFamilyFx.pharaosDeath(this);
            else DesertFamilyFx.pharaosTick(this);
        } else if (this.isNoAi() && this.isAlive()) {
            travel(Vec3.ZERO);                       // sans IA (vitrine) : la gravite s'applique quand meme
        }
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = PharaosAnims.EVEIL; i < PharaosAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(DesertFamilyRegistry.SND_PHA_STEP.get(), 0.7F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return DesertFamilyRegistry.SND_PHA_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return DesertFamilyRegistry.SND_PHA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return DesertFamilyRegistry.SND_PHA_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
