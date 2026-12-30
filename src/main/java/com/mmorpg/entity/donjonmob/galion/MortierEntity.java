package com.mmorpg.entity.donjonmob.galion;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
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
 * Mortier : spectre d'un canonnier gobelin du Galion des Brumes. Il flotte sur une traine de brume, porte son mortier de
 * bronze sur le dos et tient un boutefeu dont la meche rougeoie. Il garde ses distances.
 * <ul>
 *   <li>Bombarde (1,5 s, tir 0,8 s) : se courbe et fait feu par-dessus l'epaule ; la bombe part en cloche vers la position de
 *       la cible (en anticipant) ; un cercle de visee l'annonce au sol avant l'explosion.</li>
 *   <li>Salve (2,2 s, tirs 1,1 / 1,35 / 1,6 s) : trois bombes qui encadrent la cible.</li>
 *   <li>Boutefeu (1 s, frappe 0,45 s) : fauche avec la meche ardente quand on le serre de pres : brule.</li>
 * </ul>
 */
public class MortierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.56F;
    /** Aspects : bombe en vol, cercle de visee, explosion, flamme de bouche, fauche de feu. */
    public static final int STYLE_BOMBE = 220, STYLE_CIBLE = 221, STYLE_EXPLOSION = 222, STYLE_BOUCHE = 223, STYLE_FAUCHE = 224;
    private static final int[] SALVE_SHOTS = {22, 27, 32};
    private static final double BLAST = 2.2;
    private int bombardeCooldown = 20, salveCooldown = 90, boutefeuCooldown = 10;

    public MortierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "mortier", MortierAnims.LENGTH_TICKS, MortierAnims.STRIKE_TICKS);
        this.xpReward = 13;
    }

    /** Bouche du mortier (par-dessus l'epaule droite, courbe en avant). */
    private Vec3 muzzle() {
        return local(1.0F, 0.45, 1.75, 0.3);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (boutefeuCooldown <= 0 && d < 2.8) return MortierAnims.BOUTEFEU;
        if (salveCooldown <= 0 && d > 4 && d < 16) return MortierAnims.SALVE;
        if (bombardeCooldown <= 0 && d > 3 && d < 16) return MortierAnims.BOMBARDE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MortierAnims.SALVE -> {
                salveCooldown = 200 + random.nextInt(60);
                soundVar(GalionMobs.SND_MOR_CACKLE.get(), 1.0F);
            }
            case MortierAnims.BOMBARDE -> {
                bombardeCooldown = 70 + random.nextInt(30);
                soundVar(GalionMobs.SND_MOR_FUSE.get(), 0.9F);
            }
            default -> {
                boutefeuCooldown = 30 + random.nextInt(14);
                sound(GalionMobs.SND_MOR_BURN.get(), 0.8F, 1.1F);
            }
        }
        bombardeCooldown = Math.max(bombardeCooldown, 24);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return attack == MortierAnims.SALVE || beforeStrike ? 10.0F : 0.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if ((anim == MortierAnims.BOMBARDE && tick == 11) || (anim == MortierAnims.SALVE && tick == 18)) {
            sound(GalionMobs.SND_MOR_FUSE.get(), 1.0F, 1.0F + random.nextFloat() * 0.1F);
        }
        if (anim == MortierAnims.SALVE && (tick == SALVE_SHOTS[1] || tick == SALVE_SHOTS[2])) fire(level, target, tick == SALVE_SHOTS[1] ? 1 : 2);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MortierAnims.BOMBARDE -> fire(level, target, -1);
            case MortierAnims.SALVE -> fire(level, target, 0);
            case MortierAnims.BOUTEFEU -> fauche(level);
            default -> {
            }
        }
    }

    /** Un coup de mortier : -1 = droit sur la cible (anticipee), 0..2 = encadrement de la salve. */
    private void fire(ServerLevel level, @Nullable LivingEntity target, int salvo) {
        Vec3 m = muzzle();
        Vec3 aim = target != null ? target.position().add(target.getDeltaMovement().multiply(10, 0, 10)) : position().add(forward(1.0F).scale(7));
        if (salvo >= 0) {
            Vec3 side = new Vec3(-forward(1.0F).z, 0, forward(1.0F).x);
            double off = (salvo - 1) * 2.6 + (random.nextDouble() - 0.5) * 0.8;
            double depth = salvo == 1 ? 1.6 : -0.6;
            aim = aim.add(side.scale(off)).add(forward(1.0F).scale(depth));
        }
        Vec3 to = ground(level, aim);
        int ticks = Mth.clamp((int) (14 + m.distanceTo(to) * 0.9), 16, 28);
        sound(GalionMobs.SND_MOR_SHOT.get(), 1.8F, 0.9F + random.nextFloat() * 0.15F);
        level.sendParticles(ParticleTypes.SMOKE, m.x, m.y, m.z, 6, 0.15, 0.15, 0.15, 0.03);
        level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFB347), m.x, m.y, m.z, 10, 0.1, 0.1, 0.1, 0.2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOUCHE, m, 1.0F, 14, 0, 0.0).facing(getYRot()));
        level.playSound(null, to.x, to.y, to.z, GalionMobs.SND_MOR_WHISTLE.get(), getSoundSource(), 1.1F, 0.95F + random.nextFloat() * 0.1F);
        MobShot.fire(level, this, STYLE_BOMBE, m, MobShot.lob(m, to, 0.06F, ticks), 0.0, 0.06F, ticks + 2);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, to, (float) BLAST, ticks + 2, ticks, 1.3).effects(0.45, 0));
    }

    private void fauche(ServerLevel level) {
        Vec3 c = local(1.0F, 0.9, 1.0, 0.0);
        sound(GalionMobs.SND_MOR_SWING.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
        sound(GalionMobs.SND_MOR_BURN.get(), 1.0F, 1.0F);
        level.sendParticles(ParticleTypes.FLAME, c.x, c.y, c.z, 14, 0.8, 0.2, 0.8, 0.03);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FAUCHE, local(1.0F, 0.2, 1.0, 0.0), 2.4F, 9, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.9, 0.25)) {
            hit(e, 1.0);
            e.igniteForSeconds(3.0F);
            knock(e, position(), 0.35, 0.1);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        // l'explosion est portee par la zone annoncee (STYLE_CIBLE) ; la bombe ne fait que disparaitre
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_CIBLE) return;
        if (event == MobHazard.EV_STRIKE) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), GalionMobs.SND_MOR_BLAST.get(), getSoundSource(), 2.0F, 0.9F + random.nextFloat() * 0.15F);
            level.sendParticles(ParticleTypes.SMOKE, h.getX(), h.getY() + 0.4, h.getZ(), 14, 0.8, 0.3, 0.8, 0.03);
            level.sendParticles(p(DungeonBossRegistry.SHARD, 0x2A1B11), h.getX(), h.getY() + 0.3, h.getZ(), 14, 0.6, 0.2, 0.6, 0.25);
            level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFB347), h.getX(), h.getY() + 0.3, h.getZ(), 16, 0.6, 0.3, 0.6, 0.3);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_EXPLOSION, h.position(), (float) BLAST, 70, 0, 0.0)
                    .facing(random.nextFloat() * 360));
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
        if (bombardeCooldown > 0) bombardeCooldown--;
        if (salveCooldown > 0) salveCooldown--;
        if (boutefeuCooldown > 0) boutefeuCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (random.nextInt(4) == 0) {                                                     // la meche du boutefeu grésille
            Vec3 f = local(1.0F, 0.35, 1.3, 0.45);
            l.addParticle(random.nextInt(3) == 0 ? ParticleTypes.SMALL_FLAME : ParticleTypes.SMOKE, f.x, f.y, f.z, 0, 0.01, 0);
        }
        if (random.nextInt(3) == 0) {                                                     // la traine de brume s'effiloche
            Vec3 b = local(1.0F, -0.2 + (random.nextFloat() - 0.5) * 0.3, 0.2 + random.nextFloat() * 0.5, (random.nextFloat() - 0.5) * 0.4);
            l.addParticle(p(DungeonBossRegistry.DUST, GalionMobs.BRUME), b.x, b.y, b.z, 0, -0.01, 0);
        }
    }

    @Override
    protected void clientDeathTick() {
        if (random.nextInt(2) == 0) {
            level().addParticle(p(DungeonBossRegistry.DUST, GalionMobs.BRUME), getX() + (random.nextFloat() - 0.5) * 1.0, getY() + 0.3 + random.nextFloat() * 1.2,
                    getZ() + (random.nextFloat() - 0.5) * 1.0, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.8;
        level.sendParticles(p(DungeonBossRegistry.DUST, GalionMobs.BRUME), getX(), getY() + 0.8, getZ(), 40, w, 0.6, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GalionMobs.BRUME), getX(), getY() + 1.0, getZ(), 12, w, 0.5, w, 0.02);
        level.sendParticles(ParticleTypes.SMOKE, getX(), getY() + 0.5, getZ(), 12, w, 0.3, w, 0.02);
        level.playSound(null, getX(), getY(), getZ(), GalionMobs.SND_MOR_AMBIENT.get(), getSoundSource(), 1.0F, 1.3F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GalionMobs.SND_MOR_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 160;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GalionMobs.SND_MOR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GalionMobs.SND_MOR_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (random.nextInt(3) == 0) playSound(GalionMobs.SND_MOR_FLOAT.get(), 0.3F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 7.0;
    }

    @Override
    protected double minRange() {
        return 4.0;
    }

    @Override
    protected double chaseSpeed() {
        return 0.95;
    }
}
