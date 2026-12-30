package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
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
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Malletier : malle mimique de la Crypte Gobeline. Elle attend parmi le butin, couvercle ferme ; sous le couvercle, des
 * crocs, une langue et deux yeux d'or poses sur un tas de pieces ; elle trotte sur quatre os de jambe.
 * <ul>
 *   <li>Morsure (0,9 s, frappe 0,45 s) : se ramasse gueule grande ouverte, bondit d'un bloc et claque (cone de 2 blocs).</li>
 *   <li>Langue (1,3 s, frappe 0,55 s) : la langue jaillit jusqu'a 6,5 blocs devant elle ; ce qu'elle touche est ramene
 *       contre la malle et ralenti (on l'esquive de cote).</li>
 *   <li>Tresor (1,6 s, frappe 0,8 s) : se cabre et vomit une gerbe de pieces brulantes ; chaque point de chute est annonce
 *       par un cercle dore, et les pieces restent au sol, scintillantes.</li>
 * </ul>
 */
public class MalletierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.55F;
    /** Aspects : claquement, langue, piece en vol, chute de piece (annonce + impact), pieces au sol. */
    public static final int STYLE_CLAQUE = 180, STYLE_LANGUE = 181, STYLE_PIECE = 182, STYLE_CHUTE = 183, STYLE_TAS = 184;
    private static final double TONGUE = 6.5;
    private int morsureCooldown = 10, langueCooldown = 30, tresorCooldown = 70, coinSoundCd;

    public MalletierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "malletier", MalletierAnims.LENGTH_TICKS, MalletierAnims.STRIKE_TICKS);
        this.xpReward = 11;
    }

    /** Bord de la gueule (devant, a hauteur du couvercle). */
    private Vec3 mouth() {
        return local(1.0F, 0.45, 0.82, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (tresorCooldown <= 0 && d < 5.5) return MalletierAnims.TRESOR;
        if (langueCooldown <= 0 && d > 2.6 && d < TONGUE) return MalletierAnims.LANGUE;
        if (morsureCooldown <= 0 && d < 2.6) return MalletierAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MalletierAnims.TRESOR -> {
                tresorCooldown = 170 + random.nextInt(60);
                sound(CrypteMobs.SND_MAL_CREAK.get(), 1.1F, 0.85F);
            }
            case MalletierAnims.LANGUE -> {
                langueCooldown = 80 + random.nextInt(40);
                sound(CrypteMobs.SND_MAL_CREAK.get(), 1.0F, 1.05F);
            }
            default -> {
                morsureCooldown = 24 + random.nextInt(14);
                soundVar(CrypteMobs.SND_MAL_GROWL.get(), 0.9F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 12.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == MalletierAnims.MORSURE) {
            if (tick == 5) sound(CrypteMobs.SND_MAL_CREAK.get(), 0.9F, 1.2F);
            if (tick >= s - 3 && tick <= s + 1) {                                         // le bond
                Vec3 f = forward(1.0F).scale(tick <= s ? 0.45 : 0.2);
                move(MoverType.SELF, new Vec3(f.x, 0, f.z));
            }
        }
        if (anim == MalletierAnims.TRESOR && tick == s - 6) soundVar(CrypteMobs.SND_MAL_GROWL.get(), 1.2F);
        if (anim == MalletierAnims.LANGUE && tick == s + 6) sound(CrypteMobs.SND_MAL_SLAM.get(), 0.9F, 1.15F);
        if (anim == MalletierAnims.TRESOR && tick == 28) sound(CrypteMobs.SND_MAL_SLAM.get(), 1.1F, 0.95F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MalletierAnims.MORSURE -> morsure(level);
            case MalletierAnims.LANGUE -> langue(level, target);
            case MalletierAnims.TRESOR -> tresor(level);
            default -> {
            }
        }
    }

    private void morsure(ServerLevel level) {
        Vec3 m = mouth();
        sound(CrypteMobs.SND_MAL_BITE.get(), 1.4F, 0.9F + random.nextFloat() * 0.2F);
        sound(CrypteMobs.SND_MAL_SLAM.get(), 1.2F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.BOIS), m.x, m.y, m.z, 8, 0.3, 0.2, 0.3, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), m.x, m.y, m.z, 4, 0.3, 0.2, 0.3, 0.02);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CLAQUE, local(1.0F, 0.9, 0.35, 0.0), 0.6F, 9, 0, 0.0));
        for (LivingEntity e : cone(level, 2.1, 0.3)) {
            hit(e, 1.2);
            knock(e, position(), 0.45, 0.15);
        }
    }

    private void langue(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 m = mouth();
        Vec3 dir = forward(1.0F);
        double reach = TONGUE;
        LivingEntity caught = null;
        if (target != null) {                                                             // vise la cible si elle est bien devant
            Vec3 to = target.position().add(0, target.getBbHeight() * 0.5, 0).subtract(m);
            double d = to.length();
            if (d < TONGUE + 0.5 && to.multiply(1, 0, 1).normalize().dot(dir) > 0.75) {
                caught = target;
                reach = Math.max(1.0, d);
                dir = to.normalize();
            }
        }
        if (caught == null) {
            for (LivingEntity e : cone(level, TONGUE, 0.92)) {
                if (caught == null || e.distanceToSqr(this) < caught.distanceToSqr(this)) caught = e;
            }
            if (caught != null) reach = Math.max(1.0, caught.position().add(0, caught.getBbHeight() * 0.5, 0).distanceTo(m));
        }
        sound(CrypteMobs.SND_MAL_TONGUE.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        float yaw = (float) (Mth.atan2(-dir.x, dir.z) * Mth.RAD_TO_DEG);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_LANGUE, m, (float) reach, 14, caught != null ? 1 : 0, 0.0).facing(yaw));
        if (caught != null) {
            hit(caught, 0.6);
            Vec3 pull = position().subtract(caught.position()).multiply(1, 0, 1);
            double d = pull.length();
            if (d > 1.3) {                                                               // ramenee contre la malle
                Vec3 v = pull.normalize().scale(Math.min(1.6, 0.35 + d * 0.2));
                caught.setDeltaMovement(v.x, 0.28, v.z);
                caught.needsSync = true;
            }
            caught.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
            level.playSound(null, caught.getX(), caught.getY(), caught.getZ(), CrypteMobs.SND_MAL_REEL.get(), getSoundSource(), 1.2F, 1.0F);
            Vec3 c = caught.position().add(0, caught.getBbHeight() * 0.5, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.LANGUE), c.x, c.y, c.z, 8, 0.25, 0.25, 0.25, 0.05);
        }
    }

    private void tresor(ServerLevel level) {
        Vec3 m = local(1.0F, 0.2, 1.25, 0.0);
        sound(CrypteMobs.SND_MAL_HOARD.get(), 1.5F, 0.95F + random.nextFloat() * 0.08F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), m.x, m.y, m.z, 20, 0.4, 0.4, 0.4, 0.15);
        level.sendParticles(p(DungeonBossRegistry.SPARK, CrypteMobs.OR), m.x, m.y, m.z, 10, 0.3, 0.3, 0.3, 0.2);
        int n = 10;
        float base = random.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < n; i++) {
            float a = base + Mth.TWO_PI * (i + random.nextFloat() * 0.6F) / n;
            double r = 1.8 + random.nextDouble() * 3.6;
            Vec3 to = ground(level, new Vec3(getX() + Mth.cos(a) * r, getY() + 0.5, getZ() + Mth.sin(a) * r));
            int ticks = 13 + random.nextInt(8);
            MobShot.fire(level, this, STYLE_PIECE, m, MobShot.lob(m, to, 0.06F, ticks), 0.0, 0.06F, ticks + 6);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CHUTE, to, 1.0F, ticks + 4, ticks, 0.45));
        }
    }

    /** Pose un point sur le sol (jusqu'a 5 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_CHUTE && event == MobHazard.EV_STRIKE) {
            if (coinSoundCd <= 0) {
                level.playSound(null, h.getX(), h.getY(), h.getZ(), CrypteMobs.SND_MAL_COINS.get(), getSoundSource(), 1.0F, 0.9F + random.nextFloat() * 0.25F);
                coinSoundCd = 2;
            }
            level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), h.getX(), h.getY() + 0.2, h.getZ(), 6, 0.3, 0.1, 0.3, 0.06);
            level.sendParticles(p(DungeonBossRegistry.SPARK, CrypteMobs.FLAMME), h.getX(), h.getY() + 0.1, h.getZ(), 4, 0.2, 0.05, 0.2, 0.1);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAS, h.position(), 0.55F, 90, 0, 0.0).facing(random.nextFloat() * 360));
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (morsureCooldown > 0) morsureCooldown--;
        if (langueCooldown > 0) langueCooldown--;
        if (tresorCooldown > 0) tresorCooldown--;
        if (coinSoundCd > 0) coinSoundCd--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (random.nextInt(30) == 0) {                                                    // un eclat d'or sous le couvercle
            Vec3 m = mouth();
            l.addParticle(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), m.x + (random.nextFloat() - 0.5) * 0.6, m.y, m.z + (random.nextFloat() - 0.5) * 0.3,
                    0, 0.005, 0);
        }
        if (clientAttack() == MalletierAnims.TRESOR) {                                    // la malle cabree deborde d'or
            float ms = animMillis(MalletierAnims.TRESOR);
            if (ms > 500 && ms < 1200 && random.nextBoolean()) {
                Vec3 m = local(1.0F, 0.2, 1.2, 0.0);
                l.addParticle(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), m.x, m.y, m.z, (random.nextFloat() - 0.5) * 0.1, 0.08, (random.nextFloat() - 0.5) * 0.1);
            }
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 12 && random.nextInt(3) == 0) {
            level().addParticle(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), getX() + (random.nextFloat() - 0.5) * 1.2, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * 1.2, 0, 0.01, 0);
        }
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {                    // le tresor se repand
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TAS, position(), 1.3F, deathTicks() + 40, 0, 0.0)
                    .facing(random.nextFloat() * 360));
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.9;
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.BOIS), getX(), getY() + 0.4, getZ(), 28, w, 0.3, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.OR), getX(), getY() + 0.4, getZ(), 20, w, 0.3, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E5040), getX(), getY() + 0.2, getZ(), 16, w, 0.1, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_MAL_COINS.get(), getSoundSource(), 1.0F, 0.85F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return CrypteMobs.SND_MAL_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CrypteMobs.SND_MAL_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CrypteMobs.SND_MAL_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CrypteMobs.SND_MAL_STEP.get(), 0.55F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 1.8;
    }

    @Override
    protected double chaseSpeed() {
        return 1.1;
    }
}
