// Genere automatiquement par art/boss_donjons/generer.py vesperal - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Vesperal, l'Organiste des Morts : indices, durees et instants de frappe (en ticks). */
public final class VesperalAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int ENCENSOIR = 3;
    public static final int ACCORD = 4;
    public static final int GLAS = 5;
    public static final int FUGUE = 6;
    public static final int NOTES = 7;
    public static final int DIES_IRAE = 8;
    public static final int REQUIEM = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 24, 32, 28, 28, 36, 52, 52, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 16, 14, 12, 16, 28, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private VesperalAnims() {
    }
}
