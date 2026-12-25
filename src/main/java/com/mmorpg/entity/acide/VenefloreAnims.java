// Genere automatiquement par art/famille_acide/generer.py veneflore - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.acide;

/** Animations de Veneflore : indices, durees et instants de frappe (en ticks). */
public final class VenefloreAnims {
    public static final int REPOS = 0;
    public static final int ALERTE = 1;
    public static final int GRAINES = 2;
    public static final int SPORES = 3;
    public static final int RACINES = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 32, 24, 40, 32, 10, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 25, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private VenefloreAnims() {
    }
}
