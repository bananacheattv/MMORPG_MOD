package com.mmorpg.entity;

/**
 * Animations du personnage pendant le lancement d'une competence (corps entier, vues par tous les joueurs proches).
 * Les poses cle sont decrites cote client dans {@code com.mmorpg.client.anim.BodyAnims} ; {@link #fp} donne le geste
 * de la main a la 1re personne.
 */
public enum CastAnim {
    // ---- anciennes animations generiques (gardees pour compatibilite)
    RAISE(Fp.RAISE), CHANNEL(Fp.CHANNEL), AIM(Fp.AIM), SPIN(Fp.SPIN), BASH(Fp.BASH), SLAM(Fp.SLAM), LEAP(Fp.LEAP), SHIELD(Fp.SHIELD),
    // ---- Guerrier
    /** Arme levee a deux mains puis abattue en fente. */
    POWER_STRIKE(Fp.SLAM),
    /** Ramasse puis rugit bras ecartes vers le ciel. */
    WAR_CRY(Fp.LEAP),
    /** Armement puis trois tours complets, arme tendue. */
    WHIRLWIND(Fp.SPIN),
    /** Course epaule en avant puis coup d'arret. */
    CHARGE(Fp.BASH),
    /** Se ramasse et tremble, puis explose de rage. */
    RAGE(Fp.RAISE),
    /** Bond, arme au-dessus de la tete, plongeon et impact au sol. */
    DIVINE_FURY(Fp.SLAM),
    /** Taille en diagonale. */
    FRAGILE_STRIKE(Fp.BASH),
    /** Saut et coup de hache a deux mains. */
    EXECUTION(Fp.SLAM),
    /** Un tour complet, lame tendue. */
    SPIN_SLASH(Fp.SPIN),
    /** Poitrine ouverte, grande inspiration. */
    SECOND_WIND(Fp.LEAP),
    // ---- Mage
    /** Charge la boule de feu a la hanche puis la projette de la paume. */
    FIREBALL(Fp.BASH),
    /** Mains jointes puis poussee vers la cible. */
    FROST_NOVA(Fp.CHANNEL),
    /** Baton dresse, pointe vers la cible, l'autre main au ciel. */
    CHAIN_LIGHTNING(Fp.CHANNEL),
    /** Bras croises accroupi, puis eclatement. */
    BLINK(Fp.LEAP),
    /** Bras joints au-dessus de la tete qui dessinent le dome. */
    MANA_SHIELD(Fp.LEAP),
    /** Baton leve au ciel puis abaisse vers l'impact. */
    METEOR(Fp.RAISE),
    /** Lancer de javelot. */
    SPEAR_THROW(Fp.RAISE),
    /** Inspire puis souffle, mains en griffes vers l'avant. */
    DRAGON_BREATH(Fp.CHANNEL),
    /** Main tendue qui saisit et tire. */
    IMPLOSION(Fp.CHANNEL),
    /** Assis en tailleur. */
    MEDITATE(Fp.LEAP),
    // ---- Archer
    /** Un genou presque au sol, puis bras leve (invocation). */
    SUMMON(Fp.RAISE),
    /** Arc pointe vers le ciel. */
    ARROW_RAIN(Fp.AIM),
    /** Salto arriere. */
    BACKFLIP(Fp.LEAP),
    /** Traction complete, tremblement, decoche avec recul. */
    CHARGED_SHOT(Fp.AIM),
    /** Arc bande qui balaie l'eventail. */
    FAN_SHOT(Fp.AIM),
    /** Levitation, arc dresse vers l'orage. */
    STORM(Fp.CHANNEL),
    /** Tir rapide. */
    QUICK_SHOT(Fp.AIM),
    /** Tir puis petit saut en arriere. */
    RECOIL_SHOT(Fp.AIM),
    /** Glissade basse en arriere. */
    DODGE(Fp.BASH),
    /** Petit saut leger. */
    LIGHT_STEP(Fp.LEAP),
    // ---- Paladin
    /** Coup d'epaule et de bouclier. */
    SHIELD_BASH(Fp.SHIELD),
    /** Frappe le bouclier avec le marteau puis bombe le torse. */
    TAUNT(Fp.LEAP),
    /** Ancrage large, bouclier en avant. */
    FORTRESS(Fp.SHIELD),
    /** Saut en vrille marteau leve, puis ecrasement au sol. */
    GROUND_SLAM(Fp.SLAM),
    /** Agenouille puis se releve bras ouverts. */
    HOLY_AURA(Fp.LEAP),
    /** Bras dresses, puis bouclier abattu au sol. */
    TITAN(Fp.SLAM),
    /** Lance le crochet puis tire. */
    HOOK(Fp.BASH),
    /** Un tour complet puis marteau abattu. */
    SPIN_SLAM(Fp.SPIN),
    /** Bouclier leve au ciel. */
    SHIELD_RAISE(Fp.SHIELD),
    /** Arme levee en benediction. */
    BLESSING(Fp.RAISE);

    /** Geste de la main a la 1re personne. */
    public enum Fp { RAISE, CHANNEL, AIM, SPIN, BASH, SLAM, LEAP, SHIELD }

    public final Fp fp;

    CastAnim(Fp fp) {
        this.fp = fp;
    }

    public static CastAnim byId(int id) {
        CastAnim[] v = values();
        return id >= 0 && id < v.length ? v[id] : RAISE;
    }
}
