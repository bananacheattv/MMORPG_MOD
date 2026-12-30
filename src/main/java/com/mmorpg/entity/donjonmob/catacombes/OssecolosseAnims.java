// Genere automatiquement par art/mobs_donjons/generer.py catacombes ossecolosse - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.catacombes;

/** Animations de Ossecolosse : indices, durees et instants de frappe (en ticks). */
public final class OssecolosseAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int MARTELEMENT = 2;
    public static final int ECLATS = 3;
    public static final int OSSUAIRE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {60, 32, 32, 28, 36, 10, 52};
    public static final int[] STRIKE_TICKS = {0, 0, 17, 14, 22, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private OssecolosseAnims() {
    }
}
