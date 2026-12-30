// Genere automatiquement par art/boss_donjons/generer.py fornax - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Fornax, le Colosse des Profondeurs : indices, durees et instants de frappe (en ticks). */
public final class FornaxAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int MARTEAU = 3;
    public static final int TENAILLES = 4;
    public static final int COULEE = 5;
    public static final int ETINCELLES = 6;
    public static final int SOUFFLET = 7;
    public static final int ENCLUMES = 8;
    public static final int FOURNAISE = 9;
    public static final int FORGE = 10;
    public static final int FOYER = 11;
    public static final int DEGATS = 12;
    public static final int MORT = 13;
    public static final int COUNT = 14;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 28, 24, 36, 24, 32, 36, 52, 52, 36, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 14, 12, 18, 12, 16, 18, 26, 24, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, false, true};

    private FornaxAnims() {
    }
}
