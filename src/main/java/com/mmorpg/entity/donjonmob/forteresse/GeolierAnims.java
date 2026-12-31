// Genere automatiquement par art/mobs_donjons/generer.py forteresse_infernale geolier - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.forteresse;

/** Animations de Geôlier : indices, durees et instants de frappe (en ticks). */
public final class GeolierAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int BOULET = 2;
    public static final int GRAPPIN = 3;
    public static final int CAGE = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {52, 24, 34, 30, 40, 10, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 16, 12, 18, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private GeolierAnims() {
    }
}
