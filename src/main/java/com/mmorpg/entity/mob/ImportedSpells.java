package com.mmorpg.entity.mob;

import com.mmorpg.MMORPG;
import com.mmorpg.combat.RpgCombat;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.config.MobConfig;
import com.mmorpg.entity.MagicProjectile;
import com.mmorpg.entity.FxKind;
import com.mmorpg.entity.MobAbilities;
import com.mmorpg.entity.SkillFxEntity;
import com.mmorpg.server.Scheduler;
import com.mmorpg.item.ItemDefs.Element;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.Map;

/**
 * Attaques et sorts de tous les monstres (3D importes et bestiaire classique), lances par {@link SmartMonster} : projectiles elementaires, volees, frappes de zone, ondes de givre ou de feu, nuages de
 * poison, racines, charges, pas dans l'ombre, invocations. Chaque monstre a les siens (table {@link #TABLE}) ; le delai de recharge, les
 * degats, la portee et le rayon se reglent dans config/mmorpg/mobs.json, champ « abilities » du monstre ({@code <sort>Cooldown},
 * {@code <sort>Damage}, {@code <sort>Range}, {@code <sort>Radius}). Un sort se lance avec l'animation d'attaque du monstre, puis son
 * effet tombe quelques ticks plus tard, au moment du geste.
 */
public final class ImportedSpells {
    private ImportedSpells() {
    }

    public enum Type { BOLT, VOLLEY, SLAM, NOVA, CLOUD, ROOTS, CHARGE, BLINK, SUMMON, COMBO, CLEAVE, POUNCE, RETREAT, ROAR }

    /** Clips d'animation des mobs (meme ordre cote client) et delai, en ticks, entre le debut du clip et l'impact. */
    public static final String[] CLIPS = {"attack", "attack2", "special", "cast", "ultime"};
    public static final int[] CLIP_WINDUP = {7, 5, 24, 14, 40};
    public static final int ATTACK = 0, ATTACK2 = 1, SPECIAL = 2, CAST = 3, ULTIME = 4;

    /**
     * Une attaque : identifiant (cle de configuration), type, element, recharge (ticks), portee de declenchement, degats (multiple de l'attaque
     * du monstre), rayon d'effet, nombre de projectiles ou de serviteurs, si le monstre la lance a distance, serviteur invoque et clip joue.
     */
    public record Spell(String id, Type type, Element element, int cooldown, double range, double damage, double radius, int count, boolean ranged, String minion, int clip) {
        public Spell(String id, Type type, Element element, int cooldown, double range, double damage, double radius, int count, boolean ranged, String minion) {
            this(id, type, element, cooldown, range, damage, radius, count, ranged, minion, switch (type) {
                case BOLT, VOLLEY, CLOUD, ROOTS, SUMMON, ROAR -> CAST;
                case SLAM, NOVA -> SPECIAL;
                case COMBO, CLEAVE -> ATTACK2;
                default -> ATTACK;
            });
        }

        /** La meme attaque, jouee avec le clip « ultime » (longue anticipation : attaque signature des plus gros monstres). */
        public Spell ultime() {
            return new Spell(id, type, element, cooldown, range, damage, radius, count, ranged, minion, ULTIME);
        }

        public int windup() {
            return CLIP_WINDUP[clip];
        }
    }

    private static Spell bolt(String id, Element e, int cd, double range, double dmg, double aoe) {
        return new Spell(id, Type.BOLT, e, cd, range, dmg, aoe, 1, true, "");
    }

    private static Spell volley(String id, Element e, int cd, double range, double dmg, int n) {
        return new Spell(id, Type.VOLLEY, e, cd, range, dmg, 0, n, true, "");
    }

    private static Spell slam(String id, Element e, int cd, double radius, double dmg) {
        return new Spell(id, Type.SLAM, e, cd, radius, dmg, radius, 1, false, "");
    }

    private static Spell nova(String id, Element e, int cd, double radius, double dmg) {
        return new Spell(id, Type.NOVA, e, cd, radius, dmg, radius, 1, false, "");
    }

    private static Spell cloud(String id, Element e, int cd, double radius, double dmg) {
        return new Spell(id, Type.CLOUD, e, cd, radius, dmg, radius, 1, false, "");
    }

