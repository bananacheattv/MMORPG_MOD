// Genere automatiquement par art/famille_desert/generer.py embaumos - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Embaumos : indices, durees et instants de frappe (en ticks). */
public final class EmbaumosAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int CROCHET = 2;
    public static final int BANDELETTES = 3;
    public static final int JARRE = 4;
    public static final int RITUEL = 5;
    public static final int DEGATS = 6;
    public static final int MORT = 7;
    public static final int COUNT = 8;
    public static final int[] LENGTH_TICKS = {64, 24, 18, 24, 26, 44, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 9, 12, 15, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, true};

    private EmbaumosAnims() {
    }
}
