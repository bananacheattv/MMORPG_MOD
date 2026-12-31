// Genere automatiquement par art/mobs_donjons/generer.py cite_silence ameporteur - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.silence;

/** Animations de Âmeporteur : indices, durees et instants de frappe (en ticks). */
public final class AmeporteurAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int BALANCIER = 2;
    public static final int AMES = 3;
    public static final int VEILLEE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 26, 30, 36, 44, 9, 44};
    public static final int[] STRIKE_TICKS = {0, 0, 13, 14, 17, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private AmeporteurAnims() {
    }
}
