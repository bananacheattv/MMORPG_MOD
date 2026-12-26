// Genere automatiquement par art/famille_feu/generer.py djinnar - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Djinnar : indices, durees et instants de frappe (en ticks). */
public final class DjinnarAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int FOUET = 2;
    public static final int ORBES = 3;
    public static final int COLONNE = 4;
    public static final int MIRAGE = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {48, 20, 20, 32, 36, 24, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 20, 22, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private DjinnarAnims() {
    }
}
