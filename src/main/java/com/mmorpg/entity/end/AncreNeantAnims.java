// Genere automatiquement par art/famille_end/generer.py ancre_neant - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.end;

/** Animations de Cristal d'ancrage du Néant : indices, durees et instants de frappe (en ticks). */
public final class AncreNeantAnims {
    public static final int REPOS = 0;
    public static final int VOL = 1;
    public static final int SURGIT = 2;
    public static final int DEGATS = 3;
    public static final int MORT = 4;
    public static final int COUNT = 5;
    public static final int[] LENGTH_TICKS = {80, 40, 20, 8, 20};
    public static final int[] STRIKE_TICKS = {0, 0, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, true};

    private AncreNeantAnims() {
    }
}
