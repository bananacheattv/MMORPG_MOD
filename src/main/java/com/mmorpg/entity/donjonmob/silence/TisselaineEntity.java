package com.mmorpg.entity.donjonmob.silence;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobShot;
import com.mmorpg.entity.donjonmob.MobHazard;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Araignee de laine : morsure, pelotes qui engluent, bond qui laisse une toile. */
public class TisselaineEntity extends SilenceMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_MORSURE = 1030, STYLE_PELOTE = 1031, STYLE_ECLAT = 1032, STYLE_TOILE = 1033, STYLE_FIN = 1034;

    public TisselaineEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "tisselaine", TisselaineAnims.LENGTH_TICKS, TisselaineAnims.STRIKE_TICKS);
        this.xpReward = 56;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[TisselaineAnims.TOILE] == 0 && d > 3.0 && d < 10.0 && onGround()) return TisselaineAnims.TOILE;
        if (cooldown[TisselaineAnims.PELOTES] == 0 && d > 3.5 && d < 14.0) return TisselaineAnims.PELOTES;
        if (cooldown[TisselaineAnims.MORSURE] == 0 && d < 3.2) return TisselaineAnims.MORSURE;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == TisselaineAnims.MORSURE ? 26 : anim == TisselaineAnims.PELOTES ? 70 : 170;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == TisselaineAnims.MORSURE) {
            play("morsure", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_MORSURE, local(1.0F, 1.6, 0.6, 0.0), 1.2F, 12, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 3.2, 0.45)) {
                hit(e, 1.3);
                knock(e, position(), 0.4, 0.2);
            }
        } else if (anim == TisselaineAnims.PELOTES) {
            play("pelotes", 1.8F);
            Vec3 from = local(1.0F, 0.9, 1.3, 0.0);
            Vec3 to = target != null ? target.position().add(0, 0.6, 0) : position().add(forward(1.0F).scale(8));
            for (int i = -1; i <= 1; i++) {
                Vec3 side = to.subtract(position()).multiply(1, 0, 1).normalize().yRot(1.5708F).scale(i * 2.0);
                MobShot.fire(level, this, STYLE_PELOTE, from, MobShot.lob(from, to.add(side), 0.05F, 18), 0.6, 0.05F, 60);
            }
        } else {
            play("toile", 2.0F);
            Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(6));
            Vec3 d = to.subtract(position()).multiply(1, 0, 1);
            setDeltaMovement(d.scale(0.11).add(0, 0.55, 0));
            needsSync = true;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_TOILE, SilenceMobs.ground(level, to), 3.0F, 90, 12, 0.4).effects(0.0, 40));
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (direct instanceof LivingEntity e && canHurt(this, e))
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, 60, 2), this);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, SilenceMobs.snd("tisselaine.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double preferredRange() {
        return 2.4;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, SilenceMobs.LAINE), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
