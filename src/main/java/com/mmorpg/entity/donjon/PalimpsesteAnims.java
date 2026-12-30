// Genere automatiquement par art/boss_donjons/generer.py palimpseste - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Palimpseste, le Grimoire Dévoreur : indices, durees et instants de frappe (en ticks). */
public final class PalimpsesteAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int CLAQUE = 3;
    public static final int PAGES = 4;
    public static final int ENCRE = 5;
    public static final int RUNES = 6;
    public static final int RAYONNAGES = 7;
    public static final int TEMPETE = 8;
    public static final int ENIGME = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {60, 40, 88, 24, 32, 32, 40, 36, 44, 48, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 12, 16, 16, 20, 18, 22, 20, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private PalimpsesteAnims() {
    }
}
