// Genere automatiquement par art/mobs_donjons/generer.py sanctuaire_glace aurorine - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.sanctuaire;

/** Animations de Aurorine : indices, durees et instants de frappe (en ticks). */
public final class AurorineAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int LUEURS = 2;
    public static final int COLONNE = 3;
    public static final int VOILE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 20, 30, 38, 40, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 16, 15, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private AurorineAnims() {
    }
}
