package com.mmorpg.entity.donjonmob.grotte;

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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Morillon : chaman morille de la Grotte Mycelienne. Tient ses distances et laisse ses sorts travailler.
 * <ul>
 *   <li>Baton (1,0 s, frappe 0,5 s) : balaye devant lui avec son baton de racine (2,8 blocs), repousse.</li>
 *   <li>Rond de sorciere (1,6 s, baton plante a 0,9 s) : un cercle de champignons sort de terre autour de la cible
 *       (rayon 3) ; 1,5 s plus tard il se referme dans une bouffee de spores : il faut en sortir.</li>
 *   <li>Salve (1,3 s, jet 0,7 s) : trois feux follets de spores s'assemblent dans sa main et filent vers la cible en
 *       se recourbant ; affaiblissent.</li>
 * </ul>
 */
public class MorillonEntity extends DungeonMob {
    public static final float RENDER_SCALE = 0.66F;
    /** Aspects : balayage, baton plante, rond de sorciere, feu follet (tir), eclat d'un follet, appel des follets. */
    public static final int STYLE_BALAYE = 290, STYLE_PLANTE = 291, STYLE_ROND = 292, STYLE_FOLLET = 293, STYLE_ECLAT = 294, STYLE_APPEL = 295;
    /** Le rond se referme 1,5 s apres avoir pousse. */
    public static final int RING_DELAY = 30;
    public static final float RING_R = 2.6F;
    private int batonCooldown = 10, rondCooldown = 30, salveCooldown = 50;

