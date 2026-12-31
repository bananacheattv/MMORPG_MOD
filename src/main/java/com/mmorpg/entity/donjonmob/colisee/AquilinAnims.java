// Genere automatiquement par art/mobs_donjons/generer.py colisee_marbre aquilin - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.colisee;

/** Animations de Aquilin : indices, durees et instants de frappe (en ticks). */
public final class AquilinAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int SERRES = 2;
    public static final int PLUMES = 3;
    public static final int TEMPETE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {24, 14, 32, 30, 44, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 12, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private AquilinAnims() {
    }
}
