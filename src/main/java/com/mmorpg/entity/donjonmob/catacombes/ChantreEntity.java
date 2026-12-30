package com.mmorpg.entity.donjonmob.catacombes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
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
 * Chantre : spectre chanteur des Catacombes, le maitre de chapelle de l'ossuaire qui n'a jamais cesse de chanter l'office
 * des morts. Il flotte, garde ses distances et frappe de la voix.
 * <ul>
 *   <li>Psaume (1,2 s, onde 0,6 s) : inspire, se jette en avant et chante a pleine voix : onde sonore en cone (6 blocs)
 *       qui renverse et affaiblit.</li>
 *   <li>Neumes (1,4 s, notes a 0,7 / 0,8 / 0,9 s) : tourne la page ; trois notes d'ame s'echappent du livre et
 *       poursuivent la cible.</li>
 *   <li>Requiem (2,0 s, hurlement 1,0 s) : bras au ciel, il tient la note ; trois visages de choristes morts sortent du sol
 *       autour de la cible (annonces 0,8 s) et hurlent : degats, lenteur, faiblesse.</li>
 * </ul>
 */
public class ChantreEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.56F;
    /** Aspects : onde du psaume, note d'ame (tir), note qui eclate, visage du choeur, portees du requiem, extinction. */
    public static final int STYLE_ONDE = 400, STYLE_NEUME = 401, STYLE_ECLAT = 402, STYLE_CHOEUR = 403, STYLE_REQUIEM = 404, STYLE_EXTINCTION = 405;
    private static final int[] NOTES = {14, 16, 18};
    private static final double PSALM_RANGE = 6.0;
    private static final float CHOIR_R = 1.3F;
    private int psaumeCooldown = 10, neumesCooldown = 30, requiemCooldown = 70;
    private @Nullable Vec3 choirAim;

    public ChantreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chantre", ChantreAnims.LENGTH_TICKS, ChantreAnims.STRIKE_TICKS);
        this.xpReward = 16;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (requiemCooldown <= 0 && d > 2.5 && d < 14.0) return ChantreAnims.REQUIEM;
        if (psaumeCooldown <= 0 && d < PSALM_RANGE - 1.0) return ChantreAnims.PSAUME;
        if (neumesCooldown <= 0 && d > 3.0 && d < 16.0) return ChantreAnims.NEUMES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case ChantreAnims.REQUIEM -> {
                requiemCooldown = 200 + random.nextInt(60);
                choirAim = target.position();
                sound(CatacombesMobs.SND_CHA_REQUIEM.get(), 1.8F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_REQUIEM, position(), 1.6F, 40, 0, 0.0).facing(getYRot()));
            }
            case ChantreAnims.NEUMES -> {
                neumesCooldown = 70 + random.nextInt(40);
                sound(CatacombesMobs.SND_CHA_PAGE.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            }
            default -> {
                psaumeCooldown = 60 + random.nextInt(30);
                sound(CatacombesMobs.SND_CHA_BREATH.get(), 1.3F, 1.0F);
            }
        }
        psaumeCooldown = Math.max(psaumeCooldown, 16);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 5.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == ChantreAnims.NEUMES) {
            for (int k = 0; k < NOTES.length; k++) {
                if (tick == NOTES[k]) note(level, target, k - 1);
            }
        } else if (anim == ChantreAnims.REQUIEM && tick == 4) {
            choir(level, target);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ChantreAnims.PSAUME) psalm(level);
    }

    /** Psaume : l'onde part de la bouche, en cone devant lui ; renverse et affaiblit. */
    private void psalm(ServerLevel level) {
        Vec3 mouth = mouth();
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ONDE, mouth, (float) PSALM_RANGE, 18, 0, 0.0).facing(getYRot()));
        sound(CatacombesMobs.SND_CHA_PSALM.get(), 1.8F, 1.0F);
        sound(CatacombesMobs.SND_CHA_WAVE.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        for (LivingEntity e : cone(level, PSALM_RANGE, 0.62)) {
            if (!hit(e, 1.1)) continue;
            knock(e, position(), 1.1, 0.35);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), at.x, at.y, at.z, 8, 0.25, 0.3, 0.25, 0.05);
        }
    }

    /** La bouche du crane (point de depart de la voix). */
    private Vec3 mouth() {
        return local(1.0F, 0.45, 1.45, 0.0);
    }

    /** Une note d'ame : part du livre, monte puis poursuit la cible (k = -1, 0, 1 : a gauche, au-dessus, a droite). */
    private void note(ServerLevel level, @Nullable LivingEntity target, int k) {
        Vec3 book = local(1.0F, 0.55, 1.05, -0.12);
        Vec3 dir = forward(1.0F);
        Vec3 side = new Vec3(-dir.z, 0, dir.x);
        Vec3 v = dir.scale(0.12).add(side.scale(k * 0.16)).add(0, 0.16 + (k == 0 ? 0.06 : 0.0), 0);
        MobShot.fire(level, this, STYLE_NEUME, book.add(side.scale(k * 0.15)), v, 0.5, 0.0F, 70 + random.nextInt(10)).homing(target, 0.09F);
        sound(CatacombesMobs.SND_CHA_NOTE.get(), 1.3F, 0.9F + 0.12F * (k + 1));
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME_VIVE), book.x, book.y + 0.1, book.z, 5, 0.1, 0.1, 0.1, 0.03);
    }

    /** Requiem : trois visages de choristes morts sortent du sol autour de la cible, hurlent au tick de frappe. */
    private void choir(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 aim = target != null ? target.position() : choirAim != null ? choirAim : position().add(forward(1.0F).scale(6));
        Vec3 dir = aim.subtract(position()).multiply(1, 0, 1);
        if (dir.lengthSqr() < 1e-3) dir = forward(1.0F);
        double base = Math.atan2(dir.z, dir.x) + Math.PI;
        int delay = strikeTick(ChantreAnims.REQUIEM) - 4;
        for (int i = 0; i < 3; i++) {
            double a = base + i * (Math.PI * 2 / 3);
            Vec3 at = ground(level, aim.add(Math.cos(a) * 1.6, 0, Math.sin(a) * 1.6));
            float yaw = (float) Math.toDegrees(Math.atan2(-(aim.x - at.x), aim.z - at.z));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CHOEUR, at, CHOIR_R, delay + 24, delay + i, 0.6)
                    .effects(0.0, 50).facing(yaw));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_NEUME) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.8F, 12, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, CatacombesMobs.SND_CHA_HIT.get(), getSoundSource(), 1.2F, 0.9F + random.nextFloat() * 0.25F);
        if (direct instanceof LivingEntity e) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_CHOEUR || event != MobHazard.EV_STRIKE) return;
        level.playSound(null, h.getX(), h.getY(), h.getZ(), CatacombesMobs.SND_CHA_SCREAM.get(), getSoundSource(), 1.5F, 0.9F + random.nextFloat() * 0.2F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), h.getX(), h.getY() + 1.0, h.getZ(), 10, 0.4, 0.5, 0.4, 0.05);
        for (LivingEntity e : around(level, h.position(), CHOIR_R + 0.4, 2.5)) {
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0), this);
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
        if (psaumeCooldown > 0) psaumeCooldown--;
        if (neumesCooldown > 0) neumesCooldown--;
        if (requiemCooldown > 0) requiemCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {                                                       // la brume d'ame s'effiloche sous la soutane
            Vec3 c = position().add((random.nextDouble() - 0.5) * 0.4, 0.2 + random.nextDouble() * 0.3, (random.nextDouble() - 0.5) * 0.4);
            level().addParticle(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), c.x, c.y, c.z, 0, -0.01, 0);
        }
        if (random.nextInt(14) == 0) {                                                      // les orbites luisent
            Vec3 c = local(1.0F, 0.3, 1.6, (random.nextBoolean() ? 1 : -1) * 0.07);
            level().addParticle(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME_VIVE), c.x, c.y, c.z, 0, 0.005, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_EXTINCTION, position(), 1.2F, 50, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.AME), getX(), getY() + 0.6, getZ(), 18, 0.35, 0.5, 0.35, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.OS), getX(), getY() + 0.3, getZ(), 8, 0.4, 0.2, 0.4, 0.03);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? CatacombesMobs.SND_CHA_AMBIENT.get() : CatacombesMobs.SND_CHA_CHANT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 110;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CatacombesMobs.SND_CHA_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CatacombesMobs.SND_CHA_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CatacombesMobs.SND_CHA_FLOAT.get(), 0.3F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 5.5;
    }
}
