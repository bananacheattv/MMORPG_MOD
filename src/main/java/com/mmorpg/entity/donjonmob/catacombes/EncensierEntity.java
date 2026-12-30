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
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Encensier : pretre mort des Catacombes au masque d'or, soutien des morts de l'ossuaire.
 * <ul>
 *   <li>Balancier (1,4 s, frappe 0,6 s) : balaie l'encensoir en un large arc (3,4 blocs), enflamme brievement.</li>
 *   <li>Fumigation (1,4 s, nuee 0,7 s) : jette une nuee d'encens mortuaire sur la cible : elle aveugle et empoisonne
 *       tant qu'on y reste.</li>
 *   <li>Benediction noire (2,0 s, onde 1,0 s) : onde de cendre doree a 6 blocs (a sauter) qui brule les vivants et rend
 *       15 % de leur vie aux monstres alentour.</li>
 * </ul>
 */
public class EncensierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.65F;
    /** Aspects : arc de l'encensoir, nuee d'encens, onde de benediction, soin, encensoir eteint (mort). */
    public static final int STYLE_ARC = 440, STYLE_NUEE = 441, STYLE_BENIT = 442, STYLE_SOIN = 443, STYLE_CENDRE = 444;
    private static final float CLOUD_R = 2.2F, BLESS_R = 6.0F;
    private int balancierCooldown = 15, fumigationCooldown = 30, benedictionCooldown = 100;

    public EncensierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "encensier", EncensierAnims.LENGTH_TICKS, EncensierAnims.STRIKE_TICKS);
        this.xpReward = 22;
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (benedictionCooldown <= 0 && d < 7.0) return EncensierAnims.BENEDICTION;
        if (balancierCooldown <= 0 && d < 3.2) return EncensierAnims.BALANCIER;
        if (fumigationCooldown <= 0 && d > 3.0 && d < 11.0) return EncensierAnims.FUMIGATION;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case EncensierAnims.BENEDICTION -> benedictionCooldown = 220 + random.nextInt(80);
            case EncensierAnims.FUMIGATION -> fumigationCooldown = 130 + random.nextInt(50);
            default -> balancierCooldown = 36 + random.nextInt(16);
        }
        balancierCooldown = Math.max(balancierCooldown, 14);
        sound(CatacombesMobs.SND_ENC_PRAY.get(), 1.2F, anim == EncensierAnims.BENEDICTION ? 0.85F : 1.0F + random.nextFloat() * 0.1F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 3.0F;
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == EncensierAnims.BALANCIER && tick == 9) sound(CatacombesMobs.SND_ENC_SWING.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        if (anim == EncensierAnims.BENEDICTION && (tick == 9 || tick == 14)) sound(CatacombesMobs.SND_ENC_SWING.get(), 1.0F, 1.2F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case EncensierAnims.BALANCIER -> swing(level);
            case EncensierAnims.FUMIGATION -> fumigate(level, target);
            case EncensierAnims.BENEDICTION -> bless(level);
            default -> {
            }
        }
    }

    private void swing(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, local(1.0F, 0.2, 1.0, 0.0), 2.8F, 9, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 3.4, 0.2)) {
            if (!hit(e, 0.9)) continue;
            knock(e, position(), 0.5, 0.2);
            e.igniteForSeconds(2.0F);
            sound(CatacombesMobs.SND_ENC_HIT.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.6, 0);
            level.sendParticles(p(DungeonBossRegistry.GLINT, CatacombesMobs.BRAISE), at.x, at.y, at.z, 10, 0.25, 0.25, 0.25, 0.08);
        }
    }

    private void fumigate(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 aim = ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(6)));
        sound(CatacombesMobs.SND_ENC_SMOKE.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_NUEE, aim, CLOUD_R, 110, 8, 0.25).facing(getYRot()));
    }

    private void bless(ServerLevel level) {
        Vec3 c = ground(level, position());
        sound(CatacombesMobs.SND_ENC_BLESS.get(), 1.8F, 0.95F + random.nextFloat() * 0.08F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_BENIT, c, BLESS_R, 34, 14, 0.9).effects(0.35, 30).facing(getYRot()));
        for (Monster ally : level.getEntitiesOfClass(Monster.class, getBoundingBox().inflate(BLESS_R, 2.0, BLESS_R), Monster::isAlive)) {
            if (ally.getHealth() >= ally.getMaxHealth()) continue;
            ally.heal(ally.getMaxHealth() * 0.15F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SOIN, ally.position(), ally.getBbWidth(), 24, 0, 0.0));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_NUEE || event != MobHazard.EV_PULSE) return;
        for (LivingEntity e : around(level, h.position(), CLOUD_R, 1.6)) {
            if (!(e instanceof Player)) continue;
            e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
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
        if (balancierCooldown > 0) balancierCooldown--;
        if (fumigationCooldown > 0) fumigationCooldown--;
        if (benedictionCooldown > 0) benedictionCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {                                                       // l'encensoir fume
            Vec3 c = local(1.0F, 0.45, 0.5, 0.3);
            level().addParticle(p(DungeonBossRegistry.DUST, 0xB4ACA4), c.x, c.y, c.z, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CENDRE, ground(level, position()), 1.2F, 60, 0, 0.0).facing(getYRot()));
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return random.nextInt(3) == 0 ? CatacombesMobs.SND_ENC_AMBIENT.get() : CatacombesMobs.SND_ENC_PRAY.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 130;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CatacombesMobs.SND_ENC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CatacombesMobs.SND_ENC_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CatacombesMobs.SND_ENC_STEP.get(), 0.45F, 0.9F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 5.0;
    }
}
