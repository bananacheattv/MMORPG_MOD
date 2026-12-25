package com.mmorpg.entity.acide;

import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * Matriastre, la Mere-Couvee : boss de la famille du Pallastre, la reine dont naissent la Veneflore, l'Ailestre, le Bourdastre
 * et le Scolastre. Quatre phases (socle {@link RpgBoss} : recharges plus courtes, renforts de la famille, enrage).
 * <ul>
 *   <li>Faux (phase 1, au contact) : dresse ses deux faux d'os et fauche un large cone devant elle.</li>
 *   <li>Crachat (phase 1, 4-22 blocs) : trois eventails de glaviots d'acide en cloche.</li>
 *   <li>Queue (phase 1) : la queue a dard se dresse en scorpion et plonge dans le sol : une ligne de pics de cristal jaillit vers la cible.</li>
 *   <li>Spores (phase 1) : trois battements d'ailes : bourrasque qui repousse, nuages de spores sur la cible et autour.</li>
 *   <li>Bond (phase 2) : bondit sur la cible (cercle annonce au point de chute), onde de choc a l'atterrissage.</li>
 *   <li>Ponte (phase 2) : le sac a oeufs enfle et eclate : naissent des Scolastres, Bourdastres et Ailestres.</li>
 *   <li>Pluie acide (phase 3) : se cabre, couronne aveuglante : l'acide retombe en gouttes geantes sur des cercles annonces.</li>
 * </ul>
 */
public class MatriastreEntity extends RpgBoss {
    public static final int LIME = 0xA8E83A;
    private static final AnimSet ANIMS = new AnimSet(MatriastreAnims.LENGTH_TICKS, MatriastreAnims.STRIKE_TICKS, MatriastreAnims.LOOPING,
            MatriastreAnims.HOLD, MatriastreAnims.FAUX, MatriastreAnims.MORT, MatriastreAnims.EVEIL);
    /** Echelle de rendu du modele (32 texels par bloc a 0,5). */
    public static final float RENDER_SCALE = 0.55F;
    private int lastHurtAnim = -100;

