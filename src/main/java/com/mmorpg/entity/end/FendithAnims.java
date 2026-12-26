// Genere automatiquement par art/famille_end/generer.py fendith - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Fendith : indices, durees et instants de frappe (en ticks). */
public final class FendithAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int ENCHAINEMENT = 2;
    public static final int ESTOC = 3;
    public static final int TOURBILLON = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {40, 16, 32, 32, 36, 10, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 18, 16, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private FendithAnims() {
    }
}
