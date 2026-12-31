// Genere automatiquement par art/mobs_donjons/generer.py bibliotheque_arcanique encrelin - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.biblio;

/** Animations de Encrelin : indices, durees et instants de frappe (en ticks). */
public final class EncrelinAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int GIFLE = 2;
    public static final int CRACHAT = 3;
    public static final int DEFERLANTE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 18, 24, 30, 40, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 12, 15, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private EncrelinAnims() {
    }
}
