// Genere automatiquement par art/mobs_donjons/generer.py manoir_hante heaumevide - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.manoir;

/** Animations de Heaumevide : indices, durees et instants de frappe (en ticks). */
public final class HeaumevideAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int TAILLE = 2;
    public static final int PIEU = 3;
    public static final int HEAUME = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 32, 30, 40, 36, 10, 52};
    public static final int[] STRIKE_TICKS = {0, 0, 15, 18, 13, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private HeaumevideAnims() {
    }
}
