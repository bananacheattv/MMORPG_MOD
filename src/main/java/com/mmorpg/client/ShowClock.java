package com.mmorpg.client;

import net.minecraft.client.Minecraft;

/**
 * Horloge des animations d'interface (cartons-titres, barres de boss, annonces) : le temps reel en jeu normal ; pendant une
 * vitrine filmee image par image ({@link #virtual()}), le temps du jeu (ticks + fraction), pour que les animations gardent leur
 * vitesse quand le jeu est ralenti pour le tournage.
 */
public final class ShowClock {
    private static boolean virtual;
    private static long origin;
    private static long ticks;

    private ShowClock() {
    }

    /** Passe sur le temps du jeu (vitrines filmees). */
    public static void useGameTime() {
        if (virtual) return;
        virtual = true;
        origin = System.nanoTime();
        ticks = 0;
    }

    public static boolean virtual() {
        return virtual;
    }

    /** A appeler a chaque tick client tant que l'horloge suit le jeu. */
    public static void tick() {
        if (virtual) ticks++;
    }

    public static long nanos() {
        if (!virtual) return System.nanoTime();
        float pt = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false);
        return origin + (long) ((ticks + pt) * 50_000_000.0);
    }
}
