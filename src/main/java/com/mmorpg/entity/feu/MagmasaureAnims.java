// Genere automatiquement par art/famille_feu/generer.py magmasaure - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Magmasaure : indices, durees et instants de frappe (en ticks). */
public final class MagmasaureAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MORSURE = 2;
    public static final int QUEUE = 3;
    public static final int CRACHAT = 4;
    public static final int ERUPTION = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {64, 28, 20, 26, 32, 40, 10, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 13, 18, 25, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private MagmasaureAnims() {
    }
}
