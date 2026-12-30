// Genere automatiquement par art/mobs_donjons/generer.py catacombes gargouillard - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.catacombes;

/** Animations de Gargouillard : indices, durees et instants de frappe (en ticks). */
public final class GargouillardAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int GRIFFES = 2;
    public static final int BOND = 3;
    public static final int GARGOUILLE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 24, 20, 30, 32, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 19, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GargouillardAnims() {
    }
}
