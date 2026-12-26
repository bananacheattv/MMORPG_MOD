// Genere automatiquement par art/famille_feu/generer.py molossard - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Molossard : indices, durees et instants de frappe (en ticks). */
public final class MolossardAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int CROCS = 2;
    public static final int RUEE = 3;
    public static final int EMBRASEMENT = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 10, 20, 32, 36, 9, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 6, 11, 19, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private MolossardAnims() {
    }
}
