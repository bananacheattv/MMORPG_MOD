// Genere automatiquement par art/boss_donjons/generer.py ysolde - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Ysolde, la Comtesse des Soupirs : indices, durees et instants de frappe (en ticks). */
public final class YsoldeAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int EVENTAIL = 3;
    public static final int VALSE = 4;
    public static final int LUSTRES = 5;
    public static final int DANSEURS = 6;
    public static final int SOUPIR = 7;
    public static final int RIDEAU = 8;
    public static final int BAL = 9;
    public static final int TOURNE = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 20, 32, 28, 32, 28, 32, 48, 48, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 10, 12, 14, 16, 14, 16, 24, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private YsoldeAnims() {
    }
}
