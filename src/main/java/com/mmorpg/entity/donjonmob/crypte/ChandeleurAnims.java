// Genere automatiquement par art/mobs_donjons/generer.py crypte_gobeline chandeleur - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.crypte;

/** Animations de Chandeleur : indices, durees et instants de frappe (en ticks). */
public final class ChandeleurAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int GRIFFE = 2;
    public static final int CIRE = 3;
    public static final int EXTINCTION = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {56, 28, 20, 26, 44, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 14, 28, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private ChandeleurAnims() {
    }
}
