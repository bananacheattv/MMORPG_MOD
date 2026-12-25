// Genere automatiquement par art/famille_desert/generer.py chacalos - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Chacalos : indices, durees et instants de frappe (en ticks). */
public final class ChacalosAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int MORSURE = 2;
    public static final int BOND = 3;
    public static final int HURLEMENT = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 12, 16, 32, 38, 9, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 7, 20, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private ChacalosAnims() {
    }
}
