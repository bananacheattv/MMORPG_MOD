// Genere automatiquement par art/mobs_donjons/generer.py grotte_mycelienne truffard - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.grotte;

/** Animations de Truffard : indices, durees et instants de frappe (en ticks). */
public final class TruffardAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int BOUTOIR = 2;
    public static final int FOUILLE = 3;
    public static final int HERISSEMENT = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 14, 22, 32, 32, 8, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 8, 21, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private TruffardAnims() {
    }
}
