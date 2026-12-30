// Genere automatiquement par art/mobs_donjons/generer.py catacombes flagellant - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.catacombes;

/** Animations de Flagellant : indices, durees et instants de frappe (en ticks). */
public final class FlagellantAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int FLAGELLATION = 2;
    public static final int CHAINE = 3;
    public static final int PENITENCE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 28, 22, 28, 36, 9, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 12, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private FlagellantAnims() {
    }
}
