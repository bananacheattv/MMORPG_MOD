// Genere automatiquement par art/famille_feu/generer.py corbrase - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Corbrase : indices, durees et instants de frappe (en ticks). */
public final class CorbraseAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int PIQUE = 2;
    public static final int PLUMES = 3;
    public static final int COMETE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {12, 20, 30, 22, 32, 9, 32};
    public static final int[] STRIKE_TICKS = {0, 0, 17, 11, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private CorbraseAnims() {
    }
}
