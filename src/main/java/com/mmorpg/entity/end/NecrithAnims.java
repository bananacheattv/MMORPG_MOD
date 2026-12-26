// Genere automatiquement par art/famille_end/generer.py necrith - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Necrith : indices, durees et instants de frappe (en ticks). */
public final class NecrithAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int RAFALE = 2;
    public static final int FAILLE = 3;
    public static final int CLIGNEMENT = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 30, 40, 36, 28, 10, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 16, 20, 11, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private NecrithAnims() {
    }
}
