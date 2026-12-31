// Genere automatiquement par art/mobs_donjons/generer.py temple_jade carpelong - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.jade;

/** Animations de Carpelong : indices, durees et instants de frappe (en ticks). */
public final class CarpelongAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int JET = 2;
    public static final int QUEUE = 3;
    public static final int TORRENT = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 20, 30, 30, 42, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 14, 13, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private CarpelongAnims() {
    }
}