    public MatriastreEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "matriastre");
        this.xpReward = 80;
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
    }

    @Override
    protected AnimSet animSet() {
        return ANIMS;
    }

    @Override
    protected double preferredDistance() {
        return 0;
    }

    /** Les attaques touchent les ennemis habituels des monstres et les mannequins, jamais la famille du Pallastre. */
    @Override
    protected boolean canHit(LivingEntity e) {
        return e != this && AcidCreature.canHurt(this, e);
    }

    /** Gueule (monde), devant la tete. */
    public Vec3 mouth(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.55, p.y + 1.35, p.z + Mth.cos(yaw) * 1.55);
    }

    /** Couronne de petales (monde), au-dessus de la tete. */
    public Vec3 crown(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x - Mth.sin(yaw) * 1.05, p.y + 2.6, p.z + Mth.cos(yaw) * 1.05);
    }

    /** Sac a oeufs (monde), a l'arriere. */
    public Vec3 sac(float partial) {
        float yaw = Mth.lerp(partial, this.yBodyRotO, this.yBodyRot) * Mth.DEG_TO_RAD;
        Vec3 p = this.getPosition(partial);
        return new Vec3(p.x + Mth.sin(yaw) * 1.75, p.y + 1.4, p.z - Mth.cos(yaw) * 1.75);
    }

    /** Animation d'apparition (aussi jouee par la vitrine). */
    public void intro() {
        playAnim(MatriastreAnims.EVEIL);
        playSound(AcidFamilyRegistry.SND_MATRI_ROAR.get(), 2.5F, 1.0F);
    }

    // ------------------------------------------------------------------------------------------ attaques

    @Override
    protected void defineMoves(List<Move> out) {
        move(out, "faux", MatriastreAnims.FAUX, 70, 1, 0, 6, this::faux);
        move(out, "crachat", MatriastreAnims.CRACHAT, 110, 1, 4, 22, this::crachat);
        move(out, "queue", MatriastreAnims.QUEUE, 150, 1, 3, 18, this::queue);
        move(out, "spores", MatriastreAnims.SPORES, 220, 1, 0, 14, this::spores);
        move(out, "bond", MatriastreAnims.BOND, 200, 2, 5, 20, this::bond);
        move(out, "ponte", MatriastreAnims.PONTE, 420, 2, 0, 40, this::ponte);
        move(out, "pluie", MatriastreAnims.PLUIE, 380, 3, 0, 40, this::pluie);
    }

    private void sound(SoundEvent s, float vol) {
        level().playSound(null, getX(), getY() + 1.5, getZ(), s, SoundSource.HOSTILE, vol, 0.95F + random.nextFloat() * 0.1F);
    }

    private void faux(ServerLevel level) {
        telegraphCone(level, 6.5, 65, MatriastreAnims.STRIKE_TICKS[MatriastreAnims.FAUX], PallastreRegistry.ACID_GLOW.get());
        sound(AcidFamilyRegistry.SND_MATRI_SCYTHE.get(), 1.6F);
        playThen(level, MatriastreAnims.FAUX, () -> {
            Vec3 f = facing();
            fx(level, FxKind.SLASH, position().add(f.scale(2.5)).add(0, 1.0, 0), 4.5, LIME, 10);
            hitCone(f, 6.5, 65, 1.3 * damageMultiplier(), e -> {
                knock(e, 0.9, 0.35);
                e.addEffect(new MobEffectInstance(MobEffects.POISON, 60, 0), this);
            });
            sound(AcidFamilyRegistry.SND_MATRI_SLAM.get(), 0.9F);
        });
    }

    private void crachat(ServerLevel level) {
        sound(AcidFamilyRegistry.SND_MATRI_CHARGE.get(), 1.4F);
        int s = playAnim(MatriastreAnims.CRACHAT);
        for (int k = 0; k < 3; k++) {
            int side = k == 0 ? 0 : k == 1 ? 1 : -1;
            Scheduler.later(level, s + 5 * k, () -> {
                if (isAlive()) volley(level, side * 14.0);
            });
        }
    }

    /** Eventail de 5 glaviots en cloche vers la cible, decale de {@code yawOffset} degres. */
    private void volley(ServerLevel level, double yawOffset) {
        Vec3 o = mouth(1.0F);
        Vec3 t = aim();
        double dx = t.x - o.x, dz = t.z - o.z, d = Math.max(2.0, Math.sqrt(dx * dx + dz * dz));
        double base = Math.atan2(dz, dx) + Math.toRadians(yawOffset);
        double vy = 0.32 + d * 0.012, time = (vy + Math.sqrt(vy * vy + 2 * 0.04 * Math.max(0, o.y - t.y))) / 0.04;
        for (int i = -2; i <= 2; i++) {
            double a = base + Math.toRadians(i * 11), h = d / time * (1.0 + (random.nextDouble() - 0.5) * 0.12);
            AcidShotEntity shot = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
            shot.setup(this, AcidShotEntity.SPIT, 0.7 * damageMultiplier());
            shot.setPos(o.x, o.y, o.z);
            shot.setDeltaMovement(Math.cos(a) * h, vy, Math.sin(a) * h);
            level.addFreshEntity(shot);
        }
        sound(AcidFamilyRegistry.SND_MATRI_SPIT.get(), 1.5F);
        level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), o.x, o.y, o.z, 1, 0.1, 0.1, 0.1, 0);
    }

    private void queue(ServerLevel level) {
        sound(AcidFamilyRegistry.SND_MATRI_TAIL.get(), 1.6F);
        playThen(level, MatriastreAnims.QUEUE, () -> {
            Vec3 dir = dirTo(aim());
            sound(AcidFamilyRegistry.SND_MATRI_SLAM.get(), 1.4F);
            fx(level, FxKind.CRACKS, position().add(dir.scale(2.2)), 2.0, LIME, 30);
            for (int k = 0; k < 8; k++) {
                Vec3 p = position().add(dir.scale(2.6 + 1.7 * k));
                Scheduler.later(level, 2 * k, () -> {
                    if (!isAlive()) return;
                    AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
                    h.setup(this, AcidHazardEntity.ROOTS, 1.5F, AcidHazardEntity.ROOT_DELAY + 28, 1.1 * damageMultiplier());
                    Vec3 g = ground(level, p);
                    h.setPos(g.x, g.y + 0.02, g.z);
                    level.addFreshEntity(h);
                });
            }
        });
    }

    private void spores(ServerLevel level) {
        sound(AcidFamilyRegistry.SND_MATRI_WINGS.get(), 1.8F);
        playThen(level, MatriastreAnims.SPORES, () -> {
            Vec3 c = crown(1.0F);
            level.sendParticles(AcidFamilyRegistry.SPORE.get(), c.x, c.y, c.z, 40, 1.2, 0.6, 1.2, 0.06);
            fx(level, FxKind.RING, position().add(0, 0.2, 0), 6.0, LIME, 14);
            hitCircle(position(), 6.0, 0.5 * damageMultiplier(), e -> knock(e, 1.3, 0.3));
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (int i = 0; i < 3; i++) spots.add(randomSpot(3));
            for (Vec3 p : spots) {
                AcidHazardEntity h = new AcidHazardEntity(AcidFamilyRegistry.ACID_HAZARD.get(), level);
                h.setup(this, AcidHazardEntity.SPORES, 2.6F, 140, 0.25 * damageMultiplier());
                Vec3 g = ground(level, p);
                h.setPos(g.x, g.y + 0.02, g.z);
                level.addFreshEntity(h);
            }
        });
    }

    private void bond(ServerLevel level) {
        freeMove();
        sound(AcidFamilyRegistry.SND_MATRI_ROAR.get(), 1.2F);
        Vec3 landing = ground(level, aim());
        int s = playAnim(MatriastreAnims.BOND);
        int lift = 9, flight = s - lift;
        telegraph(level, landing, 4.8, LIME, s);
        Scheduler.later(level, lift, () -> {
            if (!isAlive()) return;
            Vec3 d = landing.subtract(position());
            Vec3 h = new Vec3(d.x, 0, d.z).scale(1.0 / flight);
            if (h.length() > 1.1) h = h.normalize().scale(1.1);
            setDeltaMovement(h.x, 0.08 * flight / 2.0 + Math.max(0, d.y) / flight, h.z);
            needsSync = true;
            sound(AcidFamilyRegistry.SND_MATRI_WINGS.get(), 1.4F);
        });
        Scheduler.later(level, s, () -> {
            if (!isAlive()) return;
            setDeltaMovement(0, getDeltaMovement().y, 0);
            fx(level, FxKind.SHOCKWAVE, position().add(0, 0.1, 0), 5.0, LIME, 16);
            fx(level, FxKind.CRACKS, position(), 3.5, LIME, 40);
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), getX(), getY() + 0.1, getZ(), 4, 1.5, 0.05, 1.5, 0);
            hitCircle(position(), 5.0, 1.5 * damageMultiplier(), e -> knock(e, 1.1, 0.55));
            sound(AcidFamilyRegistry.SND_MATRI_SLAM.get(), 2.2F);
        });
    }

    private void ponte(ServerLevel level) {
        sound(AcidFamilyRegistry.SND_MATRI_BROOD.get(), 1.6F);
        playThen(level, MatriastreAnims.PONTE, () -> {
            Vec3 s = sac(1.0F);
            level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), s.x, s.y - 0.8, s.z, 3, 0.6, 0.1, 0.6, 0);
            level.sendParticles(PallastreRegistry.ACID_GLOW.get(), s.x, s.y, s.z, 30, 0.8, 0.6, 0.8, 0.08);
            summonAdds(level, combatPhase() >= 3 ? 3 : 2, 5);
        });
    }

    private void pluie(ServerLevel level) {
        sound(AcidFamilyRegistry.SND_MATRI_RAIN.get(), 2.0F);
        playThen(level, MatriastreAnims.PLUIE, () -> {
            Vec3 c = crown(1.0F);
            level.sendParticles(PallastreRegistry.ACID_GLOW.get(), c.x, c.y, c.z, 40, 0.5, 0.5, 0.5, 0.25);
            List<Vec3> spots = new ArrayList<>();
            spots.add(aim());
            for (var p : foes(level, 40)) if (p.position().distanceTo(aim()) > 1) spots.add(p.position());
            for (int i = 0; i < 5 + 2 * combatPhase(); i++) spots.add(randomSpot(3));
            int delay = 34;
            for (int i = 0; i < spots.size(); i++) {
                Vec3 g = ground(level, spots.get(i));
                int when = delay + i % 3 * 4;
                telegraph(level, g, 2.3, LIME, when);
                Scheduler.later(level, when - 22, () -> {               // goutte geante qui tombe pile a l'impact
                    AcidShotEntity drop = new AcidShotEntity(AcidFamilyRegistry.ACID_SHOT.get(), level);
                    drop.setup(this, AcidShotEntity.SPIT, 0.0);
                    drop.setPos(g.x, g.y + 14.0, g.z);
                    drop.setDeltaMovement(0, -0.2, 0);
                    level.addFreshEntity(drop);
                });
                Scheduler.later(level, when, () -> {
                    if (!isAlive()) return;
                    fx(level, FxKind.BURST, g.add(0, 0.2, 0), 2.3, LIME, 12);
                    level.sendParticles(PallastreRegistry.ACID_SPLASH.get(), g.x, g.y + 0.1, g.z, 2, 0.6, 0.05, 0.6, 0);
                    hitCircle(g, 2.3, 1.1 * damageMultiplier(), e -> e.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1), this));
                });
            }
        });
    }

    private static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos p = BlockPos.containing(at.x, at.y + 1.0, at.z);
        for (int i = 0; i < 8 && level.getBlockState(p.below()).getCollisionShape(level, p.below()).isEmpty(); i++) p = p.below();
        return new Vec3(at.x, p.getY(), at.z);
    }

    // ------------------------------------------------------------------------------------------ reactions, effets

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean hurt = super.hurtServer(level, source, amount);
        if (hurt && isAlive() && !busy() && tickCount - lastHurtAnim > 30) {
            lastHurtAnim = tickCount;
            playAnim(MatriastreAnims.DEGATS);
        }
        return hurt;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.deathTime > 0) AcidFamilyFx.matriastreDeath(this);
            else AcidFamilyFx.matriastreTick(this);
        } else if (this.isNoAi() && this.isAlive()) {
            travel(Vec3.ZERO);                       // sans IA (vitrine) : le bond et la gravite s'appliquent quand meme
        }
    }

    /** Attaque jouee chez le client (-1 sinon). */
    public int clientAttack() {
        for (int i = MatriastreAnims.EVEIL; i < MatriastreAnims.DEGATS; i++) if (animStates[i].isStarted()) return i;
        return -1;
    }

    public float animMillis(int anim) {
        return animStates[anim].getTimeInMillis(this.tickCount);
    }

    @Override
    protected @Nullable SoundEvent getAmbientSound() {
        return AcidFamilyRegistry.SND_MATRI_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return AcidFamilyRegistry.SND_MATRI_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return AcidFamilyRegistry.SND_MATRI_DEATH.get();
    }

    @Override
    protected float getSoundVolume() {
        return 2.0F;
    }
}
