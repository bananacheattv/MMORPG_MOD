package com.mmorpg.entity.donjonmob.tempetes;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.FlyingDungeonMob;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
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

/** Pretre des tempetes : orbes chercheurs, colonnes de foudre en file, grande tempete. */
public class TempestaireEntity extends TempetesMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ORBE = 990, STYLE_ECLAT = 991, STYLE_CIBLE = 992, STYLE_ARC = 993, STYLE_TEMPETE = 994, STYLE_FIN = 995;

    public TempestaireEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "tempestaire", TempestaireAnims.LENGTH_TICKS, TempestaireAnims.STRIKE_TICKS);
        this.xpReward = 58;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TempestaireAnims.TEMPETE] == 0 && d < 8.0) return TempestaireAnims.TEMPETE;
        if (cooldown[TempestaireAnims.COLONNES] == 0 && d < 14.0) return TempestaireAnims.COLONNES;
        if (cooldown[TempestaireAnims.ORBES] == 0 && d < 16.0) return TempestaireAnims.ORBES;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TempestaireAnims.ORBES ? 60 : anim == TempestaireAnims.COLONNES ? 130 : 240;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TempestaireAnims.ORBES) {
            play("orbes", 1.8F);
            Vec3 from = local(1.0F, 0.9, 1.8, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -1; i <= 1; i++) {
                MobShot s = MobShot.fire(level, this, STYLE_ORBE, from, aim.yRot(i * 0.45F).scale(0.55), 0.6, 0.0F, 45);
                if (target != null) s.homing(target, 0.045F);
            }
        } else if (anim == TempestaireAnims.COLONNES) {
            play("colonnes", 2.2F);
            Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(8));
            Vec3 d = to.subtract(position()).multiply(1, 0, 1);
            d = d.lengthSqr() < 0.01 ? forward(1.0F) : d.normalize();
            double len = Math.min(12.0, to.subtract(position()).horizontalDistance() + 2.0);
            int i = 0;
            for (double s = 2.5; s <= len; s += 2.4, i++) {
                Vec3 c = TempetesMobs.ground(level, position().add(d.scale(s)));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, c, 1.6F, 24 + i * 4, 14 + i * 4, 1.2).effects(0.45, 0));
            }
        } else {
            play("tempete", 2.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_TEMPETE, TempetesMobs.ground(level, position()), 9.0F, 36, 26, 1.1).effects(0.6, 60));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_CIBLE || event != MobHazard.EV_STRIKE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ARC, hazard.position(), 1.6F, 14, 0, 0.0));
        level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), TempetesMobs.snd("tempestaire.eclat"), getSoundSource(), 1.6F, 0.85F + random.nextFloat() * 0.25F);
    }

    @Override
    protected double preferredRange() {
        return 9.0;
    }

    @Override
    protected double minRange() {
        return 4.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, TempetesMobs.OR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, TempetesMobs.snd("tempestaire.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }
}
