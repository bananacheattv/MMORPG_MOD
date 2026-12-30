// Genere automatiquement par art/boss_donjons/generer.py cadran - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Le Grand Cadran : indices, durees et instants de frappe (en ticks). */
public final class CadranAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int AIGUILLE = 3;
    public static final int PENDULE = 4;
    public static final int ENGRENAGES = 5;
    public static final int CARILLON = 6;
    public static final int ARRET = 7;
    public static final int REMBOBINE = 8;
    public static final int CADRAN = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {40, 40, 88, 24, 32, 28, 36, 32, 24, 40, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 64, 12, 16, 14, 18, 16, 12, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private CadranAnims() {
    }
}
