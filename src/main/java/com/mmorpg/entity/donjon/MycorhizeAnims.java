// Genere automatiquement par art/boss_donjons/generer.py mycorhize - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Mycorhize, le Cœur du Mycélium : indices, durees et instants de frappe (en ticks). */
public final class MycorhizeAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int MASSUE = 3;
    public static final int SPORES = 4;
    public static final int RACINES = 5;
    public static final int VESSES = 6;
    public static final int ONDE = 7;
    public static final int ENFOUIR = 8;
    public static final int JAILLIT = 9;
    public static final int FLORAISON = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {80, 36, 88, 28, 40, 32, 36, 36, 24, 24, 52, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 14, 16, 14, 18, 18, 12, 7, 28, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private MycorhizeAnims() {
    }
}