    private static Spell roots(String id, Element e, int cd, double radius, double dmg) {
        return new Spell(id, Type.ROOTS, e, cd, radius, dmg, radius, 1, false, "");
    }

    private static Spell charge(String id, int cd, double range, double dmg) {
        return new Spell(id, Type.CHARGE, Element.ARCANE, cd, range, dmg, 2.6, 1, false, "");
    }

    private static Spell blink(String id, Element e, int cd, double dmg) {
        return new Spell(id, Type.BLINK, e, cd, 14, dmg, 3, 1, false, "");
    }

    private static Spell summon(String id, int cd, String minion, int n) {
        return new Spell(id, Type.SUMMON, Element.OMBRE, cd, 16, 0, 0, n, false, minion);
    }

    /** Deux coups rapides au corps a corps. */
    private static Spell combo(String id, int cd, double dmg) {
        return new Spell(id, Type.COMBO, Element.ARCANE, cd, 3.2, dmg, 0, 2, false, "");
    }

    /** Coup large devant le monstre : touche tout ce qui se trouve dans l'arc. */
    private static Spell cleave(String id, int cd, double radius, double dmg) {
        return new Spell(id, Type.CLEAVE, Element.ARCANE, cd, radius, dmg, radius, 1, false, "");
    }

    /** Bond sur la cible, degats a l'atterrissage. */
    private static Spell pounce(String id, int cd, double range, double dmg) {
        return new Spell(id, Type.POUNCE, Element.ARCANE, cd, range, dmg, 2.4, 1, false, "");
    }

    /** Saut en arriere quand la cible est trop pres (tireurs et lanceurs de sorts). */
    private static Spell retreat(String id, int cd) {
        return new Spell(id, Type.RETREAT, Element.ARCANE, cd, 4.5, 0, 0, 1, false, "");
    }

    /** Cri : vitesse et force pour le monstre et ses allies proches. */
    private static Spell roar(String id, int cd) {
        return new Spell(id, Type.ROAR, Element.ARCANE, cd, 12, 0, 10, 1, false, "");
    }

    private static final Element F = Element.FEU, G = Element.GIVRE, N = Element.NEANT, O = Element.OMBRE, E = Element.ECLAIR, A = Element.ARCANE;

    /** Attaques de chaque monstre (cle du monstre -> sorts) : vide depuis la suppression des monstres du mod ; les aides ci-dessus servent aux prochains. */
    public static final Map<String, List<Spell>> TABLE = Map.of();

    /** Vrai si l'attaque de base du monstre est un tir : il garde alors ses distances au lieu de venir au contact. */
    public static boolean rangedRole(String key) {
        List<Spell> l = of(key);
        return !l.isEmpty() && (l.get(0).type() == Type.BOLT || l.get(0).type() == Type.VOLLEY) && l.get(0).cooldown() <= 60;
    }

    /** Vrai si le monstre tourne autour de sa proie entre deux assauts (bondisseurs). */
    public static boolean skirmisher(String key) {
        for (Spell s : of(key)) if (s.type() == Type.POUNCE) return true;
        return false;
    }

    /** Nombre de sorts lances par monstre depuis le demarrage (verifie par les tests de la vitrine). */
    public static final Map<String, Integer> CAST_LOG = new java.util.concurrent.ConcurrentHashMap<>();

    public static List<Spell> of(String key) {
        return TABLE.getOrDefault(key, List.of());
    }

    /** Parametres du sort tels que regles dans mobs.json (valeurs par defaut de la table si la cle manque). */
    public static double param(String mobKey, Spell s, String what, double def) {
        MobConfig c = ConfigManager.mob(mobKey);
        return c == null ? def : c.ability(s.id() + what, def);
    }

    /** Ajoute au monstre ses parametres de sorts par defaut (config par defaut et fusion des anciens fichiers). */
    public static void seed(String mobKey, MobConfig c) {
        for (Spell s : of(mobKey)) {
            c.abilities.putIfAbsent(s.id() + "Cooldown", (double) s.cooldown());
            if (s.damage() > 0) c.abilities.putIfAbsent(s.id() + "Damage", s.damage());
            if (s.type() == Type.BOLT || s.type() == Type.VOLLEY || s.type() == Type.CHARGE || s.type() == Type.POUNCE) c.abilities.putIfAbsent(s.id() + "Range", s.range());
            if (s.radius() > 0 && s.type() != Type.BOLT && s.type() != Type.POUNCE && s.type() != Type.CHARGE) c.abilities.putIfAbsent(s.id() + "Radius", s.radius());
        }
    }

