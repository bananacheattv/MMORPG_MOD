// Genere automatiquement par art/boss_donjons/generer.py jadeon - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Jadéon, l’Empereur de Jade : indices, durees et instants de frappe (en ticks). */
public final class JadeonAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int PAUME = 3;
    public static final int DISQUES = 4;
    public static final int DRAGON = 5;
    public static final int PORTES = 6;
    public static final int SCEPTRE = 7;
    public static final int LOTUS = 8;
    public static final int REGARD = 9;
    public static final int VOLTEFACE = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {80, 40, 88, 28, 32, 40, 36, 28, 36, 48, 16, 10, 72};
    public static final int[] STRIKE_TICKS = {0, 0, 60, 14, 16, 20, 18, 14, 18, 20, 0, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, true, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private JadeonAnims() {
    }
}
