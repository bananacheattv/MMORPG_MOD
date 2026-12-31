// Genere automatiquement par art/mobs_donjons/generer.py temple_jade lionjade - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.jade;

/** Animations de Lionjade : indices, durees et instants de frappe (en ticks). */
public final class LionjadeAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MORSURE = 2;
    public static final int RUGISSEMENT = 3;
    public static final int BOND = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {64, 24, 24, 38, 30, 10, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 19, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private LionjadeAnims() {
    }
}
