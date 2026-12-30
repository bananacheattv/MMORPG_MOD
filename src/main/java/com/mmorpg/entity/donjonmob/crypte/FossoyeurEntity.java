package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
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
 * Fossoyeur : goule a pelle de la Crypte Gobeline. Grand, voute, chapeau de feutre cabosse, lanterne verdatre a la ceinture,
 * il traine une pelle rouillee plus haute que lui.
 * <ul>
 *   <li>Pelletee (1,2 s, jet 0,6 s) : plante la pelle et jette une gerbe de terre et d'os en eventail (4,5 blocs) : aveugle
 *       un instant et ralentit.</li>
 *   <li>Coup de pelle (1,3 s, frappe 0,6 s) : abat le plat de la pelle a deux mains devant lui ; la dalle sonne comme une
 *       cloche et etourdit (ralentissement fort) ce qui est dessous.</li>
 *   <li>Terrier (2,4 s, jaillit 1,7 s) : creuse et disparait dans le sol (intouchable), un sillon de terre file vers sa proie
 *       et un cercle de dalles qui se soulevent annonce l'endroit ; il jaillit dessous et projette en l'air.</li>
 * </ul>
 */
public class FossoyeurEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.55F;
    /** Aspects : gerbe de terre, gong de la pelle, sillon souterrain, eruption, trou. */
    public static final int STYLE_TERRE = 190, STYLE_GONG = 191, STYLE_SILLON = 192, STYLE_ERUPTION = 193, STYLE_TROU = 194;
    /** Terrier : il est sous terre de SINK_TICK a l'eruption. */
    private static final int SINK_TICK = 17, MOVE_TICK = 31;
    private int pelleteeCooldown = 20, frappeCooldown = 10, terrierCooldown = 60;
    private @Nullable Vec3 burrowTo;

    public FossoyeurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "fossoyeur", FossoyeurAnims.LENGTH_TICKS, FossoyeurAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    public boolean underground() {
        return attack == FossoyeurAnims.TERRIER && attackTick >= SINK_TICK && attackTick < strikeTick(FossoyeurAnims.TERRIER);
    }

    /** Fer de la pelle au sol, au coup de pelle. */
    private Vec3 blade() {
        return local(1.0F, 1.9, 0.05, 0.1);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (terrierCooldown <= 0 && d > 4.5 && d < 13) return FossoyeurAnims.TERRIER;
        if (pelleteeCooldown <= 0 && d < 4.5) return FossoyeurAnims.PELLETEE;
        if (frappeCooldown <= 0 && d < 2.8) return FossoyeurAnims.FRAPPE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case FossoyeurAnims.TERRIER -> {
                terrierCooldown = 200 + random.nextInt(60);
                soundVar(CrypteMobs.SND_FOS_GROAN.get(), 1.0F);
                burrowTo = null;
            }
            case FossoyeurAnims.PELLETEE -> {
                pelleteeCooldown = 110 + random.nextInt(40);
                sound(CrypteMobs.SND_FOS_SCRAPE.get(), 1.0F, 1.0F);
            }
            default -> {
                frappeCooldown = 34 + random.nextInt(14);
                soundVar(CrypteMobs.SND_FOS_GROAN.get(), 0.9F);
            }
        }
        frappeCooldown = Math.max(frappeCooldown, 16);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike && !underground() ? 9.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == FossoyeurAnims.PELLETEE && tick == 6) sound(CrypteMobs.SND_FOS_DIG.get(), 1.1F, 1.0F);
        if (anim == FossoyeurAnims.FRAPPE && tick == 7) sound(CrypteMobs.SND_FOS_SCRAPE.get(), 0.8F, 1.2F);
        if (anim != FossoyeurAnims.TERRIER) return;
        if (tick == 4 || tick == 10 || tick == 16) {                                     // chaque coup de pelle l'enfonce
            sound(CrypteMobs.SND_FOS_DIG.get(), 1.2F, 0.9F + random.nextFloat() * 0.2F);
            level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), getX(), getY() + 0.1, getZ(), 14, 0.5, 0.1, 0.5, 0.05);
            level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.TERRE_CLAIRE), getX(), getY() + 0.2, getZ(), 8, 0.4, 0.1, 0.4, 0.12);
        }
        if (tick == SINK_TICK) burrow(level, target);
        if (tick > SINK_TICK && tick < MOVE_TICK && burrowTo != null && tick % 3 == 0) {  // la terre se souleve le long de sa route
            double u = (tick - SINK_TICK) / (double) (MOVE_TICK - SINK_TICK);
            Vec3 at = position().lerp(burrowTo, u);
            level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), at.x, at.y + 0.1, at.z, 6, 0.3, 0.05, 0.3, 0.02);
        }
        if (tick == MOVE_TICK && burrowTo != null) teleportTo(burrowTo.x, burrowTo.y, burrowTo.z);
    }

    private void burrow(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 from = position();
        Vec3 dest;
        if (target != null) {
            Vec3 d = target.position().subtract(from).multiply(1, 0, 1);
            double len = d.length();
            dest = len < 1e-3 ? target.position() : target.position().subtract(d.normalize().scale(Math.min(1.2, len * 0.3)));
        } else {
            dest = from.add(forward(1.0F).scale(6.0));
        }
        dest = ground(level, dest);
        burrowTo = dest;
        Vec3 d = dest.subtract(from);
        float yaw = (float) (Mth.atan2(-d.x, d.z) * Mth.RAD_TO_DEG);
        int travel = strikeTick(FossoyeurAnims.TERRIER) - SINK_TICK;
        sound(CrypteMobs.SND_FOS_BURROW.get(), 1.3F, 1.0F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TROU, from, 0.8F, 90, 0, 0.0).facing(random.nextFloat() * 360));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLON, from, (float) d.horizontalDistance(), travel + 30, travel - 3, 0.0)
                .facing(yaw));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_ERUPTION, dest, 1.9F, travel + 14, travel, 1.3).effects(0.55, 20));
        level.playSound(null, dest.x, dest.y, dest.z, CrypteMobs.SND_FOS_UNDER.get(), getSoundSource(), 1.2F, 1.0F);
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
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case FossoyeurAnims.PELLETEE -> pelletee(level);
            case FossoyeurAnims.FRAPPE -> frappe(level);
            case FossoyeurAnims.TERRIER -> jaillit(level);
            default -> {
            }
        }
    }

    private void pelletee(ServerLevel level) {
        Vec3 f = local(1.0F, 0.9, 1.6, 0.0);
        sound(CrypteMobs.SND_FOS_THROW.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), f.x, f.y, f.z, 18, 0.6, 0.4, 0.6, 0.08);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.TERRE_CLAIRE), f.x, f.y, f.z, 12, 0.5, 0.3, 0.5, 0.18);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TERRE, local(1.0F, 0.7, 1.4, 0.0), 4.5F, 34, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 4.5, 0.55)) {
            hit(e, 0.8);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 1), this);
            if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0), this);
        }
    }

    private void frappe(ServerLevel level) {
        Vec3 g = blade();
        g = new Vec3(g.x, getY(), g.z);
        sound(CrypteMobs.SND_FOS_CLANG.get(), 1.6F, 0.9F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFE6B0), g.x, g.y + 0.2, g.z, 12, 0.2, 0.1, 0.2, 0.25);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x5E6152), g.x, g.y + 0.05, g.z, 14, 0.6, 0.05, 0.6, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.PIERRE), g.x, g.y + 0.1, g.z, 10, 0.4, 0.05, 0.4, 0.14);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_GONG, g, 2.4F, 22, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : around(level, g, 1.7, 2.0)) {
            hit(e, 1.3);
            e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 45, 3), this);
            knock(e, g, 0.25, 0.1);
        }
    }

    private void jaillit(ServerLevel level) {
        sound(CrypteMobs.SND_FOS_BURST.get(), 1.6F, 0.95F + random.nextFloat() * 0.08F);
        soundVar(CrypteMobs.SND_FOS_HURT.get(), 1.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), getX(), getY() + 0.3, getZ(), 30, 0.9, 0.4, 0.9, 0.1);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.TERRE_CLAIRE), getX(), getY() + 0.3, getZ(), 18, 0.6, 0.3, 0.6, 0.25);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.PIERRE), getX(), getY() + 0.3, getZ(), 12, 0.6, 0.3, 0.6, 0.25);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TROU, position(), 0.95F, 100, 0, 0.0).facing(random.nextFloat() * 360));
        burrowTo = null;
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() == STYLE_ERUPTION && event == MobHazard.EV_STRIKE) {
            level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), h.getX(), h.getY() + 0.2, h.getZ(), 16, 0.8, 0.2, 0.8, 0.06);
        }
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (underground() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        return super.hurtServer(level, source, amount);
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (pelleteeCooldown > 0) pelleteeCooldown--;
        if (frappeCooldown > 0) frappeCooldown--;
        if (terrierCooldown > 0) terrierCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        int a = clientAttack();
        boolean hidden = a == FossoyeurAnims.TERRIER && animMillis(a) > 850 && animMillis(a) < strikeTick(a) * 50.0F;
        if (!hidden && random.nextInt(10) == 0) {                                         // la lanterne verdatre luit et fume
            Vec3 c = local(1.0F, 0.15, 0.95, 0.35);
            l.addParticle(p(DungeonBossRegistry.GLINT, CrypteMobs.LANTERNE), c.x, c.y, c.z, 0, 0.01, 0);
        }
        if (!hidden && random.nextInt(20) == 0) {                                         // la terre tombe de ses loques
            Vec3 b = local(1.0F, (random.nextFloat() - 0.5) * 0.3, 0.8 + random.nextFloat() * 0.6, (random.nextFloat() - 0.5) * 0.5);
            l.addParticle(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), b.x, b.y, b.z, 0, -0.04, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 12 && random.nextInt(3) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), getX() + (random.nextFloat() - 0.5) * 1.6, getY() + 0.2,
                    getZ() + (random.nextFloat() - 0.5) * 1.6, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.9;
        level.sendParticles(p(DungeonBossRegistry.DUST, CrypteMobs.TERRE), getX(), getY() + 0.3, getZ(), 34, w, 0.2, w, 0.04);
        level.sendParticles(p(DungeonBossRegistry.SHARD, CrypteMobs.TERRE_CLAIRE), getX(), getY() + 0.3, getZ(), 16, w, 0.2, w, 0.1);
        level.sendParticles(p(DungeonBossRegistry.GLINT, CrypteMobs.LANTERNE), getX(), getY() + 0.5, getZ(), 8, w, 0.3, w, 0.01);
        level.sendParticles(ParticleTypes.SMOKE, getX(), getY() + 0.4, getZ(), 8, w, 0.2, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), CrypteMobs.SND_FOS_DIG.get(), getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return CrypteMobs.SND_FOS_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 150;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return CrypteMobs.SND_FOS_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return CrypteMobs.SND_FOS_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(CrypteMobs.SND_FOS_STEP.get(), 0.6F, 0.9F + random.nextFloat() * 0.2F);
        if (random.nextInt(3) == 0) playSound(CrypteMobs.SND_FOS_SCRAPE.get(), 0.35F, 1.0F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.3;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
