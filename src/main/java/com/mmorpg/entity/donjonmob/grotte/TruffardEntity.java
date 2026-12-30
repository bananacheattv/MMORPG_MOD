package com.mmorpg.entity.donjonmob.grotte;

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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Truffard : sanglier truffier de la Grotte Mycelienne. Le mycelium a pris dans ses soies ; des truffes noires lui poussent
 * sur les flancs, une crete de soies de mycelium aux pointes vertes court sur son echine.
 * <ul>
 *   <li>Boutoir (1,1 s, coups 0,4 et 0,7 s) : hure basse, deux coups de defenses vers le haut (2,3 blocs) qui soulevent.</li>
 *   <li>Fouille (1,6 s, jet 1,05 s) : fouit la terre du groin puis releve la tete : trois truffes volent en cloche vers sa
 *       cible et crevent ou elles tombent en nuages puants (poison, nausee) ; on voit ou elles vont tomber.</li>
 *   <li>Herissement (1,6 s, frappe 1,0 s) : dresse sa crete, se tasse et se secoue : douze soies de mycelium partent en
 *       couronne a hauteur de jambe (on les saute ou on reste loin).</li>
 * </ul>
 */
public class TruffardEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.68F;
    /** Aspects : coup de defenses, terre fouie, truffe en vol, nuage puant, soie en vol, couronne du herissement. */
    public static final int STYLE_BOUTOIR = 260, STYLE_MOTTES = 261, STYLE_TRUFFE = 262, STYLE_PUANTEUR = 263, STYLE_SOIE = 264, STYLE_HERISSE = 265;
    private static final int SECOND_GORE = 14, QUILLS = 12;
    private static final float STINK = 1.9F;
    private int boutoirCooldown = 10, fouilleCooldown = 40, herisseCooldown = 70;

    public TruffardEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "truffard", TruffardAnims.LENGTH_TICKS, TruffardAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    /** Bout du groin (au sol pendant la fouille). */
    private Vec3 snout() {
        return local(1.0F, 1.4, 0.3, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (fouilleCooldown <= 0 && d > 4.0 && d < 11.0) return TruffardAnims.FOUILLE;
        if (herisseCooldown <= 0 && d < 3.5) return TruffardAnims.HERISSEMENT;
        if (boutoirCooldown <= 0 && d < 2.6) return TruffardAnims.BOUTOIR;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case TruffardAnims.FOUILLE -> {
                fouilleCooldown = 120 + random.nextInt(50);
                soundVar(GrotteMobs.SND_TRU_SNIFF.get(), 1.0F);
            }
            case TruffardAnims.HERISSEMENT -> {
                herisseCooldown = 150 + random.nextInt(60);
                sound(GrotteMobs.SND_TRU_BRISTLE.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            }
            default -> {
                boutoirCooldown = 30 + random.nextInt(14);
                soundVar(GrotteMobs.SND_TRU_GRUNT.get(), 1.0F);
            }
        }
        boutoirCooldown = Math.max(boutoirCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 12.0F : 3.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == TruffardAnims.BOUTOIR && tick == SECOND_GORE) gore(level, 1.0, -1);
        if (anim == TruffardAnims.FOUILLE && (tick == 5 || tick == 10 || tick == 15)) {            // trois coups de groin
            Vec3 g = ground(level, snout());
            sound(GrotteMobs.SND_TRU_DIG.get(), 1.1F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), g.x, g.y + 0.1, g.z, 10, 0.25, 0.05, 0.25, 0.05);
            level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.TERRE), g.x, g.y + 0.15, g.z, 6, 0.15, 0.1, 0.15, 0.14);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MOTTES, g, 0.8F, 18, 0, 0.0).facing(getYRot()));
        }
        if (anim == TruffardAnims.HERISSEMENT && tick == 8) soundVar(GrotteMobs.SND_TRU_GRUNT.get(), 1.0F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case TruffardAnims.BOUTOIR -> gore(level, 0.9, 1);
            case TruffardAnims.FOUILLE -> fling(level, target);
            case TruffardAnims.HERISSEMENT -> quills(level);
            default -> {
            }
        }
    }

    private void gore(ServerLevel level, double mult, int side) {
        Vec3 c = local(1.0F, 1.45, 0.65, 0.0);
        sound(GrotteMobs.SND_TRU_GORE.get(), 1.3F, 0.95F + random.nextFloat() * 0.12F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOUTOIR, c, 1.5F, 7, side > 0 ? 0 : 1, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), c.x, getY() + 0.1, c.z, 6, 0.3, 0.05, 0.3, 0.03);
        boolean any = false;
        for (LivingEntity e : cone(level, 2.6, 0.5)) {
            hit(e, mult);
            knock(e, position(), 0.35, 0.5);
            any = true;
        }
        if (any) sound(GrotteMobs.SND_TRU_HIT.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
    }

    private void fling(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = local(1.0F, 1.2, 1.05, 0.0);
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(7));
        Vec3 dir = aim.subtract(position()).multiply(1, 0, 1);
        if (dir.lengthSqr() < 1e-3) dir = forward(1.0F);
        dir = dir.normalize();
        Vec3 side = new Vec3(-dir.z, 0, dir.x);
        sound(GrotteMobs.SND_TRU_THROW.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), from.x, from.y, from.z, 14, 0.3, 0.2, 0.3, 0.08);
        level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.TERRE), from.x, from.y, from.z, 10, 0.2, 0.2, 0.2, 0.2);
        for (int k = -1; k <= 1; k++) {
            Vec3 to = aim.add(side.scale(k * 1.9)).add(dir.scale(k == 0 ? 0.3 : -0.6 + random.nextFloat() * 0.6));
            to = ground(level, to);
            int ticks = 15 + Math.abs(k) * 3;
            MobShot.fire(level, this, STYLE_TRUFFE, from, MobShot.lob(from, to, 0.06F, ticks), 0.0, 0.06F, ticks + 2);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_PUANTEUR, to, STINK, ticks + 70, ticks, 0.15));
        }
    }

    private void quills(ServerLevel level) {
        Vec3 c = position().add(0, 0.65, 0);
        sound(GrotteMobs.SND_TRU_QUILLS.get(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y + 0.5, c.z, 14, 0.5, 0.2, 0.5, 0.05);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.MYCELIUM), c.x, c.y + 0.4, c.z, 12, 0.5, 0.2, 0.5, 0.04);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_HERISSE, position(), 1.6F, 10, 0, 0.0));
        float base = getYRot() * Mth.DEG_TO_RAD;
        for (int i = 0; i < QUILLS; i++) {
            float a = base + i * Mth.TWO_PI / QUILLS;
            Vec3 v = new Vec3(-Mth.sin(a), 0.03, Mth.cos(a)).scale(0.75);
            MobShot.fire(level, this, STYLE_SOIE, c.add(v.scale(0.8)), v, 0.4, 0.008F, 13);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() == STYLE_SOIE && direct instanceof LivingEntity e) {
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), at.x, at.y, at.z, 4, 0.1, 0.1, 0.1, 0.02);
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 0), this);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_PUANTEUR || event != MobHazard.EV_PULSE) return;
        if (index == h.delay()) {                                                         // la truffe touche le sol et creve
            level.playSound(null, h.getX(), h.getY(), h.getZ(), GrotteMobs.SND_TRU_BURST.get(), getSoundSource(), 1.3F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, 0x2F2622), h.getX(), h.getY() + 0.2, h.getZ(), 10, 0.2, 0.1, 0.2, 0.15);
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), h.getX(), h.getY() + 0.4, h.getZ(), 18, 0.6, 0.3, 0.6, 0.04);
        } else {
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), h.getX(), h.getY() + 0.3, h.getZ(), 4, 1.0, 0.2, 1.0, 0.01);
        }
        for (LivingEntity e : around(level, h.position(), STINK, 1.6)) {
            if (!(e instanceof Player)) continue;
            e.addEffect(new MobEffectInstance(MobEffects.POISON, 45, 0), this);
            e.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 90, 0), this);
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

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (boutoirCooldown > 0) boutoirCooldown--;
        if (fouilleCooldown > 0) fouilleCooldown--;
        if (herisseCooldown > 0) herisseCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(7) == 0) {                                                     // les pointes de la crete luisent
            Vec3 c = local(1.0F, -0.2 + random.nextFloat() * 0.9, 0.95, 0.0);
            level().addParticle(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 0, 0.01, 0);
        }
        if (walkAnimation.isMoving() && random.nextInt(4) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), getX() + (random.nextFloat() - 0.5) * 0.8, getY() + 0.05,
                    getZ() + (random.nextFloat() - 0.5) * 0.8, 0, 0.01, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 14 && deathTime < 34 && random.nextInt(3) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), getX() + (random.nextFloat() - 0.5) * 1.2, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * 1.2, 0, 0.02, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.8;
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), getX(), getY() + 0.3, getZ(), 30, w, 0.2, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), getX(), getY() + 0.4, getZ(), 20, w, 0.3, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SHARD, 0x2F2622), getX(), getY() + 0.4, getZ(), 12, w, 0.2, w, 0.08);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 0.6, getZ(), 8, w, 0.3, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), GrotteMobs.SND_TRU_BURST.get(), getSoundSource(), 0.9F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GrotteMobs.SND_TRU_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GrotteMobs.SND_TRU_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GrotteMobs.SND_TRU_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GrotteMobs.SND_TRU_STEP.get(), 0.5F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.0;
    }

    @Override
    protected double chaseSpeed() {
        return 1.1;
    }
}
