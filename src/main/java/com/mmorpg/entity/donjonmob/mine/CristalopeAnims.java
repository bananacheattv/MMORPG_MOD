// Genere automatiquement par art/mobs_donjons/generer.py mine_amethyste cristalope - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.mine;

/** Animations de Cristalope : indices, durees et instants de frappe (en ticks). */
public final class CristalopeAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MORSURE = 2;
    public static final int ROULADE = 3;
    public static final int HERISSON = 4;
    public static final int CHOC = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {60, 16, 18, 52, 36, 32, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 8, 10, 20, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private CristalopeAnims() {
    }
}
