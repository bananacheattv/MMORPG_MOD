// Genere automatiquement par art/famille_desert/generer.py sablarcos - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Sablarcos : indices, durees et instants de frappe (en ticks). */
public final class SablarcosAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int TIR = 2;
    public static final int VOLEE = 3;
    public static final int PERCANTE = 4;
    public static final int SABLE = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {64, 20, 22, 38, 40, 18, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 21, 26, 7, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private SablarcosAnims() {
    }
}
