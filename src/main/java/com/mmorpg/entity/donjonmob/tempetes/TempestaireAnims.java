// Genere automatiquement par art/mobs_donjons/generer.py temple_tempetes tempestaire - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.tempetes;

/** Animations de Tempestaire : indices, durees et instants de frappe (en ticks). */
public final class TempestaireAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int ORBES = 2;
    public static final int COLONNES = 3;
    public static final int TEMPETE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 24, 32, 40, 52, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 16, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private TempestaireAnims() {
    }
}