    // ------------------------------------------------------------------ effets

    static ParticleOptions particle(Element e) {
        return switch (e) {
            case FEU -> ParticleTypes.FLAME;
            case GIVRE -> ParticleTypes.SNOWFLAKE;
            case NEANT -> ParticleTypes.PORTAL;
            case OMBRE -> ParticleTypes.WITCH;
            case ECLAIR -> ParticleTypes.ELECTRIC_SPARK;
            default -> ParticleTypes.END_ROD;
        };
    }

    /** Lance l'effet du sort contre la cible (appele quelques ticks apres le debut du geste). */
    public static void cast(Mob mob, Spell s, LivingEntity target) {
        if (!(mob.level() instanceof ServerLevel level)) return;
        String key = BuiltInRegistries.ENTITY_TYPE.getKey(mob.getType()).getPath();
        CAST_LOG.merge(key + "/" + s.id(), 1, Integer::sum);
        double dmg = param(key, s, "Damage", s.damage());
        double radius = param(key, s, "Radius", s.radius());
        switch (s.type()) {
            case BOLT -> {
                MobAbilities.bolt(mob, target, s.element(), dmg, s.element() == Element.ECLAIR ? 1.9F : 1.3F, radius);
                level.playSound(null, mob.blockPosition(), SoundEvents.BLAZE_SHOOT, SoundSource.HOSTILE, 0.8f, 1.2f);
            }
            case VOLLEY -> {
                for (int i = 0; i < s.count(); i++) {
                    MagicProjectile p = MagicProjectile.create(level, mob, s.element(), RpgCombat.mobAtk(mob) * dmg, radius);
                    double spread = (i - (s.count() - 1) / 2.0) * 0.28;
                    Vec3 dir = new Vec3(target.getX() - mob.getX(), target.getY(0.5) - p.getY(), target.getZ() - mob.getZ());
                    double cos = Math.cos(spread), sin = Math.sin(spread);
                    p.shoot(dir.x * cos - dir.z * sin, dir.y, dir.x * sin + dir.z * cos, 1.4F, 1.5F);
                    level.addFreshEntity(p);
                }
                level.playSound(null, mob.blockPosition(), SoundEvents.BLAZE_SHOOT, SoundSource.HOSTILE, 0.8f, 1.5f);
            }
            case SLAM -> MobAbilities.slam(mob, radius, dmg, 0.6, particle(s.element()), SoundEvents.GENERIC_EXPLODE.value());
            case NOVA -> {
                burst(level, mob, radius, s.element());
                for (LivingEntity e : MobAbilities.enemiesAround(mob, mob.position(), radius)) {
                    RpgCombat.mobHit(mob, e, dmg);
                    effect(e, s.element(), 60);
                }
                level.playSound(null, mob.blockPosition(), SoundEvents.EVOKER_CAST_SPELL, SoundSource.HOSTILE, 1.2f, 0.9f);
            }
            case CLOUD -> {
                burst(level, mob, radius, s.element());
                for (LivingEntity e : MobAbilities.enemiesAround(mob, mob.position(), radius)) {
                    RpgCombat.mobHit(mob, e, dmg);
                    e.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0));
                    e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 0));
                }
                level.playSound(null, mob.blockPosition(), SoundEvents.SPLASH_POTION_BREAK, SoundSource.HOSTILE, 1f, 0.6f);
            }
            case ROOTS -> {
                for (LivingEntity e : MobAbilities.enemiesAround(mob, mob.position(), radius)) {
                    RpgCombat.mobHit(mob, e, dmg);
                    e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 5));
                    for (int i = 0; i < 12; i++) level.sendParticles(ParticleTypes.COMPOSTER, e.getX() + (mob.getRandom().nextDouble() - 0.5) * 1.2, e.getY() + i * 0.12, e.getZ() + (mob.getRandom().nextDouble() - 0.5) * 1.2, 1, 0.1, 0.05, 0.1, 0.01);
                }
                level.playSound(null, mob.blockPosition(), SoundEvents.ROOTED_DIRT_BREAK, SoundSource.HOSTILE, 1.2f, 0.7f);
            }
            case CHARGE -> {
                Vec3 dir = target.position().subtract(mob.position()).multiply(1, 0, 1).normalize();
                mob.setDeltaMovement(dir.x * 1.35, 0.28, dir.z * 1.35);
                mob.needsSync = true;
                level.sendParticles(ParticleTypes.CLOUD, mob.getX(), mob.getY() + 0.2, mob.getZ(), 12, 0.4, 0.1, 0.4, 0.02);
                level.playSound(null, mob.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 0.6f, 1.4f);
                contact(mob, level, dmg, 1, 12, mob.getBbWidth() / 2 + 1.2, s.element());
            }
            case BLINK -> {
                MobAbilities.blinkBehind(mob, target);
                RpgCombat.mobHit(mob, target, dmg);
                level.sendParticles(particle(s.element()), target.getX(), target.getY(0.5), target.getZ(), 14, 0.4, 0.5, 0.4, 0.05);
            }
            case COMBO -> {
                strike(mob, target, dmg, s.element());
                Scheduler.later(level, 11, () -> { if (mob.isAlive() && target.isAlive()) strike(mob, target, dmg * 1.2, s.element()); });
            }
            case CLEAVE -> {
                Vec3 look = Vec3.directionFromRotation(0, mob.getYRot());
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.SLASH, mob.position().add(0, mob.getBbHeight() * 0.5, 0), radius, color(s.element()), 8).angle(mob.getYRot()));
                for (LivingEntity e : MobAbilities.enemiesAround(mob, mob.position(), radius + mob.getBbWidth() / 2)) {
                    Vec3 to = e.position().subtract(mob.position()).multiply(1, 0, 1);
                    if (to.lengthSqr() > 1 && to.normalize().dot(look) < 0.2) continue;
                    RpgCombat.mobHit(mob, e, dmg);
                    effect(e, s.element(), 40);
                    Vec3 push = to.lengthSqr() < 1e-4 ? look : to.normalize();
                    if (com.mmorpg.combat.CrowdControl.allow(e)) e.push(push.x * 0.6, 0.25, push.z * 0.6);
                    e.needsSync = true;
                }
                level.playSound(null, mob.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.HOSTILE, 1f, 0.7f);
            }
            case POUNCE -> {
                Vec3 to = target.position().subtract(mob.position()).multiply(1, 0, 1);
                double d = Math.min(1.5, 0.35 + to.length() * 0.13);
                Vec3 dir = to.lengthSqr() < 1e-4 ? Vec3.ZERO : to.normalize();
                mob.setDeltaMovement(dir.x * d, 0.42, dir.z * d);
                mob.needsSync = true;
                level.playSound(null, mob.blockPosition(), SoundEvents.GOAT_LONG_JUMP, SoundSource.HOSTILE, 0.8f, 1.1f);
                contact(mob, level, dmg, 2, 16, mob.getBbWidth() / 2 + 1.4, s.element());
            }
            case RETREAT -> {
                Vec3 away = mob.position().subtract(target.position()).multiply(1, 0, 1);
                Vec3 dir = away.lengthSqr() < 1e-4 ? Vec3.directionFromRotation(0, mob.getYRot() + 180) : away.normalize();
                mob.setDeltaMovement(dir.x * 1.05, 0.36, dir.z * 1.05);
                mob.needsSync = true;
                level.sendParticles(ParticleTypes.CLOUD, mob.getX(), mob.getY() + 0.2, mob.getZ(), 8, 0.3, 0.1, 0.3, 0.02);
            }
            case ROAR -> {
                level.addFreshEntity(SkillFxEntity.create(level, FxKind.SHOCKWAVE, mob.position(), 4, 0xFF8040, 16));
                for (Mob ally : level.getEntitiesOfClass(Mob.class, mob.getBoundingBox().inflate(radius), m -> m instanceof com.mmorpg.entity.RpgMob
                        && !(m instanceof com.mmorpg.entity.boss.RpgBoss) && m.isAlive() && !RpgCombat.isEnemy(mob, m))) {
                    ally.addEffect(new MobEffectInstance(MobEffects.SPEED, 140, 0));
                    ally.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 140, 0));
                    if (ally.getTarget() == null) ally.setTarget(target);
                }
                mob.addEffect(new MobEffectInstance(MobEffects.SPEED, 140, 0));
                level.sendParticles(ParticleTypes.ANGRY_VILLAGER, mob.getX(), mob.getY() + mob.getBbHeight() + 0.3, mob.getZ(), 6, 0.5, 0.3, 0.5, 0);
                level.playSound(null, mob.blockPosition(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 1f, 1.2f);
            }
            case SUMMON -> {
                BuiltInRegistries.ENTITY_TYPE.getOptional(MMORPG.id(s.minion())).ifPresent(t -> {
                    @SuppressWarnings("unchecked")
                    var typed = (net.minecraft.world.entity.EntityType<? extends Mob>) t;
                    // comme le Roi gobelin : pas plus de 8 serviteurs autour, sinon un combat qui s'eternise remplit la zone
                    if (level.getEntitiesOfClass(Mob.class, mob.getBoundingBox().inflate(24), m -> m.getType() == typed && m.isAlive()).size() < 8) MobAbilities.summon(mob, typed, s.count(), s.minion(), -3);
                });
                level.playSound(null, mob.blockPosition(), SoundEvents.EVOKER_PREPARE_SUMMON, SoundSource.HOSTILE, 1f, 0.9f);
            }
        }
    }

    /** Coup au corps a corps d'une attaque : touche la cible si elle est encore a portee. */
    private static void strike(Mob mob, LivingEntity target, double dmg, Element element) {
        if (mob.distanceTo(target) > mob.getBbWidth() / 2 + target.getBbWidth() / 2 + 2.6) return;
        RpgCombat.mobHit(mob, target, dmg);
        effect(target, element, 40);
        if (mob.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY(0.6), target.getZ(), 6, 0.2, 0.2, 0.2, 0.2);
    }

    /** Charge ou bond : le premier ennemi touche pendant le deplacement prend les degats et est repousse. */
    private static void contact(Mob mob, ServerLevel level, double dmg, int from, int to, double reach, Element element) {
        boolean[] hit = {false};
        for (int t = from; t <= to; t += 2) {
            Scheduler.later(level, t, () -> {
                if (hit[0] || !mob.isAlive()) return;
                for (LivingEntity e : MobAbilities.enemiesAround(mob, mob.position(), reach + 0.6)) {
                    hit[0] = true;
                    RpgCombat.mobHit(mob, e, dmg);
                    effect(e, element, 40);
                    Vec3 push = mob.getDeltaMovement().multiply(1, 0, 1);
                    push = push.lengthSqr() < 1e-4 ? Vec3.ZERO : push.normalize().scale(0.7);
                    if (com.mmorpg.combat.CrowdControl.allow(e)) e.push(push.x, 0.3, push.z);
                    e.needsSync = true;
                    break;
                }
            });
        }
    }

    public static int color(Element e) {
        return switch (e) {
            case FEU -> 0xFF7030;
            case GIVRE -> 0x80D8FF;
            case NEANT -> 0xA060FF;
            case OMBRE -> 0x70C060;
            case ECLAIR -> 0xFFE060;
            default -> 0xE0D0B0;
        };
    }

    private static void burst(ServerLevel level, Mob mob, double radius, Element e) {
        for (int i = 0; i < 40; i++) {
            double a = Math.PI * 2 * i / 40;
            for (double r = 1; r <= radius; r += 1.2) {
                level.sendParticles(particle(e), mob.getX() + Math.cos(a) * r, mob.getY() + 0.3, mob.getZ() + Math.sin(a) * r, 1, 0.05, 0.1, 0.05, 0.01);
            }
        }
    }

    private static void effect(LivingEntity target, Element e, int ticks) {
        switch (e) {
            case GIVRE -> target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, ticks, 2));
            case ECLAIR -> target.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, ticks, 0));
            case NEANT -> target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, ticks, 1));
            case FEU -> target.igniteForSeconds(3);
            case OMBRE -> target.addEffect(new MobEffectInstance(MobEffects.POISON, ticks, 0));
            default -> { }
        }
    }
}
