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

/** Astrolabe, volant : ses anneaux balaient autour de lui, cometes chercheuses, colonnes stellaires alignees. */
public class AstrolabeEntity extends FlyingDungeonMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_ORBITE = 790, STYLE_COMETE = 791, STYLE_ECLAT = 792, STYLE_COLONNE = 793, STYLE_FIN = 794;
    private final int[] cooldown = new int[8];
    private int orbit = 1;

    public AstrolabeEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "astrolabe", AstrolabeAnims.LENGTH_TICKS, AstrolabeAnims.STRIKE_TICKS);
        this.xpReward = 36;
        cooldown[3] = 30;
        cooldown[4] = 70;
    }

    private void play(String name, float volume) {
        sound(BiblioMobs.snd("astrolabe." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return BiblioMobs.snd("astrolabe.ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return BiblioMobs.snd("astrolabe.cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return BiblioMobs.snd("astrolabe.mort");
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
        LivingEntity t = hover(cooldown[AstrolabeAnims.ORBITE] == 0 ? 2.0 : 6.0, cooldown[AstrolabeAnims.ORBITE] == 0 ? 0.2 : 1.0);
        if (t == null) return;
        double d = distanceTo(t);
        if (cooldown[AstrolabeAnims.ALIGNEMENT] == 0 && d < 12.0) startAttack(AstrolabeAnims.ALIGNEMENT, t);
        else if (cooldown[AstrolabeAnims.ORBITE] == 0 && d < 3.5) startAttack(AstrolabeAnims.ORBITE, t);
        else if (cooldown[AstrolabeAnims.COMETE] == 0 && d < 15.0) startAttack(AstrolabeAnims.COMETE, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        setDeltaMovement(getDeltaMovement().scale(0.3));
        cooldown[anim] = anim == AstrolabeAnims.ORBITE ? 70 : anim == AstrolabeAnims.COMETE ? 80 : 200;
        play("voix", 1.2F);
        if (anim == AstrolabeAnims.ALIGNEMENT) {
            Vec3 to = target.position().subtract(position()).multiply(1, 0, 1).normalize();
            for (int i = -1; i <= 1; i++) {
                Vec3 at = BiblioMobs.ground(level, target.position().add(to.scale(i * 3.0)));
                int d = strikeTick(anim) + 6 + (i + 1) * 5;
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_COLONNE, at, 1.6F, d + 14, d, 1.1).effects(0.3, 30));
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == AstrolabeAnims.ORBITE) {
            play("orbite", 1.7F);
            Vec3 at = BiblioMobs.ground(level, position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ORBITE, position().add(0, 1.3, 0), 3.6F, 18, 0, 0.0));
            for (LivingEntity e : around(level, at, 3.6, 4.0)) {
                hit(e, 1.1);
                knock(e, position(), 1.0, 0.35);
            }
        } else if (anim == AstrolabeAnims.COMETE) {
            play("comete", 1.5F);
            Vec3 f = forward(1.0F);
            for (int i = -1; i <= 1; i += 2) {
                Vec3 from = local(1.0F, 0.6, 1.4, i * 0.8);
                MobShot.fire(level, this, STYLE_COMETE, from, f.yRot(i * 0.8F).scale(0.3).add(0, 0.12, 0), 0.8, 0.0F, 80).homing(target, 0.08F);
            }
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (event == MobHazard.EV_STRIKE && hazard.style() == STYLE_COLONNE)
            level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), BiblioMobs.snd("astrolabe.alignement"), getSoundSource(), 1.8F, 1.0F);
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.0F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, BiblioMobs.OR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, BiblioMobs.snd("astrolabe.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        
    }

}
