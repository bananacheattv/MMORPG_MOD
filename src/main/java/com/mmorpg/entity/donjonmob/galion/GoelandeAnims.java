// Genere automatiquement par art/mobs_donjons/generer.py galion_brumes goelande - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.galion;

/** Animations de Goélande : indices, durees et instants de frappe (en ticks). */
public final class GoelandeAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int RASE = 2;
    public static final int NUEE = 3;
    public static final int BOURRASQUE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {16, 12, 28, 32, 24, 8, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 16, 14, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GoelandeAnims() {
    }
}
