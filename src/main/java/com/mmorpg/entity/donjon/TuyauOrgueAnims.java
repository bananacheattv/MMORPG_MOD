// Genere automatiquement par art/boss_donjons/generer.py tuyau_orgue - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Tuyau d'orgue : indices, durees et instants de frappe (en ticks). */
public final class TuyauOrgueAnims {
    public static final int REPOS = 0;
    public static final int MUET = 1;
    public static final int DEGATS = 2;
    public static final int MORT = 3;
    public static final int COUNT = 4;
    public static final int[] LENGTH_TICKS = {20, 40, 10, 20};
    public static final int[] STRIKE_TICKS = {0, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, true};

    private TuyauOrgueAnims() {
    }
}
