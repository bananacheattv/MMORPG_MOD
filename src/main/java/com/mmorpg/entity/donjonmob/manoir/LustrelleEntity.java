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
 * Lustrelle : lustre hante, volant.
 * <ul>
 *   <li>Pampilles (frappe 0,7 s) : eventail de cinq eclats de cristal.</li>
 *   <li>Chute (frappe 1,0 s) : s'ecrase sur la zone annoncee sous la proie.</li>
 *   <li>Eclat (frappe 0,9 s) : onde de lumiere, aveugle.</li>
 * </ul>
 */
public class LustrelleEntity extends com.mmorpg.entity.donjonmob.FlyingDungeonMob {
    public static final float RENDER_SCALE = 0.85F;
    public static final int STYLE_CRISTAL = 510, STYLE_BRIS = 511, STYLE_FRACAS = 512, STYLE_LUEUR = 513, STYLE_FIN = 514;
    private final int[] cooldown = new int[8];
    private Vec3 dropFrom = Vec3.ZERO, dropTo = Vec3.ZERO;

    public LustrelleEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "lustrelle", LustrelleAnims.LENGTH_TICKS, LustrelleAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    private void play(String name, float volume) {
        sound(ManoirMobs.snd("lustrelle." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void flight(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (isNoAi() || busy()) return;
        if (t == null || !t.isAlive()) {
            steer(home.add(0, 1.0, 0), 0.02, 0.15);
            return;
        }
        face(t.position(), 14.0F);
        Vec3 away = position().subtract(t.position()).multiply(1, 0, 1);
        Vec3 spot = t.position().add(away.lengthSqr() < 1e-3 ? new Vec3(0, 0, 6) : away.normalize().scale(6.0)).add(0, 2.2, 0);
        steer(spot, 0.04, 0.28);
        if (tickCount % 30 == 0) play("vol", 0.8F);
        double d = distanceTo(t);
        if (!getSensing().hasLineOfSight(t)) return;
        if (cooldown[LustrelleAnims.CHUTE] == 0 && d < 9.0) startAttack(LustrelleAnims.CHUTE, t);
        else if (cooldown[LustrelleAnims.ECLAT] == 0 && d < 6.0) startAttack(LustrelleAnims.ECLAT, t);
        else if (cooldown[LustrelleAnims.PAMPILLES] == 0 && d < 16.0) startAttack(LustrelleAnims.PAMPILLES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(Vec3.ZERO);
        cooldown[anim] = anim == LustrelleAnims.PAMPILLES ? 55 : anim == LustrelleAnims.CHUTE ? 180 : 150;
        play(anim == LustrelleAnims.CHUTE ? "monte" : anim == LustrelleAnims.PAMPILLES ? "secoue" : "rire", 1.4F);
        dropFrom = position();
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        if (anim != LustrelleAnims.CHUTE) return;
        int s = strikeTick(anim);
        if (tick == s - 12) {
            dropTo = ManoirMobs.ground(level, target != null ? target.position() : position().add(forward(1.0F).scale(4)));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_FRACAS, dropTo, 2.6F, 34, 12, 1.3).effects(0.55, 0));
        }
        if (tick < s - 12) move(MoverType.SELF, new Vec3(0, 0.09, 0));
        else if (tick <= s) {
            Vec3 step = dropTo.add(0, 0.05, 0).subtract(position()).scale(tick == s ? 1.0 : (tick - (s - 12)) / 40.0 + 0.05);
            move(MoverType.SELF, step);
        } else if (tick > s + 10) {
            move(MoverType.SELF, new Vec3(0, (dropFrom.y - getY()) * 0.12, 0));
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == LustrelleAnims.PAMPILLES) {
            play("volee", 1.5F);
            Vec3 from = local(1.0F, 0.6, 1.0, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0) : from.add(forward(1.0F).scale(8));
            Vec3 dir = aim.subtract(from).normalize();
            for (int i = -2; i <= 2; i++) MobShot.fire(level, this, STYLE_CRISTAL, from, dir.yRot(i * 0.2F).scale(0.9), 0.4, 0.0F, 26);
        } else if (anim == LustrelleAnims.CHUTE) {
            play("fracas", 2.0F);
        } else {
            play("lueur", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_LUEUR, position().add(0, 1.2, 0), 6.0F, 18, 0, 0.0));
            for (LivingEntity e : around(level, ManoirMobs.ground(level, position()), 6.0, 5.0)) {
                hit(e, 0.8);
                e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 50, 0), this);
            }
        }
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BRIS, at, 0.6F, 10, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.CRISTAL), at.x, at.y, at.z, 6, 0.1, 0.1, 0.1, 0.1);
        level.playSound(null, at.x, at.y, at.z, ManoirMobs.snd("lustrelle.eclat"), getSoundSource(), 0.9F, 0.9F + random.nextFloat() * 0.3F);
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(4) == 0) {
            level().addParticle(p(DungeonBossRegistry.GLINT, ManoirMobs.CRISTAL), getX() + (random.nextFloat() - 0.5) * 1.3, getY() + random.nextFloat(),
                    getZ() + (random.nextFloat() - 0.5) * 1.3, 0, -0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, ManoirMobs.ground(level, position()), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ManoirMobs.CRISTAL), getX(), getY() + 0.8, getZ(), 30, 0.6, 0.4, 0.6, 0.18);
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getAmbientSound() {
        return ManoirMobs.snd(random.nextInt(3) == 0 ? "lustrelle.rire" : "lustrelle.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 120;
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return ManoirMobs.snd("lustrelle.cri");
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return ManoirMobs.snd("lustrelle.mort");
    }
}
