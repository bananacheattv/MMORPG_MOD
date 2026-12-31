package com.mmorpg.entity.donjonmob.manoir;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/**
 * Majordome : maitre d'hotel spectral, tireur et soutien.
 * <ul>
 *   <li>Plateau (frappe 0,7 s) : le plateau file en tournoyant vers la proie.</li>
 *   <li>Clochette (frappe 0,85 s) : trois ondes glacees (a sauter), ralentissent.</li>
 *   <li>Revers (frappe 0,65 s) : grand arc devant lui.</li>
 * </ul>
 */
public class MajordomeEntity extends ManoirMob {
    public static final float RENDER_SCALE = 0.95F;
    public static final int STYLE_PLATEAU = 520, STYLE_CHOC = 521, STYLE_CLOCHE = 522, STYLE_REVERS = 523, STYLE_FIN = 524;

    public MajordomeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "majordome", MajordomeAnims.LENGTH_TICKS, MajordomeAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[MajordomeAnims.REVERS] == 0 && d < 3.0) return MajordomeAnims.REVERS;
        if (cooldown[MajordomeAnims.CLOCHETTE] == 0 && d < 7.0) return MajordomeAnims.CLOCHETTE;
        if (cooldown[MajordomeAnims.PLATEAU] == 0 && d < 16.0) return MajordomeAnims.PLATEAU;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == MajordomeAnims.REVERS ? 40 : anim == MajordomeAnims.CLOCHETTE ? 190 : 60;
        play(anim == MajordomeAnims.PLATEAU ? "arme" : "hum", 1.3F);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == MajordomeAnims.CLOCHETTE && (tick == s + 6 || tick == s + 12)) ring(level);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == MajordomeAnims.PLATEAU) {
            play("lance", 1.5F);
            Vec3 from = local(1.0F, 0.8, 1.45, -0.3);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
            MobShot.fire(level, this, STYLE_PLATEAU, from, aim.subtract(from).normalize().scale(0.85), 1.0, 0.0F, 30).homing(target, 0.04F);
        } else if (anim == MajordomeAnims.CLOCHETTE) {
            ring(level);
        } else {
            play("revers", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_REVERS, local(1.0F, 0.0, 1.3, 0.0), 2.8F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 2.8, 0.2)) {
                hit(e, 1.0);
                knock(e, position(), 0.9, 0.3);
            }
        }
    }

    private void ring(ServerLevel level) {
        play("cloche", 1.6F);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_CLOCHE, ManoirMobs.ground(level, position()), 6.5F, 24, 16, 0.45).effects(0.1, 40));
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 0.9F, 14, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.ACIER), at.x, at.y, at.z, 10, 0.2, 0.2, 0.2, 0.12);
        level.playSound(null, at.x, at.y, at.z, ManoirMobs.snd("majordome.fracas"), getSoundSource(), 1.3F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.4F, 44, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.PALE), getX(), getY() + 1.4, getZ(), 18, 0.2, 0.5, 0.2, 0.08);
    }

    @Override
    protected double preferredRange() {
        return 6.0;
    }

    @Override
    protected double minRange() {
        return 2.0;
    }
}
