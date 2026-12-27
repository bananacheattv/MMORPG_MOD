package com.mmorpg.entity.donjonmob.mine;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Picassier : golem mineur de la Mine d'Amethyste. Lent, lourd, il tient la distance du manche de sa pioche.
 * <ul>
 *   <li>Coup de pioche (1,1 s, frappe 0,55 s) : arme par-dessus l'epaule et abat devant lui (cone de 2,9 blocs) ; la roche se
 *       fend sous le fer.</li>
 *   <li>Fendage (1,7 s, frappe 0,9 s) : plante la pioche a deux mains : une ligne de cristaux d'amethyste jaillit vers la
 *       cible (9 blocs, un cristal tous les 1,1 bloc), projette en l'air et ralentit ; on l'evite de cote.</li>
 *   <li>Eboulement (2,1 s, frappe 1,05 s) : frappe la voute : trois rochers tombent sur des cercles annonces autour de la
 *       cible (1,2 s, 1,5 s et 1,8 s apres) ; il faut sortir des cercles.</li>
 * </ul>
 */
public class PicassierEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.5F;
    /** Aspects des zones : ligne de cristaux, rocher qui tombe, roche fendue sous le fer. */
    public static final int STYLE_CRISTAUX = 100, STYLE_ROCHER = 101, STYLE_FISSURE = 102;
    private int coupCooldown = 10, fendageCooldown = 60, eboulementCooldown = 120;

    public PicassierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "picassier", PicassierAnims.LENGTH_TICKS, PicassierAnims.STRIKE_TICKS);
        this.xpReward = 10;
    }

    /** Lampe du casque (monde). */
    public Vec3 lamp(float partial) {
        return local(partial, 0.72, 1.72, 0.0);
    }

    /** Point d'impact du fer de pioche au sol, au coup. */
    private Vec3 pickGround() {
        return local(1.0F, 2.0, 0.1, 0.35);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (eboulementCooldown <= 0 && d > 3.0 && d < 11.0) return PicassierAnims.EBOULEMENT;
        if (fendageCooldown <= 0 && d > 2.5 && d < 9.0) return PicassierAnims.FENDAGE;
        if (coupCooldown <= 0 && d < 3.1) return PicassierAnims.COUP;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case PicassierAnims.FENDAGE -> {
                fendageCooldown = 130 + random.nextInt(40);
                soundVar(MineMobs.SND_PIC_RAISE.get(), 1.2F);
            }
            case PicassierAnims.EBOULEMENT -> {
                eboulementCooldown = 180 + random.nextInt(60);
                soundVar(MineMobs.SND_PIC_RUMBLE.get(), 1.4F);
            }
            default -> {
                coupCooldown = 26 + random.nextInt(12);
                soundVar(MineMobs.SND_PIC_RAISE.get(), 1.0F);
            }
        }
        coupCooldown = Math.max(coupCooldown, 14);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 9.0F : 0.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case PicassierAnims.COUP -> coup(level);
            case PicassierAnims.FENDAGE -> fendage(level, target);
            case PicassierAnims.EBOULEMENT -> eboulement(level, target);
            default -> {
            }
        }
    }

    private void coup(ServerLevel level) {
        Vec3 g = pickGround();
        sound(MineMobs.SND_PIC_HIT.get(), 1.4F, 0.9F + random.nextFloat() * 0.15F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), g.x, g.y + 0.1, g.z, 14, 0.25, 0.05, 0.25, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), g.x, g.y + 0.1, g.z, 6, 0.2, 0.05, 0.2, 0.15);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), g.x, g.y + 0.05, g.z, 10, 0.4, 0.05, 0.4, 0.02);
        level.sendParticles(p(DungeonBossRegistry.SPARK, 0xFFE9C0), g.x, g.y + 0.2, g.z, 4, 0.15, 0.1, 0.15, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FISSURE, g, 1.5F, 60, 0, 0.0).facing(getYRot()));
        for (LivingEntity e : cone(level, 2.9, 0.4)) {
            hit(e, 1.0);
            knock(e, position(), 0.35, 0.2);
        }
    }

    private void fendage(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 g = pickGround();
        float yaw = getYRot();
        if (target != null) yaw = (float) (Mth.atan2(target.getZ() - getZ(), target.getX() - getX()) * Mth.RAD_TO_DEG) - 90.0F;
        sound(MineMobs.SND_PIC_SPLIT.get(), 1.6F, 0.95F);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), g.x, g.y + 0.1, g.z, 18, 0.3, 0.05, 0.3, 0.15);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), g.x, g.y + 0.05, g.z, 16, 0.5, 0.05, 0.5, 0.03);
        Vec3 from = position().add(forward(1.0F).scale(0.6));
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_CRISTAUX, from, 9.0F, 48, 2, 0.9).effects(0.55, 30).facing(yaw));
        for (LivingEntity e : cone(level, 2.2, 0.5)) hit(e, 0.6);
    }

    private void eboulement(ServerLevel level, @Nullable LivingEntity target) {
        sound(MineMobs.SND_PIC_CEILING.get(), 1.6F, 1.0F);
        Vec3 top = position().add(0, 3.2, 0).add(forward(1.0F).scale(0.8));
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), top.x, top.y, top.z, 20, 0.8, 0.3, 0.8, 0.02);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), top.x, top.y, top.z, 10, 0.5, 0.2, 0.5, 0.05);
        Vec3 c = target != null ? target.position().add(target.getDeltaMovement().multiply(6, 0, 6)) : position().add(forward(1.0F).scale(5));
        float base = random.nextFloat() * Mth.TWO_PI;
        for (int i = 0; i < 3; i++) {
            Vec3 at = i == 0 ? c : c.add(Mth.cos(base + i * 2.4F) * 2.6, 0, Mth.sin(base + i * 2.4F) * 2.6);
            at = ground(level, at);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_ROCHER, at, 1.6F, 24 + 6 * i + 50, 24 + 6 * i, 1.1).effects(0.45, 20));
        }
    }

    /** Pose un point sur le sol (jusqu'a 3 blocs plus bas ou plus haut). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 2, at.z);
        for (int i = 0; i < 6; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE) return;
        if (h.style() == STYLE_CRISTAUX) {
            Vec3 pt = h.linePoint(index);
            if (index % 2 == 0) level.playSound(null, pt.x, pt.y, pt.z, MineMobs.SND_PIC_CRYSTALS.get(), getSoundSource(), 1.1F, 0.9F + random.nextFloat() * 0.25F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), pt.x, pt.y + 0.3, pt.z, 6, 0.2, 0.2, 0.2, 0.12);
            level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), pt.x, pt.y + 0.05, pt.z, 5, 0.3, 0.05, 0.3, 0.02);
            level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), pt.x, pt.y + 0.8, pt.z, 2, 0.2, 0.4, 0.2, 0.0);
        } else if (h.style() == STYLE_ROCHER) {
            level.playSound(null, h.getX(), h.getY(), h.getZ(), MineMobs.SND_PIC_ROCK.get(), getSoundSource(), 1.5F, 0.85F + random.nextFloat() * 0.3F);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), h.getX(), h.getY() + 0.3, h.getZ(), 22, 0.5, 0.2, 0.5, 0.16);
            level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), h.getX(), h.getY() + 0.3, h.getZ(), 5, 0.4, 0.2, 0.4, 0.14);
            level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), h.getX(), h.getY() + 0.1, h.getZ(), 26, 0.9, 0.1, 0.9, 0.04);
        }
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (coupCooldown > 0) coupCooldown--;
        if (fendageCooldown > 0) fendageCooldown--;
        if (eboulementCooldown > 0) eboulementCooldown--;
    }

    @Override
    protected void clientTick() {
        Level l = level();
        if (tickCount % 3 == 0) {                                                        // la lampe du casque fume et luit
            Vec3 lp = lamp(1.0F);
            l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.LAMPE), lp.x, lp.y, lp.z, 0, 0.01, 0);
        }
        if (random.nextInt(14) == 0) {                                                   // les cristaux du dos scintillent
            Vec3 b = local(1.0F, -0.3, 1.75 + random.nextFloat() * 0.3, (random.nextFloat() - 0.5) * 0.6);
            l.addParticle(p(DungeonBossRegistry.SPARK, MineMobs.PALE), b.x, b.y, b.z, 0, 0, 0);
        }
        int a = clientAttack();
        if (a == PicassierAnims.FENDAGE || a == PicassierAnims.EBOULEMENT) {             // charge : la geode s'eveille
            float ms = animMillis(a), strike = strikeTick(a) * 50.0F;
            if (ms < strike && random.nextInt(2) == 0) {
                Vec3 b = local(1.0F, -0.35, 1.6, (random.nextFloat() - 0.5) * 0.7);
                l.addParticle(p(DungeonBossRegistry.GLINT, MineMobs.AME), b.x, b.y, b.z, 0, 0.03, 0);
            }
        }
    }

    @Override
    protected void clientDeathTick() {
        if (deathTime > 12 && random.nextInt(2) == 0) {
            double w = getBbWidth() * 0.6;
            level().addParticle(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX() + (random.nextFloat() - 0.5) * w * 2, getY() + 0.3,
                    getZ() + (random.nextFloat() - 0.5) * w * 2, 0, 0.01, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.ROCHE), getX(), getY() + 0.4, getZ(), 34, w, 0.3, w, 0.12);
        level.sendParticles(p(DungeonBossRegistry.SHARD, MineMobs.AME), getX(), getY() + 0.4, getZ(), 14, w, 0.3, w, 0.14);
        level.sendParticles(p(DungeonBossRegistry.DUST, 0x6B5F5C), getX(), getY() + 0.2, getZ(), 30, w, 0.15, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, MineMobs.PALE), getX(), getY() + 0.5, getZ(), 8, w, 0.3, w, 0.01);
        level.playSound(null, getX(), getY(), getZ(), MineMobs.SND_PIC_ROCK.get(), getSoundSource(), 1.2F, 0.8F);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return MineMobs.SND_PIC_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return MineMobs.SND_PIC_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return MineMobs.SND_PIC_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(MineMobs.SND_PIC_STEP.get(), 0.7F, 0.9F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.3;
    }

    @Override
    protected double chaseSpeed() {
        return 1.1;
    }
}
