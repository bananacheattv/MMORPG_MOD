// Genere automatiquement par art/famille_acide/generer.py scolastre - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.acide;

/** Animations de Scolastre : indices, durees et instants de frappe (en ticks). */
public final class ScolastreAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MORSURE = 2;
    public static final int GERBE = 3;
    public static final int FOUIR = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {48, 16, 22, 28, 60, 10, 36};
    public static final int[] STRIKE_TICKS = {0, 0, 10, 15, 18, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private ScolastreAnims() {
    }
}
