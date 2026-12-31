package com.mmorpg.entity.donjonmob.citadelle;

import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.MobShot;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import static com.mmorpg.entity.donjon.DungeonBossRegistry.p;

/** Creature de chorus : fruits lances en cloche, racines annoncees, mare de floraison. */
public class ChorusierEntity extends CitadelleMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_FRUIT = 1110, STYLE_ECLAT = 1111, STYLE_CIBLE = 1112, STYLE_RACINE = 1113, STYLE_FLEUR = 1114, STYLE_FIN = 1115;

    public ChorusierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "chorusier", ChorusierAnims.LENGTH_TICKS, ChorusierAnims.STRIKE_TICKS);
        this.xpReward = 66;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[ChorusierAnims.FLORAISON] == 0 && d < 10.0) return ChorusierAnims.FLORAISON;
        if (cooldown[ChorusierAnims.RACINES] == 0 && d < 13.0) return ChorusierAnims.RACINES;
        if (cooldown[ChorusierAnims.FRUITS] == 0 && d < 15.0) return ChorusierAnims.FRUITS;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        cooldown[anim] = anim == ChorusierAnims.FRUITS ? 60 : anim == ChorusierAnims.RACINES ? 130 : 210;
        play("voix", 1.4F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 to = target != null ? target.position() : position().add(forward(1.0F).scale(7));
        if (anim == ChorusierAnims.FRUITS) {
            play("fruits", 1.8F);
            Vec3 from = local(1.0F, 0.8, 2.0, 0.0);
            Vec3 aim = to.add(0, 0.6, 0);
            for (int i = -1; i <= 1; i++) {
                Vec3 side = aim.subtract(position()).multiply(1, 0, 1).normalize().yRot(1.5708F).scale(i * 2.0);
                MobShot.fire(level, this, STYLE_FRUIT, from, MobShot.lob(from, aim.add(side), 0.05F, 20), 0.6, 0.05F, 60);
            }
        } else if (anim == ChorusierAnims.RACINES) {
            play("racines", 2.2F);
            Vec3 d = to.subtract(position()).multiply(1, 0, 1).normalize();
            double len = Math.max(5.0, to.subtract(position()).horizontalDistance());
            for (int i = 1; i <= 5; i++) {
                Vec3 c = CitadelleMobs.ground(level, position().add(d.scale(len * i / 5.0)));
                level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.IMPACT, STYLE_CIBLE, c, 1.5F, 18 + i * 4, 8 + i * 4, 1.2).effects(0.5, 30));
            }
        } else {
            play("floraison", 2.2F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.POOL, STYLE_FLEUR, CitadelleMobs.ground(level, to), 3.0F, 100, 14, 0.4).effects(0.0, 40));
        }
    }

    @Override
    public void hazardEvent(ServerLevel level, MobHazard hazard, int event, int index) {
        if (hazard.style() != STYLE_CIBLE || event != MobHazard.EV_STRIKE) return;
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_RACINE, hazard.position(), 1.5F, 26, 0, 0.0));
        level.playSound(null, hazard.getX(), hazard.getY(), hazard.getZ(), CitadelleMobs.snd("chorusier.eclat"), getSoundSource(), 1.2F, 0.8F + random.nextFloat() * 0.3F);
    }

    @Override
    public void shotHit(ServerLevel level, MobShot shot, Vec3 at, @Nullable Entity direct) {
        if (direct instanceof LivingEntity e && canHurt(this, e)) e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1), this);
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_ECLAT, at, 1.1F, 16, 0, 0.0));
        level.playSound(null, at.x, at.y, at.z, CitadelleMobs.snd("chorusier.eclat"), getSoundSource(), 1.2F, 0.95F + random.nextFloat() * 0.2F);
    }

    @Override
    protected double minRange() {
        return 3.0;
    }

    @Override
    protected double preferredRange() {
        return 8.0;
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 2.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.SHARD, CitadelleMobs.PURPUR), getX(), getY() + 1.0, getZ(), 30, 0.6, 0.6, 0.6, 0.13);
    }
}
