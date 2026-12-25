// Genere automatiquement par art/famille_desert/generer.py scorpios - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Scorpios : indices, durees et instants de frappe (en ticks). */
public final class ScorpiosAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int PINCES = 2;
    public static final int DARD = 3;
    public static final int VENIN = 4;
    public static final int TOURBILLON = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {60, 16, 16, 24, 28, 30, 9, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 8, 13, 16, 15, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private ScorpiosAnims() {
    }
}
