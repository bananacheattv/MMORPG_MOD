// Genere automatiquement par art/famille_end/generer.py nihilarque - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Nihilarque, l'Archonte du Néant : indices, durees et instants de frappe (en ticks). */
public final class NihilarqueAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int EVEIL = 2;
    public static final int FAUCHAGE = 3;
    public static final int ORBES = 4;
    public static final int FAILLES = 5;
    public static final int PICS = 6;
    public static final int APPEL = 7;
    public static final int SINGULARITE = 8;
    public static final int DEGATS = 9;
    public static final int MORT = 10;
    public static final int COUNT = 11;
    public static final int[] LENGTH_TICKS = {60, 40, 60, 32, 36, 36, 32, 44, 60, 10, 60};
    public static final int[] STRIKE_TICKS = {0, 0, 40, 16, 18, 20, 17, 26, 44, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, true};

    private NihilarqueAnims() {
    }
}
