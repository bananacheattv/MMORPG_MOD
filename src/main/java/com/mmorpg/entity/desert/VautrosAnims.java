// Genere automatiquement par art/famille_desert/generer.py vautros - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Vautros : indices, durees et instants de frappe (en ticks). */
public final class VautrosAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int PLONGEON = 2;
    public static final int PLUMES = 3;
    public static final int TEMPETE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {18, 32, 32, 24, 36, 10, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 18, 12, 18, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private VautrosAnims() {
    }
}
