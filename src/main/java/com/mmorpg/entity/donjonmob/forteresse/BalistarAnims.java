// Genere automatiquement par art/mobs_donjons/generer.py forteresse_infernale balistar - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.forteresse;

/** Animations de Balistar : indices, durees et instants de frappe (en ticks). */
public final class BalistarAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int CARREAU = 2;
    public static final int SALVE = 3;
    public static final int RUADE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 16, 36, 40, 24, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 20, 22, 10, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private BalistarAnims() {
    }
}
