// Genere automatiquement par art/famille_end/generer.py golith - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Golith : indices, durees et instants de frappe (en ticks). */
public final class GolithAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int POINGS = 2;
    public static final int PICS = 3;
    public static final int ROCHER = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 32, 30, 36, 40, 10, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 15, 19, 23, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GolithAnims() {
    }
}
