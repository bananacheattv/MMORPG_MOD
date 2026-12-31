// Genere automatiquement par art/mobs_donjons/generer.py temple_englouti nautilame - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.englouti;

/** Animations de Nautilame : indices, durees et instants de frappe (en ticks). */
public final class NautilameAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int LAMES = 2;
    public static final int ROULADE = 3;
    public static final int ENCRE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 16, 26, 36, 34, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 12, 15, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private NautilameAnims() {
    }
}
