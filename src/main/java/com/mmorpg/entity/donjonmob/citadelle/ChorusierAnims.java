// Genere automatiquement par art/mobs_donjons/generer.py citadelle_neant chorusier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.citadelle;

/** Animations de Chorusier : indices, durees et instants de frappe (en ticks). */
public final class ChorusierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int FRUITS = 2;
    public static final int RACINES = 3;
    public static final int FLORAISON = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 18, 32, 40, 36, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 15, 14, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private ChorusierAnims() {
    }
}
