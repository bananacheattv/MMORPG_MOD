// Genere automatiquement par art/famille_gobelin/generer.py gobelin_cogneur - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.gobelin;

/** Animations de Gobelin cogneur : indices, durees et instants de frappe (en ticks). */
public final class GobelinCogneurAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int COUP = 2;
    public static final int TOURBILLON = 3;
    public static final int BOND = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {52, 13, 22, 32, 30, 9, 32};
    public static final int[] STRIKE_TICKS = {0, 0, 11, 12, 17, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GobelinCogneurAnims() {
    }
}
