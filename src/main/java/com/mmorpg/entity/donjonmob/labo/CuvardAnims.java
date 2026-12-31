// Genere automatiquement par art/mobs_donjons/generer.py laboratoire_acide cuvard - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.labo;

/** Animations de Cuvard : indices, durees et instants de frappe (en ticks). */
public final class CuvardAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int ECRASEMENT = 2;
    public static final int VOMI = 3;
    public static final int CUVE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 28, 34, 32, 44, 10, 52};
    public static final int[] STRIKE_TICKS = {0, 0, 16, 14, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private CuvardAnims() {
    }
}
