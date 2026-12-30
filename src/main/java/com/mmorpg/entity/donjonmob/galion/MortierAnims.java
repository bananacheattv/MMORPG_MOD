// Genere automatiquement par art/mobs_donjons/generer.py galion_brumes mortier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.galion;

/** Animations de Mortier : indices, durees et instants de frappe (en ticks). */
public final class MortierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int BOMBARDE = 2;
    public static final int SALVE = 3;
    public static final int BOUTEFEU = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 32, 30, 44, 20, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 16, 22, 9, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private MortierAnims() {
    }
}
