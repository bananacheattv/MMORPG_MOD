// Genere automatiquement par art/mobs_donjons/generer.py jardins_suspendus topiaire - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.jardins;

/** Animations de Topiaire : indices, durees et instants de frappe (en ticks). */
public final class TopiaireAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int CISAILLE = 2;
    public static final int HAIE = 3;
    public static final int TONTE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 28, 18, 30, 36, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 16, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private TopiaireAnims() {
    }
}
