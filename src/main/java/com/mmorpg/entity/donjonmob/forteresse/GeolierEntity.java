package com.mmorpg.entity.donjonmob.forteresse;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.DungeonMob;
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

/** Geolier, brute : boulet qui ecrase, grappin qui ramene la proie, cage de barreaux ardents sous ses pieds. */
public class GeolierEntity extends ForteresseMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_BOULET = 660, STYLE_CHAINE = 661, STYLE_CAGE = 662, STYLE_FIN = 663;

    public GeolierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "geolier", GeolierAnims.LENGTH_TICKS, GeolierAnims.STRIKE_TICKS);
        this.xpReward = 34;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[GeolierAnims.CAGE] == 0 && d < 10.0) return GeolierAnims.CAGE;
        if (cooldown[GeolierAnims.GRAPPIN] == 0 && d > 4.0 && d < 10.0) return GeolierAnims.GRAPPIN;
        if (cooldown[GeolierAnims.BOULET] == 0 && d < 3.6) return GeolierAnims.BOULET;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == GeolierAnims.BOULET ? 46 : anim == GeolierAnims.GRAPPIN ? 130 : 240;
        play("gronde", 1.4F);
        if (anim == GeolierAnims.CAGE) {
            Vec3 at = ForteresseMobs.ground(level, target.position());
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CAGE, at, 2.2F, strikeTick(anim) + 34, strikeTick(anim) + 6, 0.9).effects(0.1, 70));
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == GeolierAnims.BOULET) {
            play("boulet", 1.9F);
            Vec3 at = ForteresseMobs.ground(level, local(1.0F, 2.4, 0.0, 0.6));
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_BOULET, at, 2.6F, 28, 0, 0.0));
            for (LivingEntity e : around(level, at, 2.6, 2.5)) {
                hit(e, 1.5);
                knock(e, position(), 0.8, 0.55);
            }
        } else if (anim == GeolierAnims.GRAPPIN) {
            play("chaine", 1.8F);
            double d = target != null ? Math.min(10.0, distanceTo(target)) : 8.0;
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_CHAINE, local(1.0F, 1.0, 1.6, 0.6), (float) d, 18, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : cone(level, 10.0, 0.93)) {
                hit(e, 0.7);
                if (!com.mmorpg.combat.CrowdControl.allow(e)) continue;
                Vec3 pull = position().subtract(e.position()).multiply(1, 0, 1);
                e.setDeltaMovement(pull.normalize().scale(Math.min(1.8, pull.length() * 0.22)).add(0, 0.35, 0));
                e.needsSync = true;
                level.playSound(null, e.getX(), e.getY(), e.getZ(), ForteresseMobs.snd("geolier.accroche"), getSoundSource(), 1.3F, 1.0F);
            }
        } else {
            play("cage", 2.0F);
        }
    }

    @Override
    protected double preferredRange() {
        return 2.8;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.4F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, ForteresseMobs.FER), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
