// Genere automatiquement par art/mobs_donjons/generer.py crypte_gobeline mousserain - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.crypte;

/** Animations de Mousserain : indices, durees et instants de frappe (en ticks). */
public final class MousserainAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int TAILLE = 2;
    public static final int REMPART = 3;
    public static final int SPORES = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {72, 32, 26, 40, 34, 10, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 29, 17, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private MousserainAnims() {
    }
}
