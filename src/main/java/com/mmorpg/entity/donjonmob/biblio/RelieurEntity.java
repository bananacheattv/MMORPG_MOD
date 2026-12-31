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

/** Relieur, brute : ecrase des deux poings, lance un tome, fait surgir des rayonnages en ligne. */
public class RelieurEntity extends BiblioMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_CHOC = 770, STYLE_TOME = 771, STYLE_ECLAT = 772, STYLE_RAYON = 773, STYLE_FIN = 774;

    public RelieurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "relieur", RelieurAnims.LENGTH_TICKS, RelieurAnims.STRIKE_TICKS);
        this.xpReward = 48;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[RelieurAnims.RAYONNAGE] == 0 && d > 3.0 && d < 11.0) return RelieurAnims.RAYONNAGE;
        if (cooldown[RelieurAnims.DICTIONNAIRE] == 0 && d > 5.0 && d < 16.0) return RelieurAnims.DICTIONNAIRE;
        if (cooldown[RelieurAnims.ECRASEMENT] == 0 && d < 4.2) return RelieurAnims.ECRASEMENT;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == RelieurAnims.ECRASEMENT ? 50 : anim == RelieurAnims.DICTIONNAIRE ? 110 : 180;
        play("voix", 1.6F);
    }

    @Override
    protected float turnSpeed(boolean beforeStrike) {
        return beforeStrike ? 10.0F : 1.0F;
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == RelieurAnims.ECRASEMENT) {
            play("ecrasement", 2.0F);
            Vec3 at = BiblioMobs.ground(level, local(1.0F, 2.2, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHOC, at, 3.0F, 28, 0, 0.0));
            for (LivingEntity e : around(level, at, 2.8, 2.5)) {
                hit(e, 1.5);
                knock(e, position(), 0.6, 0.55);
            }
        } else if (anim == RelieurAnims.DICTIONNAIRE) {
            play("lancer", 1.7F);
            Vec3 from = local(1.0F, 1.0, 3.2, 0.9);
            Vec3 to = target != null ? target.position().add(0, 0.5, 0) : position().add(forward(1.0F).scale(9));
            MobShot.fire(level, this, STYLE_TOME, from, MobShot.lob(from, to, 0.04F, 18), 1.3, 0.04F, 50);
        } else {
            play("rayonnage", 2.0F);
            Vec3 at = BiblioMobs.ground(level, local(1.0F, 1.4, 0.0, 0.0));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.LINE, STYLE_RAYON, at, 11.0F, 36, 4, 1.2).effects(0.6, 30).facing(getYRot()));
        }
    }

    @Override
    protected double preferredRange() {
        return 3.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.8F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, BiblioMobs.PARCH), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, BiblioMobs.snd("relieur.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
        if (direct instanceof LivingEntity le && DungeonMob.canHurt(this, le)) knock(le, position(), 0.8, 0.3);
    }

}
