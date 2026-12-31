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
 * Valseurs : couple fantome, rapide.
 * <ul>
 *   <li>Tourbillon (frappe 0,6 s) : la valse s'emballe, trois passes tout autour en avancant.</li>
 *   <li>Reverence (frappe 0,95 s) : une ronde de petales s'etend au sol (a sauter).</li>
 *   <li>Elan (depart 0,55 s) : grand pas glisse a travers la proie.</li>
 * </ul>
 */
public class ValseurEntity extends ManoirMob {
    public static final float RENDER_SCALE = 1.0F;
    public static final int STYLE_TOURBILLON = 500, STYLE_RONDE = 501, STYLE_SILLAGE = 502, STYLE_FIN = 503;
    private final Set<UUID> swept = new HashSet<>();

    public ValseurEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "valseur", ValseurAnims.LENGTH_TICKS, ValseurAnims.STRIKE_TICKS);
        this.xpReward = 26;
    }

    @Override
    protected int chooseAttack(LivingEntity t, double d) {
        if (cooldown[ValseurAnims.ELAN] == 0 && d > 3.5 && d < 9.0) return ValseurAnims.ELAN;
        if (cooldown[ValseurAnims.REVERENCE] == 0 && d < 5.0) return ValseurAnims.REVERENCE;
        if (cooldown[ValseurAnims.TOURBILLON] == 0 && d < 3.2) return ValseurAnims.TOURBILLON;
        return -1;
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        swept.clear();
        cooldown[anim] = anim == ValseurAnims.TOURBILLON ? 60 : anim == ValseurAnims.REVERENCE ? 170 : 130;
        play(anim == ValseurAnims.REVERENCE ? "salut" : "soupir", 1.3F);
    }

    @Override
    protected void onAttackTick(ServerLevel level, int anim, int tick, @Nullable LivingEntity target) {
        super.onAttackTick(level, anim, tick, target);
        int s = strikeTick(anim);
        if (anim == ValseurAnims.TOURBILLON && tick >= s && tick <= s + 16) {
            Vec3 f = forward(1.0F);
            move(MoverType.SELF, new Vec3(f.x * 0.12, -0.08, f.z * 0.12));
            if ((tick - s) % 6 == 0) {
                for (LivingEntity e : around(level, position(), 2.6, 2.4)) {
                    if (hit(e, 0.5)) knock(e, position(), 0.45, 0.2);
                }
                level.sendParticles(p(DungeonBossRegistry.DUST, ManoirMobs.PRUNE), getX(), getY() + 0.4, getZ(), 14, 1.3, 0.2, 1.3, 0.03);
            }
        }
        if (anim == ValseurAnims.ELAN && tick >= s && tick <= s + 8) {
            Vec3 f = forward(1.0F);
            move(MoverType.SELF, new Vec3(f.x * 0.75, -0.08, f.z * 0.75));
            if (tick % 2 == 0) level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_SILLAGE, position(), 1.0F, 16, 0, 0.0).facing(getYRot()));
            for (LivingEntity e : around(level, position(), 1.4, 2.4)) {
                if (!swept.add(e.getUUID())) continue;
                hit(e, 1.1);
                knock(e, position(), 0.8, 0.35);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), this);
                sound(ManoirMobs.snd("valseur.touche"), 1.4F, 1.0F);
            }
        }
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        if (anim == ValseurAnims.TOURBILLON) {
            play("tourne", 1.5F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_TOURBILLON, position(), 2.4F, 20, 0, 0.0));
        } else if (anim == ValseurAnims.REVERENCE) {
            play("ronde", 1.6F);
            level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.WAVE, STYLE_RONDE, ManoirMobs.ground(level, position()), 5.5F, 28, 18, 1.0).effects(0.35, 30));
        } else {
            play("elan", 1.5F);
        }
    }

    @Override
    protected void clientTick() {
        if (random.nextInt(6) == 0) {
            level().addParticle(p(DungeonBossRegistry.GLINT, ManoirMobs.SPECTRE), getX() + (random.nextFloat() - 0.5) * 1.2, getY() + 0.1,
                    getZ() + (random.nextFloat() - 0.5) * 1.2, 0, 0.03, 0);
        }
    }

    @Override
    protected void dissolve(ServerLevel level) {
        level.addFreshEntity(MobHazard.spawn(level, this, MobHazard.VISUAL, STYLE_FIN, position(), 1.6F, 46, 0, 0.0));
        level.sendParticles(p(DungeonBossRegistry.DUST, ManoirMobs.PRUNE), getX(), getY() + 0.8, getZ(), 24, 0.5, 0.6, 0.5, 0.04);
    }
}
