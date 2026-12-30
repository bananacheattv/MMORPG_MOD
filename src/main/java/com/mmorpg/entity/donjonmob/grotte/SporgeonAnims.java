// Genere automatiquement par art/mobs_donjons/generer.py grotte_mycelienne sporgeon - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.grotte;

/** Animations de Sporgeon : indices, durees et instants de frappe (en ticks). */
public final class SporgeonAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MARTELEMENT = 2;
    public static final int RUEE = 3;
    public static final int TAMBOUR = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {56, 24, 28, 36, 40, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 13, 10, 23, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private SporgeonAnims() {
    }
}
