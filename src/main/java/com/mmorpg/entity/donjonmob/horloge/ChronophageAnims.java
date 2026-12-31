// Genere automatiquement par art/mobs_donjons/generer.py tour_horloge chronophage - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.horloge;

/** Animations de Chronophage : indices, durees et instants de frappe (en ticks). */
public final class ChronophageAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int AIGUILLES = 2;
    public static final int SABLIER = 3;
    public static final int ARRET = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {56, 24, 30, 38, 44, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 13, 16, 19, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private ChronophageAnims() {
    }
}
