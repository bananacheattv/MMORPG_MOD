// Genere automatiquement par art/mobs_donjons/generer.py mine_amethyste lanterneux - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.mine;

/** Animations de Lanterneux : indices, durees et instants de frappe (en ticks). */
public final class LanterneuxAnims {
    public static final int REPOS = 0;
    public static final int ALERTE = 1;
    public static final int EBLOUIR = 2;
    public static final int FOLLETS = 3;
    public static final int SOUFFLE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 24, 32, 28, 36, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 20, 14, 11, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private LanterneuxAnims() {
    }
}
