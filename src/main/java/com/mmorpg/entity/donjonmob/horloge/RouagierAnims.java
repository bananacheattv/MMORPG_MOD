// Genere automatiquement par art/mobs_donjons/generer.py tour_horloge rouagier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.horloge;

/** Animations de Rouagier : indices, durees et instants de frappe (en ticks). */
public final class RouagierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int DENTS = 2;
    public static final int ROULADE = 3;
    public static final int ENGRENAGES = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 20, 24, 34, 32, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 13, 14, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private RouagierAnims() {
    }
}
