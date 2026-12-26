// Genere automatiquement par art/famille_glace/generer.py hermigel - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.glace;

/** Animations de Hermigel : indices, durees et instants de frappe (en ticks). */
public final class HermigelAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int MORSURE = 2;
    public static final int EMBUSCADE = 3;
    public static final int VRILLE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 10, 12, 48, 28, 8, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 6, 38, 9, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private HermigelAnims() {
    }
}
