package com.mmorpg.entity.donjonmob.biblio;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Grimoirin, volant : claque de ses couvertures, volee de pages, rune qui eclate sous la proie. */
public class GrimoirinEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CLAQUE = 750, STYLE_PAGE = 751, STYLE_ECLAT = 752, STYLE_RUNE = 753, STYLE_FIN = 754;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public GrimoirinEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "grimoirin", GrimoirinAnims.LENGTH_TICKS, GrimoirinAnims.STRIKE_TICKS);
        this.xpReward = 30;
        cooldown[3] = 30;
        cooldown[4] = 70;
    }

    private void play(String name, float volume) {
        sound(BiblioMobs.snd("grimoirin." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return BiblioMobs.snd("grimoirin.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return BiblioMobs.snd("grimoirin.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return BiblioMobs.snd("grimoirin.mort");
    }

    /** Vol en orbite autour de la proie ; renvoie la proie quand on peut attaquer. */
    private @Nullable LivingEntity hover(double radius, double height) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
        LivingEntity t = getTarget();
        if (busy()) return null;
        if (t == null || !t.isAlive() || isNoAi()) {
            if (home != null) steer(home.add(0, Math.sin(tickCount * 0.06) * 0.2, 0), 0.02, 0.08);
            return null;
        }
        if (random.nextInt(140) == 0) orbit = -orbit;
        double ang = Math.atan2(getZ() - t.getZ(), getX() - t.getX()) + orbit * 0.25;
        steer(t.position().add(Math.cos(ang) * radius, height, Math.sin(ang) * radius), 0.035, 0.22);
        face(t.position(), 12.0F);
        return getSensing().hasLineOfSight(t) ? t : null;
    }

    @Override
    protected void flight(ServerLevel level) {
        LivingEntity t = hover(cooldown[GrimoirinAnims.CLAQUE] == 0 ? 1.8 : 5.0, 1.0);
        if (t == null) return;
        double d = distanceTo(t);
        if (cooldown[GrimoirinAnims.SORT] == 0 && d < 11.0) startAttack(GrimoirinAnims.SORT, t);
        else if (cooldown[GrimoirinAnims.CLAQUE] == 0 && d < 3.2) startAttack(GrimoirinAnims.CLAQUE, t);
        else if (cooldown[GrimoirinAnims.PAGES] == 0 && d < 14.0) startAttack(GrimoirinAnims.PAGES, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == GrimoirinAnims.CLAQUE ? 50 : anim == GrimoirinAnims.PAGES ? 90 : 190;
        play("voix", 1.2F);
        if (anim == GrimoirinAnims.SORT) {
            Vec3 at = BiblioMobs.ground(level, target.position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_RUNE, at, 2.2F, strikeTick(anim) + 24, strikeTick(anim) + 8, 1.2).effects(0.45, 30));
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GrimoirinAnims.CLAQUE) {
            play("claque", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CLAQUE, local(1.0F, 1.4, 0.5, 0.0), 1.4F, 10, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : around(level, position().add(forward(1.0F).scale(1.3)), 1.8, 2.5)) {
                hit(e, 1.1);
                knock(e, position(), 0.5, 0.25);
            }
        } else if (anim == GrimoirinAnims.PAGES) {
            play("pages", 1.5F);
            Vec3 from = local(1.0F, 0.8, 0.6, 0.0);
            Vec3 aim = target != null ? target.position().add(0, target.getBbHeight() * 0.55, 0).subtract(from).normalize() : forward(1.0F);
            for (int i = -2; i <= 2; i++) MobShot.fire(level, this, STYLE_PAGE, from, aim.yRot(i * 0.2F).scale(0.6), 0.4, 0.0F, 40);
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (event == MobHazard.EV_STRIKE && hazard.style() == STYLE_RUNE)
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), BiblioMobs.snd("grimoirin.sort"), getSoundSource(), 1.8F, 1.0F);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, BiblioMobs.PARCH), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, BiblioMobs.snd("grimoirin.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        
    }

}
