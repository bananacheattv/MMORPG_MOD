// Genere automatiquement par art/famille_end/generer.py javelith - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Javelith : indices, durees et instants de frappe (en ticks). */
public final class JavelithAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int JAVELOT = 2;
    public static final int EVENTAIL = 3;
    public static final int BALISE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 20, 28, 32, 36, 10, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 16, 18, 18, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private JavelithAnims() {
    }
}
