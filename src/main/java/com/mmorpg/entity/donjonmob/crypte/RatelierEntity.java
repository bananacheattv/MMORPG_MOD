package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Ratelier : rat des cryptes gros comme un loup, dresse par les gobelins. Rapide, il harcele et appelle la vermine.
 * <ul>
 *   <li>Morsure (0,8 s, frappe 0,38 s) : se tasse et bondit, crocs en avant (2,2 blocs) ; la morsure infecte (poison).</li>
 *   <li>Ruee (1,4 s, depart 0,35 s) : detale en ligne droite sur ~7 blocs, mord tout ce qu'il croise (une fois chacun) et
 *       laisse une trainee de vermine ; on l'esquive de cote.</li>
 *   <li>Nuee (1,6 s, frappe 0,8 s) : se dresse et couine ; une horde de rats deferle en ligne vers la cible (9 blocs) :
 *       morsures, ralentissement.</li>
 * </ul>
 */
public class RatelierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.5F;
    /** Aspects : machoire de la morsure, trainee de la ruee, horde de rats. */
    public static final int STYLE_CROCS = 160, STYLE_TRAINEE = 161, STYLE_HORDE = 162;
    private static final int DASH_TICKS = 15;
    private int morsureCooldown = 6, rueeCooldown = 40, nueeCooldown = 70;
    private final Set<UUID> dashHit = new HashSet<>();

    public RatelierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "ratelier", RatelierAnims.LENGTH_TICKS, RatelierAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    /** Bout du museau (monde). */
    public Vec3 snout(float partial) {
        return local(partial, 1.2, 0.35, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (nueeCooldown <= 0 && d > 3.0 && d < 9.0) return RatelierAnims.NUEE;
        if (rueeCooldown <= 0 && d > 3.5 && d < 8.0) return RatelierAnims.RUEE;
        if (morsureCooldown <= 0 && d < 2.4) return RatelierAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case RatelierAnims.RUEE -> {
                rueeCooldown = 110 + random.nextInt(40);
                dashHit.clear();
                soundVar(CrypteMobs.SND_RAT_HISS.get(), 1.0F);
            }
            case RatelierAnims.NUEE -> {
                nueeCooldown = 190 + random.nextInt(60);
                soundVar(CrypteMobs.SND_RAT_HISS.get(), 0.9F);
            }
            default -> {
                morsureCooldown = 18 + random.nextInt(10);
                soundVar(CrypteMobs.SND_RAT_SQUEAK.get(), 0.8F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 10);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 16.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == RatelierAnims.MORSURE && tick >= s - 1 && tick <= s + 1) {          // le bond
            Vec3 f = forward(1.0F).scale(0.32);
            move(MoverType.SELF, new Vec3(f.x, 0, f.z));
        }
        if (anim == RatelierAnims.RUEE && tick >= s && tick < s + DASH_TICKS) dashTick(level, tick - s);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case RatelierAnims.MORSURE -> bite(level);
            case RatelierAnims.RUEE -> sound(CrypteMobs.SND_RAT_DASH.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            case RatelierAnims.NUEE -> horde(level, target);
            default -> {
            }
        }
    }

    private void bite(ServerLevel level) {
        Vec3 m = snout(1.0F);
        sound(CrypteMobs.SND_RAT_BITE.get(), 1.2F, 0.95F + random.nextFloat() * 0.15F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CROCS, m.add(forward(1.0F).scale(0.35)), 0.95F, 12, 0, 0.0)
                .facing(getYRot()));
        for (LivingEntity e : cone(level, 2.2, 0.5)) {
            if (hit(e, 1.0)) {
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
                level.sendParticles(p(DungeonBossRegistry.SHARD, 0x8E1E16), e.getX(), e.getY() + e.getBbHeight() * 0.5, e.getZ(), 6, 0.2, 0.2, 0.2, 0.1);
            }
        }
    }

    /** Un tick de ruee : il avance vite, mord ce qu'il touche (une fois chacun), seme sa trainee ; un mur l'arrete. */
    private void dashTick(ServerLevel level, int i) {
        Vec3 f = forward(1.0F);
        Vec3 before = position();
        double speed = i < 2 ? 0.3 : i > DASH_TICKS - 3 ? 0.25 : 0.55;
        move(MoverType.SELF, new Vec3(f.x * speed, 0, f.z * speed));
        if (horizontalCollision && i > 1) {
            sound(CrypteMobs.SND_RAT_HURT.get(), 0.8F, 1.2F);
            attackTick = strikeTick(attack) + DASH_TICKS;                                // fin de ruee
            return;
        }
        if (i % 3 == 0) level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TRAINEE, before, 1.0F, 70, 0, 0.0)
                .facing(getYRot()));
        if (i % 2 == 0) level.sendParticles(p(DungeonBossRegistry.DUST, 0x3D352B), getX(), getY() + 0.1, getZ(), 3, 0.3, 0.05, 0.3, 0.02);
        if (i % 4 == 1) level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_RAT_STEP.get(), getSoundSource(), 0.9F, 1.15F);
        for (LivingEntity e : around(level, position().add(f.scale(0.6)), 1.1, 1.4)) {
            if (!dashHit.add(e.getUUID())) continue;
            if (hit(e, 0.75)) {
                sound(CrypteMobs.SND_RAT_BITE.get(), 1.1F, 1.1F);
                Vec3 side = new Vec3(-f.z, 0, f.x);
                if (side.dot(e.position().subtract(position())) < 0) side = side.scale(-1);
                knock(e, e.position().subtract(side), 0.55, 0.2);
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 40, 0), this);
            }
        }
    }

    private void horde(ServerLevel level, @Nullable LivingEntity target) {
        float yaw = getYRot();
        if (target != null) yaw = (float) (Mth.atan2(target.getZ() - getZ(), target.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        sound(CrypteMobs.SND_RAT_CALL.get(), 1.5F, 1.0F);
        sound(CrypteMobs.SND_RAT_HORDE.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x3D352B), getX(), getY() + 0.1, getZ(), 14, 0.6, 0.05, 0.6, 0.03);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_HORDE, position(), 9.0F, 40, 3, 0.55).effects(0.12, 40).facing(yaw));
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_HORDE || event != MobHazard.EV_STRIKE) return;
        Vec3 pt = h.linePoint(index);
        if (index % 3 == 1) level.playSound(null, pt.x, pt.y, pt.z, CrypteMobs.SND_RAT_SQUEAK.get(), getSoundSource(), 0.7F, 1.3F + random.nextFloat() * 0.3F);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x3D352B), pt.x, pt.y + 0.05, pt.z, 4, 0.5, 0.03, 0.5, 0.02);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (morsureCooldown > 0) morsureCooldown--;
        if (rueeCooldown > 0) rueeCooldown--;
        if (nueeCooldown > 0) nueeCooldown--;
        if (tickCount % 47 == 0 && getDeltaMovement().horizontalDistanceSqr() > 0.003) sound(CrypteMobs.SND_RAT_CHAIN.get(), 0.6F, 1.0F);
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(30) == 0) {                                                   // les yeux rouges luisent dans le noir
            Vec3 e = local(1.0F, 0.95, 0.47, (random.nextBoolean() ? 1 : -1) * 0.18);
            level().addParticle(p(DungeonBossRegistry.GLINT, 0xFF5A28), e.x, e.y, e.z, 0, 0, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x3D352B), getX(), getY() + 0.3, getZ(), 24, w, 0.2, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0xD1C7A6), getX(), getY() + 0.5, getZ(), 10, w, 0.2, w, 0.1);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_HORDE, position(), 4.0F, 30, 0, 0.0).facing(getYRot() + 180));
        level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_RAT_HORDE.get(), getSoundSource(), 0.8F, 1.2F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return CrypteMobs.SND_RAT_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CrypteMobs.SND_RAT_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CrypteMobs.SND_RAT_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CrypteMobs.SND_RAT_STEP.get(), 0.5F, 1.0F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 1.8;
    }

    @Override
    protected double chaseSpeed() {
        return 1.25;
    }

    /** Joueurs proches : pour l'ambiance (il couine plus souvent quand il chasse). */
    @Override
    public int getAmbientSoundInterval() {
        return getTarget() instanceof Player ? 90 : 160;
    }
}
