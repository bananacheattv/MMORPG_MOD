// Genere automatiquement par art/pallastre/generer.py - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.pallastre;

/** Animations de Pallastre : indices, durees et instants de frappe (en ticks). */
public final class PallastreAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int CRACHAT = 2;
    public static final int CRACHAT_CHARGE = 3;
    public static final int MORT = 4;
    public static final int COUNT = 5;
    public static final int[] LENGTH_TICKS = {60, 20, 20, 38, 32};
    public static final int[] STRIKE_TICKS = {0, 0, 8, 22, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, true};

    private PallastreAnims() {
    }
}
