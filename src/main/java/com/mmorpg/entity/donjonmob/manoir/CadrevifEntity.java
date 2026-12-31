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
 * Cadrevif : portrait vivant, lanceur.
 * <ul>
 *   <li>Regard (frappe 0,85 s) : faisceau glace devant lui, aveugle et ralentit.</li>
 *   <li>Mains (frappe 0,8 s) : des mains jaillissent en ligne et retiennent.</li>
 *   <li>Peinture (frappe 0,7 s) : un paquet de couleur en cloche, puis une flaque.</li>
 * </ul>
 */
public class CadrevifEntity extends ManoirMob {
    public static final float RENDER_SCALE = 0.85F;
    public static final int STYLE_REGARD = 530, STYLE_MAINS = 531, STYLE_PEINTURE = 532, STYLE_FLAQUE = 533, STYLE_FIN = 534;
    private static final int FLIGHT = 18;

    public CadrevifEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "cadrevif", CadrevifAnims.LENGTH_TICKS, CadrevifAnims.STRIKE_TICKS);
        this.xpReward = 28;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[CadrevifAnims.REGARD] == 0 && d < 7.0) return CadrevifAnims.REGARD;
        if (cooldown[CadrevifAnims.MAINS] == 0 && d < 10.0) return CadrevifAnims.MAINS;
        if (cooldown[CadrevifAnims.PEINTURE] == 0 && d < 13.0) return CadrevifAnims.PEINTURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == CadrevifAnims.REGARD ? 160 : anim == CadrevifAnims.MAINS ? 120 : 60;
        play(anim == CadrevifAnims.REGARD ? "ouvre" : anim == CadrevifAnims.MAINS ? "plonge" : "craque", 1.3F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 14.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == CadrevifAnims.REGARD) {
            play("regard", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_REGARD, local(1.0F, 0.6, 1.4, 0.0), 6.5F, 16, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 6.5, 0.85)) {
                hit(e, 0.9);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0), this);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 2), this);
            }
        } else if (anim == CadrevifAnims.MAINS) {
            play("mains", 1.6F);
            Vec3 from = ManoirMobs.ground(level, position());
            double len = target != null ? Math.min(11.0, target.position().subtract(from).horizontalDistance() + 1.5) : 7.0;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_MAINS, from, (float) len, 46, 2, 0.9).facing(getYRot()));
        } else {
            play("crache", 1.5F);
            Vec3 from = local(1.0F, 0.6, 1.5, 0.0);
            Vec3 to = ManoirMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(6)));
            MobShot.fire(level, this, STYLE_PEINTURE, from, MobShot.lob(from, to, 0.05F, FLIGHT), 0.7, 0.05F, 60);
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        Vec3 g = ManoirMobs.ground(level, at);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLAQUE, g, 1.8F, 90, 4, 0.2).effects(0.0, 30));
        level.sendParticles(p(DungeonBossRegistry.DUST, ManoirMobs.PRUNE), at.x, at.y + 0.2, at.z, 14, 0.4, 0.2, 0.4, 0.06);
        level.playSound(null, at.x, at.y, at.z, ManoirMobs.snd("cadrevif.splatch"), getSoundSource(), 1.4F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard h, int event, int index) {
        if (event != MobHazard.EV_STRIKE || h.style() != STYLE_MAINS) return;
        Vec3 at = h.linePoint(index);
        level.sendParticles(p(DungeonBossRegistry.DUST, ManoirMobs.SPECTRE), at.x, at.y + 0.2, at.z, 6, 0.2, 0.1, 0.2, 0.05);
        for (LivingEntity e : around(level, at, 0.9, 1.6)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 3), this);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 44, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.OR), getX(), getY() + 0.8, getZ(), 22, 0.6, 0.5, 0.6, 0.1);
    }

    @Override
    protected double preferredRange() {
        return 6.5;
    }

    @Override
    protected double minRange() {
        return 2.5;
    }
}
