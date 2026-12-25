// Genere automatiquement par art/famille_acide/generer.py matriastre - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.acide;

/** Animations de Matriastre : indices, durees et instants de frappe (en ticks). */
public final class MatriastreAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int FAUX = 3;
    public static final int CRACHAT = 4;
    public static final int QUEUE = 5;
    public static final int PONTE = 6;
    public static final int SPORES = 7;
    public static final int BOND = 8;
    public static final int PLUIE = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {60, 24, 80, 26, 32, 40, 44, 40, 36, 64, 10, 60};
    public static final int[] STRIKE_TICKS = {0, 0, 44, 11, 12, 19, 26, 16, 20, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private MatriastreAnims() {
    }
}
