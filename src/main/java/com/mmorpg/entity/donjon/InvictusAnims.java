// Genere automatiquement par art/boss_donjons/generer.py invictus - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Invictus, le Champion Éternel : indices, durees et instants de frappe (en ticks). */
public final class InvictusAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int TAILLE = 3;
    public static final int BOUCLIER = 4;
    public static final int PILUMS = 5;
    public static final int SABLE = 6;
    public static final int LIONS = 7;
    public static final int SAUT = 8;
    public static final int ARENE = 9;
    public static final int DESIGNE = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 24, 28, 32, 28, 36, 40, 60, 24, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 14, 16, 14, 18, 22, 0, 12, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private InvictusAnims() {
    }
}
