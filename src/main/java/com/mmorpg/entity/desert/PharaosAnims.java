// Genere automatiquement par art/famille_desert/generer.py pharaos - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.desert;

/** Animations de Pharaos : indices, durees et instants de frappe (en ticks). */
public final class PharaosAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int KHOPESH = 3;
    public static final int TOURBILLON = 4;
    public static final int CRANES = 5;
    public static final int SABLES = 6;
    public static final int OBELISQUES = 7;
    public static final int REVEIL = 8;
    public static final int JUGEMENT = 9;
    public static final int DEGATS = 10;
    public static final int MORT = 11;
    public static final int COUNT = 12;
    public static final int[] LENGTH_TICKS = {60, 28, 60, 22, 32, 26, 28, 30, 40, 48, 10, 60};
    public static final int[] STRIKE_TICKS = {0, 0, 40, 11, 12, 10, 16, 17, 26, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, true};

    private PharaosAnims() {
    }
}
