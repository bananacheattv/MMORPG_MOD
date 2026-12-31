// Genere automatiquement par art/mobs_donjons/generer.py temple_tempetes griffoudre - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.tempetes;

/** Animations de Griffoudre : indices, durees et instants de frappe (en ticks). */
public final class GriffoudreAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int PLUMES = 2;
    public static final int SERRES = 3;
    public static final int TORNADE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {28, 16, 30, 36, 40, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 13, 15, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GriffoudreAnims() {
    }
}
