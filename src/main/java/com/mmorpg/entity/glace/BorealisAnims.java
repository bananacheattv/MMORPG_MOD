// Genere automatiquement par art/famille_glace/generer.py borealis - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.glace;

/** Animations de Boréalis, le Mammouth des Glaces : indices, durees et instants de frappe (en ticks). */
public final class BorealisAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int DEFENSES = 3;
    public static final int PIETINEMENT = 4;
    public static final int BARRISSEMENT = 5;
    public static final int CHARGE = 6;
    public static final int GRELE = 7;
    public static final int APPEL = 8;
    public static final int HIVER = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {60, 32, 60, 24, 36, 32, 30, 40, 40, 52, 12, 60};
    public static final int[] STRIKE_TICKS = {0, 0, 40, 13, 22, 16, 12, 20, 24, 34, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private BorealisAnims() {
    }
}
