// Genere automatiquement par art/famille_feu/generer.py volcarion - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.feu;

/** Animations de Volcarion, le Cœur du Volcan : indices, durees et instants de frappe (en ticks). */
public final class VolcarionAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int MARTEAU = 3;
    public static final int BALAYAGE = 4;
    public static final int METEORES = 5;
    public static final int COULEE = 6;
    public static final int APPEL = 7;
    public static final int CATACLYSME = 8;
    public static final int DEGATS = 9;
    public static final int MORT = 10;
    public static final int COUNT = 11;
    public static final int[] LENGTH_TICKS = {60, 32, 60, 28, 30, 36, 32, 44, 52, 10, 60};
    public static final int[] STRIKE_TICKS = {0, 0, 40, 16, 15, 22, 19, 26, 32, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, true};

    private VolcarionAnims() {
    }
}
