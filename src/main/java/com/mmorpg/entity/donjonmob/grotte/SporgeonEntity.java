package com.mmorpg.entity.donjonmob.grotte;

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
 * Sporgeon : brute champignon de la Grotte Mycelienne. Marche sur les poings comme un grand singe, coiffe d'un large chapeau
 * bleu-vert aux taches luisantes, des consoles d'amadou aux epaules et aux poings.
 * <ul>
 *   <li>Martelement (1,4 s, frappe 0,65 s) : joint les poings au-dessus du chapeau et les abat devant lui (cone de 2,8 blocs) ;
 *       le sol eclate et, un instant plus tard, des champignons jaillissent en couronne autour du point d'impact (projettent).</li>
 *   <li>Ruee (1,8 s, depart 0,5 s) : baisse le chapeau, gratte le sol et charge au galop sur 6 blocs ; le premier qu'il
 *       percute est renverse loin et sonne ; il s'arrete contre un mur.</li>
 *   <li>Tambour (2 s, coups 0,55 / 0,85 / 1,15 s) : se dresse et se bat la poitrine ; a chaque coup une onde de spores part de
 *       lui (la derniere plus large) : il faut la sauter ; elle empoisonne et donne la nausee.</li>
 * </ul>
 */
public class SporgeonEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.6F;
    /** Aspects : sol eclate, couronne de champignons, poussiere de galop, choc de la ruee, onde de spores, nuage de mort. */
    public static final int STYLE_FISSURE = 250, STYLE_POUSSES = 251, STYLE_GALOP = 252, STYLE_CHOC = 253, STYLE_ONDE = 254, STYLE_NUAGE = 255;
    /** Coups du tambour (ticks de l'animation) ; le dernier est l'instant de frappe. */
    private static final int BEAT_1 = 11, BEAT_2 = 17;
    /** Fenetre de galop de la ruee (ticks de l'animation). */
    private static final int DASH_FROM = 10, DASH_TO = 27;
    private static final double DASH_SPEED = 0.4, CROWN = 2.6;
    private final Set<UUID> rammed = new HashSet<>();
    private boolean dashing;
    private int martelementCooldown = 10, rueeCooldown = 50, tambourCooldown = 80;

    public SporgeonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "sporgeon", SporgeonAnims.LENGTH_TICKS, SporgeonAnims.STRIKE_TICKS);
        this.xpReward = 16;
    }

    /** Point d'impact des poings au martelement. */
    private Vec3 fists() {
        return local(1.0F, 1.35, 0.0, 0.0);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (rueeCooldown <= 0 && d > 4.0 && d < 9.0) return SporgeonAnims.RUEE;
        if (tambourCooldown <= 0 && d < 4.5) return SporgeonAnims.TAMBOUR;
        if (martelementCooldown <= 0 && d < 3.0) return SporgeonAnims.MARTELEMENT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case SporgeonAnims.RUEE -> {
                rueeCooldown = 140 + random.nextInt(60);
                rammed.clear();
                soundVar(GrotteMobs.SND_SPG_GRUNT.get(), 1.2F);
            }
            case SporgeonAnims.TAMBOUR -> {
                tambourCooldown = 180 + random.nextInt(60);
                soundVar(GrotteMobs.SND_SPG_GRUNT.get(), 1.1F);
            }
            default -> {
                martelementCooldown = 36 + random.nextInt(16);
                sound(GrotteMobs.SND_SPG_RAISE.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
        martelementCooldown = Math.max(martelementCooldown, 18);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        if (attack == SporgeonAnims.RUEE) return beforeStrike ? 14.0F : (dashing ? 2.5F : 0.0F);
        return beforeStrike ? 8.0F : 0.0F;
    }

    @Override
    protected boolean movementLocked() {
        return dashing;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        switch (anim) {
            case SporgeonAnims.RUEE -> {
                if (tick == 6) {                                                         // il gratte le sol du poing
                    Vec3 g = local(1.0F, 0.9, 0.05, 0.6);
                    sound(GrotteMobs.SND_SPG_STEP.get(), 1.0F, 0.85F);
                    level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), g.x, g.y, g.z, 10, 0.25, 0.05, 0.25, 0.05);
                }
                if (tick >= DASH_FROM && tick <= DASH_TO && dashing) dash(level, tick);
                if (tick == DASH_TO + 1) dashing = false;
            }
            case SporgeonAnims.TAMBOUR -> {
                if (tick == BEAT_1) beat(level, 0, false);
                if (tick == BEAT_2) beat(level, 1, false);
                if (tick == 26) sound(GrotteMobs.SND_SPG_ROAR.get(), 1.7F, 0.92F + random.nextFloat() * 0.08F);
                if (tick >= 26 && tick <= 32 && tick % 2 == 0) {                         // le chapeau tremble : spores qui pleuvent
                    Vec3 c = position().add(0, 2.2, 0);
                    level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), c.x, c.y, c.z, 12, 0.7, 0.15, 0.7, 0.02);
                    level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 4, 0.8, 0.2, 0.8, 0.01);
                }
            }
            default -> {
                if (tick == 6) sound(GrotteMobs.SND_SPG_GRUNT.get(), 1.0F, 0.85F);
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case SporgeonAnims.MARTELEMENT -> slam(level);
            case SporgeonAnims.RUEE -> {
                dashing = true;
                sound(GrotteMobs.SND_SPG_CHARGE.get(), 1.6F, 0.95F + random.nextFloat() * 0.08F);
            }
            case SporgeonAnims.TAMBOUR -> beat(level, 2, true);
            default -> {
            }
        }
    }

    private void slam(ServerLevel level) {
        Vec3 g = ground(level, fists());
        sound(GrotteMobs.SND_SPG_SLAM.get(), 1.7F, 0.9F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), g.x, g.y + 0.1, g.z, 26, 0.6, 0.05, 0.6, 0.06);
        level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.TERRE), g.x, g.y + 0.1, g.z, 16, 0.4, 0.1, 0.4, 0.16);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), g.x, g.y + 0.3, g.z, 14, 0.5, 0.2, 0.5, 0.04);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FISSURE, g, 1.9F, 70, 0, 0.0).facing(getYRot()));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_POUSSES, g, (float) CROWN, 34, 7, 0.6).effects(0.6, 20));
        for (LivingEntity e : cone(level, 2.8, 0.4)) {
            hit(e, 1.25);
            knock(e, position(), 0.5, 0.3);
        }
    }

    private void dash(ServerLevel level, int tick) {
        Vec3 f = forward(1.0F);
        move(MoverType.SELF, new Vec3(f.x * DASH_SPEED, -0.08, f.z * DASH_SPEED));
        if (tick % 2 == 0) {
            Vec3 b = position();
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GALOP, b, 1.0F, 22, 0, 0.0).facing(getYRot()));
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), b.x, b.y + 0.1, b.z, 6, 0.4, 0.05, 0.4, 0.03);
            if (tick % 4 == 0) level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), b.x, b.y + 1.6, b.z, 4, 0.5, 0.2, 0.5, 0.02);
        }
        if (horizontalCollision && tick > DASH_FROM + 1) {                                 // contre un mur : il s'arrete net
            dashing = false;
            Vec3 c = local(1.0F, 0.9, 1.0, 0.0);
            sound(GrotteMobs.SND_SPG_RAM.get(), 1.3F, 0.8F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.TERRE), c.x, c.y, c.z, 14, 0.4, 0.4, 0.4, 0.15);
            return;
        }
        Vec3 c = local(1.0F, 0.95, 1.0, 0.0);
        for (LivingEntity e : around(level, c, 1.25, 2.2)) {
            if (!rammed.add(e.getUUID())) continue;
            hit(e, 1.15);
            knock(e, position(), 1.7, 0.55);
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 2), this);
            sound(GrotteMobs.SND_SPG_RAM.get(), 1.6F, 0.9F + random.nextFloat() * 0.1F);
            Vec3 at = e.position().add(0, e.getBbHeight() * 0.5, 0);
            level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.CHAIR), at.x, at.y, at.z, 10, 0.3, 0.3, 0.3, 0.15);
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), at.x, at.y, at.z, 12, 0.4, 0.4, 0.4, 0.05);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 1.4F, 9, 0, 0.0).facing(getYRot()));
            dashing = false;                                                              // il s'arrete sur sa proie
        }
    }

    private void beat(ServerLevel level, int k, boolean last) {
        Vec3 chest = local(1.0F, 0.45, 1.35, 0.0);
        sound(GrotteMobs.SND_SPG_DRUM.get(), last ? 1.8F : 1.4F, last ? 0.85F : 0.95F + random.nextFloat() * 0.08F);
        sound(GrotteMobs.SND_SPG_SPORES.get(), last ? 1.4F : 0.9F, 0.95F + k * 0.05F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), chest.x, chest.y, chest.z, last ? 30 : 14, 0.4, 0.3, 0.4, 0.06);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), chest.x, chest.y, chest.z, last ? 10 : 4, 0.5, 0.3, 0.5, 0.02);
        float radius = last ? 6.0F : 3.6F;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_ONDE, position(), radius, last ? 24 : 16, last ? 14 : 9, last ? 0.6 : 0.3)
                .effects(last ? 0.35 : 0.15, 25));
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_POUSSES && event == MobHazard.EV_STRIKE) {                // la couronne de champignons jaillit
            level.playSound(null, h.getX(), h.getY(), h.getZ(), GrotteMobs.SND_SPG_SPROUT.get(), getSoundSource(), 1.5F, 0.9F + random.nextFloat() * 0.15F);
            for (int i = 0; i < 9; i++) {
                float a = i / 9.0F * Mth.TWO_PI;
                double x = h.getX() + Mth.cos(a) * CROWN * 0.8, z = h.getZ() + Mth.sin(a) * CROWN * 0.8;
                level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), x, h.getY() + 0.1, z, 3, 0.15, 0.05, 0.15, 0.06);
                level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), x, h.getY() + 0.6, z, 2, 0.15, 0.2, 0.15, 0.02);
            }
        } else if (h.style() == STYLE_ONDE && event == MobHazard.EV_STRIKE) {
            double r = h.radius() * Math.min(1.0, index / (double) Math.max(1, h.delay()));
            for (int k = 0; k < 8; k++) {
                float a = random.nextFloat() * Mth.TWO_PI;
                level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), h.getX() + Mth.cos(a) * r, h.getY() + 0.25, h.getZ() + Mth.sin(a) * r, 1, 0.1,
                        0.05, 0.1, 0.01);
            }
            for (LivingEntity e : around(level, h.position(), r + 0.4, 1.4)) {
                double dist = Math.hypot(e.getX() - h.getX(), e.getZ() - h.getZ());
                if (dist > r - 1.1 && e instanceof Player) {
                    e.addEffect(new MobEffectInstance(MobEffects.POISON, 50, 0), this);
                    e.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 80, 0), this);
                }
            }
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
        if (martelementCooldown > 0) martelementCooldown--;
        if (rueeCooldown > 0) rueeCooldown--;
        if (tambourCooldown > 0) tambourCooldown--;
        if (attack != SporgeonAnims.RUEE) dashing = false;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (random.nextInt(4) == 0) {                                                     // des spores tombent du bord du chapeau
            float a = random.nextFloat() * Mth.TWO_PI;
            Vec3 c = local(1.0F, 0.45 + Mth.sin(a) * 0.55, 1.55, Mth.cos(a) * 0.6);
            l.addParticle(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 0, -0.01, 0);
        }
        if (random.nextInt(10) == 0) {
            Vec3 c = local(1.0F, -0.2, 1.4, (random.nextFloat() - 0.5) * 0.8);
            l.addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), c.x, c.y, c.z, 0, 0.01, 0);
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && random.nextInt(3) == 0) {                                             // un coup lui arrache une bouffee de spores
            Vec3 c = position().add(0, 1.9, 0);
            level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), c.x, c.y, c.z, 10, 0.5, 0.2, 0.5, 0.03);
        }
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (level() instanceof ServerLevel level && isDeadOrDying()) {
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_NUAGE, position(), 2.2F, deathTicks() + 30, 18, 0.0));
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 16 && deathTime < 40 && random.nextInt(2) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), getX() + (random.nextFloat() - 0.5) * 1.6, getY() + 0.4,
                    getZ() + (random.nextFloat() - 0.5) * 1.6, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.8;
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE), getX(), getY() + 0.5, getZ(), 40, w, 0.4, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.CHAIR), getX(), getY() + 0.4, getZ(), 24, w, 0.3, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SHARD, GrotteMobs.CHAPEAU), getX(), getY() + 0.6, getZ(), 14, w, 0.3, w, 0.08);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 0.8, getZ(), 12, w, 0.4, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), GrotteMobs.SND_SPG_SPORES.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GrotteMobs.SND_SPG_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 150;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GrotteMobs.SND_SPG_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GrotteMobs.SND_SPG_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GrotteMobs.SND_SPG_STEP.get(), 0.7F, 0.85F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
