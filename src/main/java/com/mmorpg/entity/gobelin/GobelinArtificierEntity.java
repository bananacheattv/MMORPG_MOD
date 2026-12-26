package com.mmorpg.entity.gobelin;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.SkillFxEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Gobelin artificier : portee MOYENNE (9 blocs), attaques de ZONE lancees en cloche, toujours annoncees par un cercle au sol.
 * <ul>
 *   <li>Bombe : grosse bombe a meche, explosion de feu qui projette (rayon 3).</li>
 *   <li>Grappe : paquet de bombes qui se divise en plein vol en quatre bombettes autour de la cible.</li>
 *   <li>Fiole : fiole alchimique qui eclate en nuage de gaz corrosif (poison, lenteur) pendant 5 s.</li>
 * </ul>
 */
public class GobelinArtificierEntity extends GoblinCreature {
    public static final int ALCHI = 0x7EE03A, FIRE = 0xFF7A1A;
    public static final double BOMB_RADIUS = 3.0, BOMBLET_RADIUS = 1.7, GAS_RADIUS = 3.0;
    private int bombCd = 20, clusterCd = 80, flaskCd = 50;

    public GobelinArtificierEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "gobelin_artificier", GobelinArtificierAnims.LENGTH_TICKS, GobelinArtificierAnims.STRIKE_TICKS);
        this.xpReward = 10;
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
    public double showcaseDistance(int anim) {
        return 7.0;
    }

    @Override
    protected void chooseAttack(ServerLevel level, LivingEntity t, double d) {
        if (d > 5.0 && d < 14.0 && clusterCd <= 0) startAttack(GobelinArtificierAnims.GRAPPE, t);
        else if (d < 12.0 && flaskCd <= 0) startAttack(GobelinArtificierAnims.FIOLE, t);
        else if (d < 15.0 && bombCd <= 0) startAttack(GobelinArtificierAnims.BOMBE, t);
    }

    @Override
    protected void onAttackStart(ServerLevel level, int anim, LivingEntity target) {
        if (anim == GobelinArtificierAnims.BOMBE) bombCd = 45 + random.nextInt(25);
        else if (anim == GobelinArtificierAnims.GRAPPE) clusterCd = 170 + random.nextInt(60);
        else flaskCd = 150 + random.nextInt(60);
        if (anim != GobelinArtificierAnims.FIOLE) playSound(GoblinRegistry.SND_ART_FUSE.get(), 1.0F, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected void onStrike(ServerLevel level, int anim, @Nullable LivingEntity target) {
        Vec3 o = ahead(0.5).add(0, 1.3, 0);
        Vec3 goal = groundAt(level, target != null ? target.position().add(lead(target, 18, 3.0)) : ahead(7));
        int ticks = flightTicks(o, goal);
        if (anim == GobelinArtificierAnims.BOMBE) {
            GoblinShotEntity.lob(level, this, GoblinShotEntity.BOMB, 1.6, o, goal, ticks);
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, goal.add(0, 0.05, 0), BOMB_RADIUS, FIRE, ticks + 3));
        } else if (anim == GobelinArtificierAnims.GRAPPE) {
            List<Vec3> spots = new ArrayList<>();
            double a0 = random.nextDouble() * Math.PI * 2;
            for (int i = 0; i < 4; i++) {
                double a = a0 + i * Math.PI / 2;
                Vec3 p = groundAt(level, goal.add(Math.cos(a) * 2.3, 0, Math.sin(a) * 2.3));
                spots.add(p);
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, p.add(0, 0.05, 0), BOMBLET_RADIUS, FIRE, ticks + 4));
            }
            GoblinShotEntity s = GoblinShotEntity.lob(level, this, GoblinShotEntity.CLUSTER, 0.65, o, goal.add(0, 2.0, 0), ticks);
            s.split(spots, ticks / 2, ticks);
        } else {
            GoblinShotEntity.lob(level, this, GoblinShotEntity.FLASK, 0.3, o, goal, Math.max(10, ticks - 4));
            level.addFreshEntity(SkillFxEntity.create(level, FxKind.CIRCLE, goal.add(0, 0.05, 0), GAS_RADIUS, ALCHI, ticks));
        }
        playSound(GoblinRegistry.SND_ART_THROW.get(), 1.1F, anim == GobelinArtificierAnims.FIOLE ? 1.25F : 0.95F + random.nextFloat() * 0.1F);
    }

    private static int flightTicks(Vec3 from, Vec3 to) {
        double d = Math.sqrt(from.distanceToSqr(to.x, from.y, to.z));
        return (int) Math.max(12, Math.min(24, 8 + d * 1.2));
    }

    /** Bombe tenue (monde) : main droite, pour les etincelles de meche. */
    public Vec3 bombHand() {
        Vec3 side = Vec3.directionFromRotation(0, getYRot() + 90.0F);
        return ahead(0.35).add(side.scale(0.35)).add(0, 0.55, 0);
    }

    private Vec3 groundAt(ServerLevel level, Vec3 p) {
        BlockHitResult down = level.clip(new ClipContext(p.add(0, 2.0, 0), p.add(0, -6.0, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return down.getType() == HitResult.Type.BLOCK ? down.getLocation() : p;
    }

    @Override
    protected void serverTick(ServerLevel level) {
        if (bombCd > 0) bombCd--;
        if (clusterCd > 0) clusterCd--;
        if (flaskCd > 0) flaskCd--;
    }

    @Override
    protected void clientTick() {
        GoblinFx.artificierTick(this);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return GoblinRegistry.SND_ART_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return GoblinRegistry.SND_ART_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return GoblinRegistry.SND_ART_DEATH.get();
    }
}
