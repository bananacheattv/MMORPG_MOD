// Genere automatiquement par art/mobs_donjons/generer.py forge_naine rivetier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.forge;

/** Animations de Rivetier : indices, durees et instants de frappe (en ticks). */
public final class RivetierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int RIVET = 2;
    public static final int RAFALE = 3;
    public static final int CLOUAGE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 20, 26, 34, 32, 10, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 14, 15, 16, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private RivetierAnims() {
    }
}