    public MorillonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "morillon", MorillonAnims.LENGTH_TICKS, MorillonAnims.STRIKE_TICKS);
        this.xpReward = 12;
    }

    /** Main gauche levee (la salve s'y assemble). */
    private Vec3 palm() {
        return local(1.0F, 0.25, 1.75, -0.35);
    }

    /** Couronne de champignons du baton (pose de garde). */
    private Vec3 staffTop() {
        return local(1.0F, 0.35, 1.65, 0.3);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (rondCooldown <= 0 && d > 2.0 && d < 12.0) return MorillonAnims.ROND;
        if (batonCooldown <= 0 && d < 2.8) return MorillonAnims.BATON;
        if (salveCooldown <= 0 && d > 3.0 && d < 16.0) return MorillonAnims.SALVE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        switch (anim) {
            case MorillonAnims.ROND -> {
                rondCooldown = 150 + random.nextInt(50);
                sound(GrotteMobs.SND_MOR_CHANT.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            }
            case MorillonAnims.SALVE -> {
                salveCooldown = 90 + random.nextInt(40);
                sound(GrotteMobs.SND_MOR_CALL.get(), 1.3F, 1.0F);
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_APPEL, palm(), 0.6F, 14, 0, 0.0).facing(getYRot()));
            }
            default -> {
                batonCooldown = 24 + random.nextInt(14);
                sound(GrotteMobs.SND_MOR_MUTTER.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
            }
        }
        batonCooldown = Math.max(batonCooldown, 12);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 3.0F;
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim == MorillonAnims.BATON && tick == strikeTick(anim) - 3) sound(GrotteMobs.SND_MOR_SWING.get(), 1.2F, 0.95F + random.nextFloat() * 0.1F);
        if (anim == MorillonAnims.SALVE && tick > 3 && tick < strikeTick(anim) && tick % 2 == 0) {     // les spores convergent vers la paume
            Vec3 c = palm();
            for (int i = 0; i < 3; i++) {
                double a = random.nextDouble() * Math.PI * 2, r = 0.7 + random.nextDouble() * 0.4;
                Vec3 o = new Vec3(Math.cos(a) * r, (random.nextDouble() - 0.3) * 0.8, Math.sin(a) * r);
                level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x + o.x, c.y + o.y, c.z + o.z, 0, -o.x, -o.y, -o.z, 0.09);
            }
        }
        if (anim == MorillonAnims.SALVE && (tick == strikeTick(anim) + 3 || tick == strikeTick(anim) + 6)) volley(level, target, tick == strikeTick(anim) + 3 ? -1 : 1);
        if (anim == MorillonAnims.ROND && tick > 4 && tick < strikeTick(anim) && tick % 3 == 0) {       // la couronne du baton s'allume
            Vec3 c = staffTop();
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y + 0.6, c.z, 2, 0.15, 0.15, 0.15, 0.02);
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        switch (anim) {
            case MorillonAnims.BATON -> swing(level);
            case MorillonAnims.ROND -> ring(level, target);
            case MorillonAnims.SALVE -> volley(level, target, 0);
            default -> {
            }
        }
    }

    private void swing(ServerLevel level) {
        Vec3 c = local(1.0F, 1.4, 1.1, 0.0);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BALAYE, local(1.0F, 0.0, 1.1, 0.0), 2.3F, 9, 0, 0.0).facing(getYRot()));
        boolean any = false;
        for (LivingEntity e : cone(level, 2.8, 0.45)) {
            hit(e, 1.0);
            knock(e, position(), 0.7, 0.25);
            any = true;
        }
        if (any) {
            sound(GrotteMobs.SND_MOR_HIT.get(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
            level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y, c.z, 8, 0.3, 0.3, 0.3, 0.04);
        }
    }

    private void ring(ServerLevel level, @Nullable LivingEntity target) {
        Vec3 foot = local(1.0F, 0.9, 0.05, 0.25);
        sound(GrotteMobs.SND_MOR_PLANT.get(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_PLANTE, foot, 1.6F, 16, 0, 0.0).facing(getYRot()));
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), foot.x, foot.y + 0.1, foot.z, 10, 0.3, 0.05, 0.3, 0.04);
        Vec3 aim = target != null ? target.position() : position().add(forward(1.0F).scale(5));
        Vec3 at = ground(level, aim.add(0, 0.5, 0));
        level.playSound(null, at.x, at.y, at.z, GrotteMobs.SND_MOR_SPROUT.get(), getSoundSource(), 1.5F, 0.95F + random.nextFloat() * 0.1F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_ROND, at, RING_R, RING_DELAY + 16, RING_DELAY, 1.1)
                .effects(0.45F, 40).facing(getYRot()));
    }

    /** Un feu follet de la salve (i = -1, 0, 1 : gauche, centre, droite), lances a 3 ticks d'ecart. */
    private void volley(ServerLevel level, @Nullable LivingEntity target, int i) {
        Vec3 from = palm();
        Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.6, 0) : from.add(forward(1.0F).scale(8));
        Vec3 dir = aim.subtract(from).normalize();
        Vec3 side = new Vec3(-dir.z, 0, dir.x).normalize();
        Vec3 v = dir.add(side.scale(i * 0.45)).add(0, 0.12, 0).normalize().scale(0.32);
        MobShot.fire(level, this, STYLE_FOLLET, from.add(side.scale(i * 0.15)), v, 0.45, 0.0F, 60 + random.nextInt(10)).homing(target, 0.14F);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), from.x, from.y, from.z, 6, 0.15, 0.15, 0.15, 0.05);
        sound(GrotteMobs.SND_MOR_WISP.get(), 1.3F, 0.9F + 0.1F * (i + 1) + random.nextFloat() * 0.05F);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (shot.style() != STYLE_FOLLET) return;
        level.playSound(null, at.x, at.y, at.z, GrotteMobs.SND_MOR_WISP.get(), getSoundSource(), 0.9F, 1.3F + random.nextFloat() * 0.15F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 0.8F, 10, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), at.x, at.y, at.z, 8, 0.2, 0.2, 0.2, 0.05);
        if (direct instanceof Player pl) pl.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0), this);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (h.style() != STYLE_ROND || event != MobHazard.EV_STRIKE) return;
        Vec3 c = h.position();
        level.playSound(null, c.x, c.y, c.z, GrotteMobs.SND_MOR_CLOSE.get(), getSoundSource(), 1.6F, 0.95F + random.nextFloat() * 0.1F);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), c.x, c.y + 0.4, c.z, 24, RING_R * 0.5, 0.3, RING_R * 0.5, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x, c.y + 0.5, c.z, 20, RING_R * 0.6, 0.4, RING_R * 0.6, 0.03);
    }

    /** Pose un point sur le sol (jusqu'a 6 blocs plus bas). */
    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y, at.z);
        for (int i = 0; i < 7; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    // ------------------------------------------------------------------------------------------ boucle

    @Override
    protected void serverTick(ServerLevel level) {
        if (batonCooldown > 0) batonCooldown--;
        if (rondCooldown > 0) rondCooldown--;
        if (salveCooldown > 0) salveCooldown--;
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {                                                      // la couronne du baton luit
            Vec3 c = staffTop();
            level().addParticle(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), c.x + (random.nextFloat() - 0.5) * 0.3, c.y + 0.5, c.z + (random.nextFloat() - 0.5) * 0.3,
                    0, 0.015, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        double w = getBbWidth() * 0.7;
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.SPORE_SOMBRE), getX(), getY() + 0.5, getZ(), 26, w, 0.4, w, 0.03);
        level.sendParticles(p(DungeonBossRegistry.GLINT, GrotteMobs.SPORE), getX(), getY() + 0.6, getZ(), 16, w, 0.5, w, 0.02);
        level.sendParticles(p(DungeonBossRegistry.DUST, GrotteMobs.TERRE), getX(), getY() + 0.1, getZ(), 12, w, 0.1, w, 0.02);
    }

    // ------------------------------------------------------------------------------------------ sons

    @Override
    protected SoundEvent getAmbientSound() {
        return GrotteMobs.SND_MOR_AMBIENT.get();
    }

    @Override
    public int getAmbientSoundInterval() {
        return 110;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GrotteMobs.SND_MOR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GrotteMobs.SND_MOR_DEATH.get();
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(GrotteMobs.SND_MOR_STEP.get(), 0.4F, 0.95F + random.nextFloat() * 0.15F);
    }

    @Override
    protected double preferredRange() {
        return 5.0;
    }

    @Override
    protected double chaseSpeed() {
        return 1.0;
    }
}
