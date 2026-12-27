package com.mmorpg.entity.donjonmob.mine;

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
import net.minecraft.world.entity.Entity;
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
 * Drusier : araignee des geodes de la Mine d'Amethyste. Tireuse : elle garde ses distances (7 blocs) et recule si on la
 * serre.
 * <ul>
 *   <li>Morsure (0,8 s, frappe 0,38 s) : se cabre et plonge, crochets en avant (1,8 bloc) ; ralentit.</li>
 *   <li>Salve (1,3 s, tir 0,62 s) : redresse sa geode vers la cible, l'ouvre et tire trois eclats en eventail qui
 *       corrigent un peu leur course.</li>
 *   <li>Toile (1,4 s, crachat 0,7 s) : fouette l'abdomen et lance en cloche une boule de fils de cristal ; la ou elle tombe,
 *       une toile colle au sol 6 s (ralentit fort, petits degats).</li>
 *   <li>Bond (1,0 s, saut 0,3 s) : quand on la serre, bondit 4,5 blocs en arriere ; une druse jaillit la ou elle etait.</li>
 * </ul>
 */
public class DrusierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.5F;
    /** Aspects : eclat (tir), boule de toile (tir), toile au sol, druse qui jaillit. */
    public static final int STYLE_ECLAT = 120, STYLE_BOULE = 121, STYLE_TOILE = 122, STYLE_DRUSE = 123;
    private int morsureCooldown = 10, salveCooldown = 20, toileCooldown = 70, bondCooldown = 40;
    private Vec3 leap = Vec3.ZERO;

    public DrusierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "drusier", DrusierAnims.LENGTH_TICKS, DrusierAnims.STRIKE_TICKS);
        this.xpReward = 9;
    }

    /** Sommet de la geode (d'ou partent les eclats) une fois redressee. */
    private Vec3 geode() {
        return local(1.0F, -0.15, 1.0, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (bondCooldown <= 0 && d < 3.0) return DrusierAnims.BOND;
        if (morsureCooldown <= 0 && d < 2.0) return DrusierAnims.MORSURE;
        if (toileCooldown <= 0 && d > 3.0 && d < 12.0) return DrusierAnims.TOILE;
        if (salveCooldown <= 0 && d > 3.5 && d < 15.0) return DrusierAnims.SALVE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case DrusierAnims.SALVE -> {
                salveCooldown = 50 + random.nextInt(25);
                soundVar(MineMobs.SND_DRU_OPEN.get(), 1.0F);
            }
            case DrusierAnims.TOILE -> {
                toileCooldown = 150 + random.nextInt(60);
                salveCooldown = Math.max(salveCooldown, 30);
            }
            case DrusierAnims.BOND -> {
                bondCooldown = 110 + random.nextInt(40);
                Vec3 away = position().subtract(target.position()).multiply(1, 0, 1);
                if (away.lengthSqr() < 1e-4) away = forward(1.0F).scale(-1);
                leap = away.normalize();
            }
            default -> {
                morsureCooldown = 20 + random.nextInt(10);
                soundVar(MineMobs.SND_DRU_HURT.get(), 0.7F);
            }
        }
        morsureCooldown = Math.max(morsureCooldown, 8);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == DrusierAnims.BOND) return 0.0F;
        return beforeStrike ? 16.0F : 5.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack == DrusierAnims.BOND;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == DrusierAnims.BOND && tick > strikeTick(anim) && tick <= strikeTick(anim) + 7) {    // le saut : 4,5 blocs en cloche
            int k = tick - strikeTick(anim);
            double up = k <= 3 ? 0.32 : -0.3;
            move(MoverType.SELF, new Vec3(leap.x * 0.64, up, leap.z * 0.64));
            setDeltaMovement(Vec3.ZERO);
            if (k == 7) {
                sound(MineMobs.SND_DRU_LEAP.get(), 0.9F, 0.8F);
                level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.05, getZ(), 12, 0.5, 0.03, 0.5, 0.03);
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case DrusierAnims.MORSURE -> {
                Vec3 m = local(1.0F, 0.95, 0.2, 0.0);
                sound(MineMobs.SND_DRU_BITE.get(), 1.1F, 1.0F + random.nextFloat() * 0.15F);
                level.sendParticles(p(DungeonBossRegistry.SPARK, MineMobs.PALE), m.x, m.y, m.z, 4, 0.12, 0.1, 0.12, 0.0);
                for (LivingEntity e : cone(level, 1.9, 0.45)) {
                    if (hit(e, 0.9)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
                }
            }
            case DrusierAnims.SALVE -> salve(level, target);
            case DrusierAnims.TOILE -> toile(level, target);
            case DrusierAnims.BOND -> {
                sound(MineMobs.SND_DRU_LEAP.get(), 1.0F, 1.05F);
                level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.05, getZ(), 10, 0.4, 0.03, 0.4, 0.03);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_DRUSE, position(), 1.5F, 12 + 40, 12, 0.9).effects(0.45, 20));
            }
            default -> {
            }
        }
    }

    private void salve(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = geode();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
        Vec3 dir = aim.subtract(from).normalize();
        sound(MineMobs.SND_DRU_SHOT.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), from.x, from.y, from.z, 10, 0.2, 0.2, 0.2, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), from.x, from.y, from.z, 4, 0.15, 0.15, 0.15, 0.0);
        for (int i = -1; i <= 1; i++) {
            Vec3 v = dir.yRot(i * 0.21F).scale(0.72);
            MobShot.fire(level, this, STYLE_ECLAT, from.add(v.scale(0.5)), v, 0.6, 0.0F, 40).homing(target, 0.015F);
        }
    }

    private void toile(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = local(1.0F, 0.1, 1.05, 0.0);
        Vec3 to = target != null ? target.position().add(target.getDeltaMovement().multiply(10, 0, 10)) : position().add(forward(1.0F).scale(6));
        sound(MineMobs.SND_DRU_SPIT.get(), 1.2F, 1.0F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.QUARTZ), from.x, from.y, from.z, 6, 0.15, 0.15, 0.15, 0.02);
        MobShot.fire(level, this, STYLE_BOULE, from, MobShot.lob(from, to, 0.05F, 18), 0.3, 0.05F, 40);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() == STYLE_BOULE) {                                               // la toile se tend la ou la boule tombe
            Vec3 g = ground(level, at);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TOILE, g, 2.2F, 120, 0, 0.15).effects(0.0, 40));
            level.playSound(null, g.x, g.y, g.z, MineMobs.SND_DRU_WEB.get(), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.QUARTZ), g.x, g.y + 0.2, g.z, 12, 0.8, 0.1, 0.8, 0.02);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.QUARTZ), g.x, g.y + 0.2, g.z, 8, 0.4, 0.1, 0.4, 0.1);
            return;
        }
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), at.x, at.y, at.z, 6, 0.12, 0.12, 0.12, 0.12);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), at.x, at.y, at.z, 2, 0.1, 0.1, 0.1, 0.0);
        level.playSound(null, at.x, at.y, at.z, MineMobs.SND_DRU_IMPACT.get(), getSoundSource(), 0.8F, 0.95F + random.nextFloat() * 0.2F);
    }

    /** Pose un point sur le sol (jusqu'a 4 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event == MobHazard.EV_STRIKE && h.style() == STYLE_DRUSE) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), MineMobs.SND_PIC_CRYSTALS.get(), getSoundSource(), 1.1F, 1.1F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), h.getX(), h.getY() + 0.3, h.getZ(), 14, 0.5, 0.3, 0.5, 0.16);
            level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), h.getX(), h.getY() + 0.1, h.getZ(), 12, 0.8, 0.05, 0.8, 0.03);
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (morsureCooldown > 0) morsureCooldown--;
        if (salveCooldown > 0) salveCooldown--;
        if (toileCooldown > 0) toileCooldown--;
        if (bondCooldown > 0) bondCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        int a = clientAttack();
        if (a == DrusierAnims.SALVE) {                                                   // la geode ouverte luit et aspire la lumiere
            float ms = animMillis(a);
            if (ms > 250 && ms < 620) {
                Vec3 g = geode();
                double ox = (random.nextFloat() - 0.5) * 1.2, oy = random.nextFloat() * 0.5, oz = (random.nextFloat() - 0.5) * 1.2;
                l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), g.x + ox, g.y + oy, g.z + oz, -ox * 0.12, -oy * 0.12, -oz * 0.12);
            }
        } else if (a == DrusierAnims.TOILE) {
            float ms = animMillis(a);
            if (ms > 300 && ms < 700 && random.nextInt(2) == 0) {
                Vec3 f = local(1.0F, -0.75, 0.4, 0.0);
                l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.QUARTZ), f.x, f.y, f.z, 0, 0.02, 0);
            }
        } else if (random.nextInt(12) == 0) {                                            // la fente de la geode luit
            Vec3 b = local(1.0F, -0.45 - random.nextFloat() * 0.3, 0.62, (random.nextFloat() - 0.5) * 0.1);
            l.addParticle(p(DungeonBossRegistry.SPARK, MineMobs.AME), b.x, b.y, b.z, 0, 0.01, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 16 && random.nextInt(3) == 0)
            level().addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), getX() + (random.nextFloat() - 0.5) * 0.6, getY() + 0.4,
                    getZ() + (random.nextFloat() - 0.5) * 0.6, 0, 0.02, 0);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), getX(), getY() + 0.3, getZ(), 22, w, 0.2, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), getX(), getY() + 0.3, getZ(), 16, w, 0.2, w, 0.14);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), getX(), getY() + 0.4, getZ(), 8, w, 0.3, w, 0.01);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.1, getZ(), 14, w, 0.1, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), MineMobs.SND_DRU_IMPACT.get(), getSoundSource(), 1.0F, 0.75F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return MineMobs.SND_DRU_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return MineMobs.SND_DRU_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return MineMobs.SND_DRU_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(MineMobs.SND_DRU_STEP.get(), 0.4F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected double minRange() {
        return 3.5;
    }

    @Override
    protected double chaseSpeed() {
        return 1.15;
    }
}
