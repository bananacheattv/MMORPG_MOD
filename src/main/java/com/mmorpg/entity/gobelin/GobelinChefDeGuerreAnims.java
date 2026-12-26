// Genere automatiquement par art/famille_gobelin/generer.py gobelin_chef_de_guerre - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.gobelin;

/** Animations de Chef de guerre gobelin : indices, durees et instants de frappe (en ticks). */
public final class GobelinChefDeGuerreAnims {
    public static final int REPOS = 0;
    public static final int COURSE = 1;
    public static final int EVEIL = 2;
    public static final int HACHE = 3;
    public static final int FRACAS = 4;
    public static final int CHARGE = 5;
    public static final int COR = 6;
    public static final int BOMBARDEMENT = 7;
    public static final int BOND = 8;
    public static final int DEGATS = 9;
    public static final int MORT = 10;
    public static final int COUNT = 11;
    public static final int[] LENGTH_TICKS = {60, 14, 52, 26, 32, 30, 40, 44, 34, 10, 48};
    public static final int[] STRIKE_TICKS = {0, 0, 32, 12, 17, 9, 18, 19, 19, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, true};

    private GobelinChefDeGuerreAnims() {
    }
}
