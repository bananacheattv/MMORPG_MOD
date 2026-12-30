// Genere automatiquement par art/boss_donjons/generer.py silence - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Le Cœur du Silence : indices, durees et instants de frappe (en ticks). */
public final class SilenceAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int FRAPPE = 3;
    public static final int CRI_MUET = 4;
    public static final int ECHOS = 5;
    public static final int BATTEMENT = 6;
    public static final int MAINS = 7;
    public static final int CHAPE = 8;
    public static final int COCON = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {40, 40, 92, 24, 28, 36, 40, 32, 32, 40, 10, 76};
    public static final int[] STRIKE_TICKS = {0, 0, 68, 12, 14, 18, 12, 16, 16, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private SilenceAnims() {
    }
}
