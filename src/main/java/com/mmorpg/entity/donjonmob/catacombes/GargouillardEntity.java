package com.mmorpg.entity.donjonmob.catacombes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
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

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Gargouillard : gargouille de pierre des Catacombes, descendue des corniches de la cathedrale engloutie. Lourde, blindee
 * de pierre, elle bondit sur sa proie et crache l'eau croupie des toits.
 * <ul>
 *   <li>Griffes (1,0 s, frappes 0,45 puis 0,65 s) : se dresse et lacere de la droite puis de la gauche (2,8 blocs).</li>
 *   <li>Bond (1,5 s, reception 0,95 s) : se tasse, deploie les ailes et saute sur sa cible (jusqu'a 8 blocs) ; la dalle
 *       eclate a la reception (cercle annonce des le saut) : degats, projete en l'air.</li>
 *   <li>Gargouille (1,6 s, jet 0,6 a 1,2 s) : vomit un long jet d'eau croupie sur la cible ; il y laisse une mare qui
 *       ralentit et empoisonne.</li>
 * </ul>
 */
public class GargouillardEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.7F;
    /** Aspects : griffe, envol, dalle qui eclate, jet d'eau croupie, mare croupie, eboulement (mort). */
    public static final int STYLE_GRIFFE = 410, STYLE_ENVOL = 411, STYLE_CRATERE = 412, STYLE_JET = 413, STYLE_FLAQUE = 414, STYLE_EBOULE = 415;
    private static final int SECOND = 13, LEAP_START = 9, SPEW_END = 24;
    private static final float CRATER_R = 2.6F, POOL_R = 1.7F;
    private int griffeCooldown = 10, bondCooldown = 40, gargouilleCooldown = 50;
    private @Nullable Vec3 leapFrom, leapTo;

    public GargouillardEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gargouillard", GargouillardAnims.LENGTH_TICKS, GargouillardAnims.STRIKE_TICKS);
        this.xpReward = 18;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (bondCooldown <= 0 && d > 3.5 && d < 9.0) return GargouillardAnims.BOND;
        if (griffeCooldown <= 0 && d < 3.0) return GargouillardAnims.GRIFFES;
        if (gargouilleCooldown <= 0 && d > 2.5 && d < 9.0) return GargouillardAnims.GARGOUILLE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case GargouillardAnims.BOND -> {
                bondCooldown = 140 + random.nextInt(60);
                leapFrom = null;
                leapTo = null;
                sound(CatacombesMobs.SND_GAR_GROWL.get(), 1.4F, 0.9F + random.nextFloat() * 0.1F);
            }
            case GargouillardAnims.GARGOUILLE -> {
                gargouilleCooldown = 110 + random.nextInt(50);
                sound(CatacombesMobs.SND_GAR_GROWL.get(), 1.2F, 0.8F);
            }
            default -> {
                griffeCooldown = 34 + random.nextInt(16);
                sound(CatacombesMobs.SND_GAR_GROWL.get(), 1.1F, 1.05F + random.nextFloat() * 0.1F);
            }
        }
        griffeCooldown = Math.max(griffeCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == GargouillardAnims.BOND ? (beforeStrike ? 14.0F : 0.0F) : beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case GargouillardAnims.GRIFFES -> {
                if (tick == SECOND) claw(level, -1);
            }
            case GargouillardAnims.BOND -> leap(level, tick, target);
            case GargouillardAnims.GARGOUILLE -> {
                int s = strikeTick(anim);
                if (tick > s && tick < SPEW_END && (tick - s) % 4 == 0) {
                    Vec3 m = mouth();
                    level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.EAU), m.x, m.y, m.z, 4, 0.1, 0.1, 0.1, 0.05);
                }
            }
            default -> {
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case GargouillardAnims.GRIFFES -> claw(level, 1);
            case GargouillardAnims.BOND -> land(level);
            case GargouillardAnims.GARGOUILLE -> spew(level, target);
            default -> {
            }
        }
    }

    /** Une patte : arc de griffes de pierre devant lui ; side 1 = droite, -1 = gauche. */
    private void claw(ServerLevel level, int side) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GRIFFE, local(1.0F, 0.7, 0.85, 0.0), 1.7F, 7, side > 0 ? 0 : 1, 0.0)
                .facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.8, 0.45)) {
            if (!hit(e, 0.7)) continue;
            any = true;
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), at.x, at.y, at.z, 6, 0.2, 0.2, 0.2, 0.04);
        }
        sound(any ? CatacombesMobs.SND_GAR_REND.get() : CatacombesMobs.SND_GAR_SLASH.get(), 1.3F, 0.95F + random.nextFloat() * 0.12F);
    }

    /** Bond : choisit son point de chute a la detente (cercle annonce), puis vol en cloche jusqu'a la reception. */
    private void leap(ServerLevel level, int tick, @Nullable LivingEntity target) {
        int strike = strikeTick(GargouillardAnims.BOND);
        if (tick == LEAP_START) {
            leapFrom = position();
            Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            Vec3 dir = aim.subtract(position()).multiply(1, 0, 1);
            double far = Math.min(8.0, dir.length());
            dir = dir.lengthSqr() < 1e-3 ? forward(1.0F) : dir.normalize();
            leapTo = ground(level, position().add(dir.scale(Math.max(0.0, far - 1.0))).add(0, 0.5, 0));
            sound(CatacombesMobs.SND_GAR_LEAP.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
            sound(CatacombesMobs.SND_GAR_WINGS.get(), 1.3F, 0.9F + random.nextFloat() * 0.1F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ENVOL, position(), 1.4F, 14, 0, 0.0).facing(getYRot()));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CRATERE, leapTo, CRATER_R, strike - LEAP_START + 30, strike - LEAP_START, 1.1)
                    .effects(0.55, 30).facing(getYRot()));
            level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), getX(), getY() + 0.1, getZ(), 10, 0.6, 0.05, 0.6, 0.04);
        }
        if (tick == LEAP_START + 5) sound(CatacombesMobs.SND_GAR_WINGS.get(), 1.2F, 1.0F);
        if (leapFrom != null && leapTo != null && tick > LEAP_START && tick <= strike) {
            float u = (tick - LEAP_START) / (float) (strike - LEAP_START);
            Vec3 at = leapFrom.lerp(leapTo, u).add(0, Math.sin(u * Math.PI) * 2.8, 0);
            move(MoverType.SELF, at.subtract(position()));
            setDeltaMovement(Vec3.ZERO);
        }
    }

    /** Reception : la dalle eclate (les degats viennent du cercle annonce), poussiere et gravats. */
    private void land(ServerLevel level) {
        Vec3 c = position();
        sound(CatacombesMobs.SND_GAR_SLAM.get(), 1.7F, 0.9F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), c.x, c.y + 0.1, c.z, 22, 1.2, 0.05, 1.2, 0.06);
        leapFrom = null;
        leapTo = null;
    }

    /** Gargouille : le jet part de la gueule et retombe sur la cible, ou il laisse une mare croupie. */
    private void spew(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 m = mouth();
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(6));
        Vec3 to = ground(level, aim.add(0, 0.5, 0));
        Vec3 d = to.subtract(m);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
        float dist = (float) Math.hypot(d.x, d.z);
        int drop = (int) Math.round(Math.max(0.0, m.y - to.y) * 10.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_JET, m, dist, SPEW_END - strikeTick(GargouillardAnims.GARGOUILLE) + 8, drop, 0.0)
                .facing(yaw));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, to, POOL_R, 120, 5, 0.25));
        sound(CatacombesMobs.SND_GAR_SPEW.get(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** La gueule (le goulot de plomb). */
    private Vec3 mouth() {
        return local(1.0F, 1.2, 0.85, 0.0);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_CRATERE && event == MobHazard.EV_STRIKE) {
            level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), h.getX(), h.getY() + 0.2, h.getZ(), 16, 1.0, 0.2, 1.0, 0.08);
            return;
        }
        if (h.style() != STYLE_FLAQUE || event != MobHazard.EV_PULSE) return;
        if (index == h.delay()) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), CatacombesMobs.SND_GAR_SPLASH.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
        }
        for (LivingEntity e : around(level, h.position(), POOL_R, 1.2)) {
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
        }
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (griffeCooldown > 0) griffeCooldown--;
        if (bondCooldown > 0) bondCooldown--;
        if (gargouilleCooldown > 0) gargouilleCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(16) == 0) {                                                      // l'eau goutte du goulot
            Vec3 c = local(1.0F, 1.0, 0.95, 0.0);
            level().addParticle(p(DungeonBossRegistry.DUST, CatacombesMobs.EAU), c.x, c.y, c.z, 0, -0.05, 0);
        }
        if (random.nextInt(14) == 0) {                                                      // les yeux luisent
            Vec3 c = local(1.0F, 1.2, 0.85, (random.nextBoolean() ? 1 : -1) * 0.16);
            level().addParticle(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), c.x, c.y, c.z, 0, 0.005, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_EBOULE, position(), 1.5F, 50, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), getX(), getY() + 0.4, getZ(), 24, w, 0.4, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), getX(), getY() + 0.8, getZ(), 8, w, 0.3, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? CatacombesMobs.SND_GAR_GROWL.get() : CatacombesMobs.SND_GAR_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 130;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CatacombesMobs.SND_GAR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CatacombesMobs.SND_GAR_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CatacombesMobs.SND_GAR_STEP.get(), 0.45F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }
}
