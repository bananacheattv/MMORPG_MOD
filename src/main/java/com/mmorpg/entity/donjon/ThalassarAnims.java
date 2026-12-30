// Genere automatiquement par art/boss_donjons/generer.py thalassar - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Thalassar, le Léviathan Englouti : indices, durees et instants de frappe (en ticks). */
public final class ThalassarAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int MORSURE = 3;
    public static final int TROMBE = 4;
    public static final int TOURBILLONS = 5;
    public static final int QUEUE = 6;
    public static final int CORAIL = 7;
    public static final int RAZ = 8;
    public static final int ABYSSES = 9;
    public static final int CRACHE = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 24, 36, 32, 28, 32, 44, 48, 16, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 18, 16, 14, 16, 22, 20, 8, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private ThalassarAnims() {
    }
}
