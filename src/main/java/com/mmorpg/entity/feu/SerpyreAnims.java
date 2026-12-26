// Genere automatiquement par art/famille_feu/generer.py serpyre - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Serpyre : indices, durees et instants de frappe (en ticks). */
public final class SerpyreAnims {
    public static final int REPOS = 0;
    public static final int RAMPER = 1;
    public static final int MORSURE = 2;
    public static final int SOUFFLE = 3;
    public static final int FOUIR = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {56, 20, 22, 36, 56, 10, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 12, 42, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private SerpyreAnims() {
    }
}
