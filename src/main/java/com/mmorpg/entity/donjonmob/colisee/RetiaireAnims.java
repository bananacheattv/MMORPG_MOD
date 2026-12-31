// Genere automatiquement par art/mobs_donjons/generer.py colisee_marbre retiaire - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.colisee;

/** Animations de Rétiaire : indices, durees et instants de frappe (en ticks). */
public final class RetiaireAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int ESTOC = 2;
    public static final int FILET = 3;
    public static final int MOULINET = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 18, 22, 30, 28, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 12, 11, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private RetiaireAnims() {
    }
}
