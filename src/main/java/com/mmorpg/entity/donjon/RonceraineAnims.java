// Genere automatiquement par art/boss_donjons/generer.py ronceraine - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Ronceraine, la Reine des Ronces : indices, durees et instants de frappe (en ticks). */
public final class RonceraineAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int FOUET = 3;
    public static final int ETREINTE = 4;
    public static final int GRAINES = 5;
    public static final int ESSAIM = 6;
    public static final int PETALES = 7;
    public static final int SAISIE = 8;
    public static final int COMMUNION = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 24, 32, 32, 36, 40, 28, 52, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 16, 14, 16, 18, 10, 28, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private RonceraineAnims() {
    }
}
