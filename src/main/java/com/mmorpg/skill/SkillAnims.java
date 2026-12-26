package com.mmorpg.skill;

import com.mmorpg.entity.CastAnim;

import java.util.HashMap;
import java.util.Map;

/**
 * Animation du corps jouee a chaque lancement de competence (une par competence active), avec sa duree en ticks.
 * Les instants d'impact des competences (Scheduler.later dans SkillExecutor) sont cales sur ces durees.
 */
public final class SkillAnims {
    public record Entry(CastAnim anim, int ticks) {
    }

    private static final Map<String, Entry> BY_SKILL = new HashMap<>();

    private static void put(String id, CastAnim anim, int ticks) {
        BY_SKILL.put(id, new Entry(anim, ticks));
    }

    static {
        // Guerrier
        put("frappe_puissante", CastAnim.POWER_STRIKE, 14);   // impact a 6
        put("cri_de_guerre", CastAnim.WAR_CRY, 18);
        put("tourbillon", CastAnim.WHIRLWIND, 18);            // tours de 4 a 15
        put("charge_brutale", CastAnim.CHARGE, 12);
        put("rage_sanguinaire", CastAnim.RAGE, 18);
        put("fureur_divine", CastAnim.DIVINE_FURY, 30);       // impact a 22
        put("frappe_fragilisante", CastAnim.FRAGILE_STRIKE, 10);
        put("execution", CastAnim.EXECUTION, 16);
        put("impact_vampirique", CastAnim.SPIN_SLASH, 14);
        put("second_souffle", CastAnim.SECOND_WIND, 18);
        // Mage
        put("boule_de_feu", CastAnim.FIREBALL, 12);
        put("nova_de_givre", CastAnim.FROST_NOVA, 12);
        put("eclair_en_chaine", CastAnim.CHAIN_LIGHTNING, 14);
        put("teleportation_arcanique", CastAnim.BLINK, 8);
        put("bouclier_de_mana", CastAnim.MANA_SHIELD, 14);
        put("meteore_celeste", CastAnim.METEOR, 20);
        put("lance_de_givre", CastAnim.SPEAR_THROW, 12);
        put("souffle_draconique", CastAnim.DRAGON_BREATH, 18);
        put("implosion", CastAnim.IMPLOSION, 14);
        put("meditation", CastAnim.MEDITATE, 40);
        // Archer
        put("chimere", CastAnim.SUMMON, 18);
        put("pluie_de_fleches", CastAnim.ARROW_RAIN, 14);
        put("saut_arriere", CastAnim.BACKFLIP, 11);
        put("fleche_explosive", CastAnim.CHARGED_SHOT, 12);
        put("volee_de_fleches", CastAnim.FAN_SHOT, 12);
        put("tempete_divine", CastAnim.STORM, 26);
        put("tir_entravant", CastAnim.QUICK_SHOT, 9);
        put("tir_de_recul", CastAnim.RECOIL_SHOT, 12);
        put("esquive", CastAnim.DODGE, 9);
        put("pas_leger", CastAnim.LIGHT_STEP, 12);
        // Paladin
        put("coup_de_bouclier", CastAnim.SHIELD_BASH, 11);
        put("provocation", CastAnim.TAUNT, 18);
        put("forteresse", CastAnim.FORTRESS, 14);
        put("onde_de_choc", CastAnim.GROUND_SLAM, 18);        // impact a 7
        put("aura_sacree", CastAnim.HOLY_AURA, 18);
        put("rempart_du_titan", CastAnim.TITAN, 20);
        put("crochet_du_gardien", CastAnim.HOOK, 12);
        put("jugement", CastAnim.SPIN_SLAM, 16);              // impact a 9
        put("garde_partagee", CastAnim.SHIELD_RAISE, 14);
        put("souffle_du_gardien", CastAnim.BLESSING, 16);
    }

    private SkillAnims() {
    }

    /** Animation d'une competence active, ou null (passives). */
    public static Entry of(String skillId) {
        return BY_SKILL.get(skillId);
    }

    public static Map<String, Entry> all() {
        return java.util.Collections.unmodifiableMap(BY_SKILL);
    }
}
