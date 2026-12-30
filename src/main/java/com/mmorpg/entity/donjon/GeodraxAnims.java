// Genere automatiquement par art/boss_donjons/generer.py geodrax - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Géodrax, le Cœur de la Géode : indices, durees et instants de frappe (en ticks). */
public final class GeodraxAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int GRIFFES = 3;
    public static final int QUEUE = 4;
    public static final int ECLATS = 5;
    public static final int RUGISSEMENT = 6;
    public static final int ERUPTION = 7;
    public static final int ROULADE = 8;
    public static final int CHANT = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {64, 32, 72, 24, 30, 26, 34, 30, 48, 52, 10, 64};
    public static final int[] STRIKE_TICKS = {0, 0, 50, 12, 15, 15, 20, 16, 12, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private GeodraxAnims() {
    }
}
