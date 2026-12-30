// Genere automatiquement par art/boss_donjons/generer.py alchimere - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Alchimère, l’Expérience Réussie : indices, durees et instants de frappe (en ticks). */
public final class AlchimereAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int PINCE = 3;
    public static final int JET = 4;
    public static final int FIOLES = 5;
    public static final int GEYSERS = 6;
    public static final int REACTION = 7;
    public static final int DELUGE = 8;
    public static final int NEUTRALISATION = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {60, 24, 88, 24, 32, 32, 36, 40, 44, 40, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 14, 16, 18, 20, 22, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private AlchimereAnims() {
    }
}
