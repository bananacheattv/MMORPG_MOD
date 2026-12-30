// Genere automatiquement par art/mobs_donjons/generer.py jardins_suspendus fontainier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.jardins;

/** Animations de Fontainier : indices, durees et instants de frappe (en ticks). */
public final class FontainierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int JET = 2;
    public static final int GEYSERS = 3;
    public static final int RAZ = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 28, 28, 32, 36, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 16, 18, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private FontainierAnims() {
    }
}
