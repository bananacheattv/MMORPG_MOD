package com.mmorpg.entity.donjonmob.catacombes;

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
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Flagellant : penitent enchaine des Catacombes, cagoule de toile de sac aux yeux de braise, torse nu lacere, un boulet rive
 * a la cheville. Fouet a chainettes dans une main, chaine a grappin dans l'autre.
 * <ul>
 *   <li>Flagellation (1,1 s, coups 0,45 puis 0,7 s) : abat le fouet en diagonale puis revers a plat (2,9 blocs).</li>
 *   <li>Chaine (1,4 s, lancer 0,6 s) : fait tournoyer sa chaine et lance le grappin (tir rapide, esquivable) ; s'il accroche,
 *       la chaine ramene la proie a ses pieds et l'entrave.</li>
 *   <li>Penitence (1,8 s, chaines 1,0 s) : tombe a genoux et se fouette trois fois ; le sceau de penitence se fend sous lui
 *       des le premier coup, puis des chaines jaillissent du sol tout autour : degats, projete, entrave.</li>
 * </ul>
 */
public class FlagellantEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.75F;
    /** Aspects : coup de fouet, grappin en vol, rappel de la chaine, sceau et chaines du sol, flaque de sang (mort). */
    public static final int STYLE_FOUET = 420, STYLE_GRAPPIN = 421, STYLE_RAPPEL = 422, STYLE_PENITENCE = 423, STYLE_SANG = 424;
    /** Vitesse du grappin lance (blocs par tick). */
    public static final float HOOK_SPEED = 0.95F;
    private static final int SECOND = 14, FIRST_LASH = 11, LASH_GAP = 4;
    private static final float SEAL_R = 3.6F;
    private int fouetCooldown = 10, chaineCooldown = 40, penitenceCooldown = 70;

    public FlagellantEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "flagellant", FlagellantAnims.LENGTH_TICKS, FlagellantAnims.STRIKE_TICKS);
        this.xpReward = 18;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (penitenceCooldown <= 0 && d < 3.4) return FlagellantAnims.PENITENCE;
        if (chaineCooldown <= 0 && d > 4.0 && d < 11.0) return FlagellantAnims.CHAINE;
        if (fouetCooldown <= 0 && d < 3.0) return FlagellantAnims.FLAGELLATION;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FlagellantAnims.CHAINE -> {
                chaineCooldown = 120 + random.nextInt(50);
                sound(CatacombesMobs.SND_FLG_CHAIN.get(), 1.2F, 0.9F + random.nextFloat() * 0.1F);
            }
            case FlagellantAnims.PENITENCE -> {
                penitenceCooldown = 160 + random.nextInt(60);
                sound(CatacombesMobs.SND_FLG_KNEEL.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
            }
            default -> {
                fouetCooldown = 32 + random.nextInt(16);
                sound(CatacombesMobs.SND_FLG_PRAY.get(), 1.0F, 1.0F + random.nextFloat() * 0.1F);
            }
        }
        fouetCooldown = Math.max(fouetCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == FlagellantAnims.PENITENCE ? 0.0F : beforeStrike ? 12.0F : 4.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case FlagellantAnims.FLAGELLATION -> {
                if (tick == SECOND) lash(level, -1, 1.0);
                if (tick == 5 || tick == SECOND - 3) sound(CatacombesMobs.SND_FLG_WHIP.get(), 0.9F, 1.15F + random.nextFloat() * 0.1F);
            }
            case FlagellantAnims.CHAINE -> {
                if (tick == 3 || tick == 7) sound(CatacombesMobs.SND_FLG_WHIP.get(), 0.8F, 0.75F + random.nextFloat() * 0.1F);
            }
            case FlagellantAnims.PENITENCE -> {
                int k = tick - FIRST_LASH;
                if (k >= 0 && k <= 2 * LASH_GAP && k % LASH_GAP == 0) selfLash(level, k == 0);
            }
            default -> {
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FlagellantAnims.FLAGELLATION -> lash(level, 1, 0.8);
            case FlagellantAnims.CHAINE -> throwHook(level, target);
            case FlagellantAnims.PENITENCE -> {
                sound(CatacombesMobs.SND_FLG_BURST.get(), 1.7F, 0.9F + random.nextFloat() * 0.1F);
                level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), getX(), getY() + 0.2, getZ(), 24, SEAL_R * 0.5, 0.1, SEAL_R * 0.5, 0.05);
            }
            default -> {
            }
        }
    }

    /** Un coup de fouet : arc de chainettes devant lui (cote dans delay), sang si ca touche. */
    private void lash(ServerLevel level, int side, double mult) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FOUET, local(1.0F, 0.3, 1.0, 0.0), 2.2F, 7, side > 0 ? 0 : 1, 0.0)
                .facing(getYRot()));
        sound(CatacombesMobs.SND_FLG_WHIP.get(), 1.3F, 0.95F + random.nextFloat() * 0.12F);
        boolean any = false;
        for (LivingEntity e : cone(level, 2.9, 0.4)) {
            if (!hit(e, mult)) continue;
            any = true;
            if (side < 0) knock(e, position(), 0.35, 0.1);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.SANG), at.x, at.y, at.z, 8, 0.2, 0.2, 0.2, 0.05);
        }
        if (any) sound(CatacombesMobs.SND_FLG_REND.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    /** Main gauche, qui tient la chaine a grappin (bras tendu au lancer). */
    private Vec3 hand() {
        return local(1.0F, 0.6, 1.45, -0.3);
    }

    private void throwHook(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = hand();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).add(target.getDeltaMovement().multiply(3, 0, 3))
                : from.add(forward(1.0F).scale(10));
        Vec3 dir = aim.subtract(from).normalize();
        sound(CatacombesMobs.SND_FLG_CHAIN.get(), 1.5F, 1.0F + random.nextFloat() * 0.1F);
        MobShot.fire(level, this, STYLE_GRAPPIN, from, dir.scale(HOOK_SPEED), 1.0, 0.01F, 13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_GRAPPIN) return;
        Vec3 from = hand();
        Vec3 d = at.subtract(from);
        float yaw = (float) (Mth.atan2(-d.x, d.z) * Mth.RAD_TO_DEG);
        boolean caught = direct instanceof LivingEntity;
        int drop = (int) Math.round(Mth.clamp(from.y - at.y, -2.0, 3.0) * 10.0) + 40;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RAPPEL, from, (float) d.horizontalDistance(), 10, (caught ? 100 : 0) + drop, 0.0)
                .facing(yaw));
        level.playSound(null, at.x, at.y, at.z, CatacombesMobs.SND_FLG_CHAIN.get(), getSoundSource(), 1.1F, caught ? 0.85F : 1.1F);
        if (!(direct instanceof LivingEntity e)) {
            level.sendParticles(p(DungeonBossRegistry.SHARD, CatacombesMobs.PIERRE), at.x, at.y, at.z, 6, 0.15, 0.15, 0.15, 0.1);
            return;
        }
        level.playSound(null, at.x, at.y, at.z, CatacombesMobs.SND_FLG_HOOK.get(), getSoundSource(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.SANG), at.x, at.y, at.z, 10, 0.25, 0.25, 0.25, 0.05);
        Vec3 pull = position().subtract(e.position()).multiply(1, 0, 1);
        double len = pull.length();
        if (len > 1.6) {                                                                  // la chaine ramene la proie
            Vec3 v = pull.normalize().scale(Math.min(2.1, 0.45 + len * 0.18));
            e.setDeltaMovement(v.x, 0.3, v.z);
            e.needsSync = true;
        }
        e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
    }

    /** Penitence : il se fouette le dos ; au premier coup, le sceau se fend sous lui (les chaines jailliront au tick de frappe). */
    private void selfLash(ServerLevel level, boolean first) {
        Vec3 back = local(1.0F, -0.15, 0.95, 0.0);
        sound(CatacombesMobs.SND_FLG_WHIP.get(), 1.3F, 0.9F + random.nextFloat() * 0.15F);
        sound(CatacombesMobs.SND_FLG_REND.get(), 0.9F, 0.85F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.SANG), back.x, back.y, back.z, 10, 0.15, 0.1, 0.15, 0.06);
        if (first) {
            int wait = strikeTick(FlagellantAnims.PENITENCE) - FIRST_LASH;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_PENITENCE, ground(level, position()), SEAL_R, wait + 34, wait, 1.2)
                    .effects(0.5, 60).facing(getYRot()));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_PENITENCE || event != MobHazard.EV_STRIKE) return;
        for (LivingEntity e : around(level, h.position(), SEAL_R, 1.5)) {
            if (canHurt(this, e)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 2), this);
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
        if (fouetCooldown > 0) fouetCooldown--;
        if (chaineCooldown > 0) chaineCooldown--;
        if (penitenceCooldown > 0) penitenceCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(24) == 0) {                                                      // le dos saigne
            Vec3 c = local(1.0F, -0.15, 0.9 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.3);
            level().addParticle(p(DungeonBossRegistry.DUST, CatacombesMobs.SANG), c.x, c.y, c.z, 0, -0.04, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SANG, ground(level, position()), 1.3F, 60, 0, 0.0).facing(getYRot()));
        double w = getBbWidth() * 0.6;
        level.sendParticles(p(DungeonBossRegistry.DUST, CatacombesMobs.PIERRE), getX(), getY() + 0.3, getZ(), 16, w, 0.3, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.BRAISE), getX(), getY() + 0.5, getZ(), 6, w, 0.2, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? CatacombesMobs.SND_FLG_AMBIENT.get() : CatacombesMobs.SND_FLG_PRAY.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CatacombesMobs.SND_FLG_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CatacombesMobs.SND_FLG_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CatacombesMobs.SND_FLG_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 2.2;
    }
}
