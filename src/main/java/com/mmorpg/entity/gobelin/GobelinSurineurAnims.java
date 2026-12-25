// Genere automatiquement par art/famille_gobelin/generer.py gobelin_surineur - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.gobelin;

/** Animations de Gobelin surineur : indices, durees et instants de frappe (en ticks). */
public final class GobelinSurineurAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int LANCER = 2;
    public static final int RUEE = 3;
    public static final int FUMEE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {32, 10, 20, 24, 32, 8, 30};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 8, 9, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GobelinSurineurAnims() {
    }
}
