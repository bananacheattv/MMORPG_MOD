// Genere automatiquement par art/boss_donjons/generer.py morvran - ne pas modifier a la main (relancer le script).
package com.mmorpg.entity.donjon;

/** Animations de Morvran, le Capitaine Noyé : indices, durees et instants de frappe (en ticks). */
public final class MorvranAnims {
    public static final int REPOS = 0;
    public static final int MARCHE = 1;
    public static final int EVEIL = 2;
    public static final int ANCRE = 3;
    public static final int CHAINE = 4;
    public static final int HARPON = 5;
    public static final int BORDEE = 6;
    public static final int LAME = 7;
    public static final int BRUME = 8;
    public static final int CROCHET = 9;
    public static final int CLOCHE = 10;
    public static final int DEGATS = 11;
    public static final int MORT = 12;
    public static final int COUNT = 13;
    public static final int[] LENGTH_TICKS = {72, 32, 80, 28, 36, 32, 40, 32, 24, 20, 48, 10, 68};
    public static final int[] STRIKE_TICKS = {0, 0, 52, 14, 16, 12, 20, 16, 10, 9, 24, 0, 0};
    public static final boolean[] LOOPING = {true, true, false, false, false, false, false, false, false, false, false, false, false};
    /** Animation qui reste figee sur sa derniere pose jusqu'a l'animation suivante. */
    public static final boolean[] HOLD = {false, false, false, false, false, false, false, false, false, false, false, false, true};

    private MorvranAnims() {
    }
}
