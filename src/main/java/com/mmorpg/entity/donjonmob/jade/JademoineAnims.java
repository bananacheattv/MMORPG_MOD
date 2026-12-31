// Genere automatiquement par art/mobs_donjons/generer.py temple_jade jademoine - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.jade;

/** Animations de Jademoine : indices, durees et instants de frappe (en ticks). */
public final class JademoineAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int PAUME = 2;
    public static final int CHAPELET = 3;
    public static final int SCEAUX = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {64, 28, 26, 32, 44, 10, 52};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 15, 22, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private JademoineAnims() {
    }
}
