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
    public static final int RAYON = 9;
    public static final int METEORES = 10;
    public static final int EGIDE = 11;
    public static final int EGIDE_MAINTIEN = 12;
    public static final int EFFONDREMENT = 13;
    public static final int RELEVE = 14;
    public static final int TRANSFORMATION = 15;
    public static final int ULTIME = 16;
    public static final int DEGATS = 17;
    public static final int MORT = 18;
    public static final int COUNT = 19;
    public static final int[] LENGTH_TICKS = {60, 40, 60, 32, 36, 36, 32, 44, 60, 64, 48, 28, 40, 40, 40, 72, 68, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 40, 16, 18, 20, 17, 26, 44, 20, 24, 20, 0, 20, 28, 48, 52, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, false, true, false, false, false, false, true};

    private NihilarqueAnims() {
    }
}
