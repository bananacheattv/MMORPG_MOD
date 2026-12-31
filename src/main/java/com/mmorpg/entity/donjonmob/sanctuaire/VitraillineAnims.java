// Genere automatiquement par art/mobs_donjons/generer.py sanctuaire_glace vitrailline - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjonmob.sanctuaire;

/** Animations de Vitrailline : indices, durees et instants de frappe (en ticks). */
public final class VitraillineAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int ECLATS = 2;
    public static final int ROSACE = 3;
    public static final int TOURNOI = 4;
    public static final int DEGATS = 5;
    public static final int MORT = 6;
    public static final int COUNT = 7;
    public static final int[] LENGTH_TICKS = {52, 20, 30, 40, 28, 9, 40};
    public static final int[] STRIKE_TICKS = {0, 0, 12, 16, 11, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, true};

    private VitraillineAnims() {
    }
}
