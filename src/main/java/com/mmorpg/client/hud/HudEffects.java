package com.mmorpg.client.hud;

import com.mmorpg.network.Payloads;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.Iterator;
import java.util.List;

/** Etat ephemere du HUD : textes de combat flottants et bannieres d'annonce. */
public final class HudEffects {
    public static final long TEXT_LIFE_MS = 1100;
    public static final long BANNER_LIFE_MS = 3200, BANNER_FADE_MS = 500;

    public static final class FloatingText {
        public final double x, y, z;
        public final float amount;
        public final int kind;
        public final long born;
        public final double jitterX;

        FloatingText(double x, double y, double z, float amount, int kind, long born, double jitterX) {
            this.x = x;
            this.y = y;
            this.z = z;
            this.amount = amount;
            this.kind = kind;
            this.born = born;
            this.jitterX = jitterX;
        }
    }

    public record Banner(int kind, String title, String subtitle, int color, long start) {
    }

    private static final List<FloatingText> TEXTS = new ArrayList<>();
    private static final Deque<Banner> BANNERS = new ArrayDeque<>();
    private static Banner current;
    private static long end;

    private HudEffects() {
    }

    public static synchronized void addText(Payloads.CombatText p) {
        if (TEXTS.size() > 80) TEXTS.remove(0);
        double jitter = (Math.random() - 0.5) * 0.6;
        TEXTS.add(new FloatingText(p.x(), p.y(), p.z(), p.amount(), p.kind(), System.currentTimeMillis(), jitter));
    }

    public static synchronized List<FloatingText> texts() {
        long now = System.currentTimeMillis();
        Iterator<FloatingText> it = TEXTS.iterator();
        while (it.hasNext()) {
            if (now - it.next().born > TEXT_LIFE_MS) it.remove();
        }
        return new ArrayList<>(TEXTS);
    }

    public static synchronized void addBanner(Payloads.Notify n) {
        if (BANNERS.size() > 5) BANNERS.pollFirst();
        BANNERS.addLast(new Banner(n.kind(), n.title(), n.subtitle(), n.color(), 0));
    }

    /** Banniere en cours d'affichage (ou nulle). Elle attend la fin d'un carton plein ecran pour ne pas s'y superposer. */
    public static synchronized Banner banner() {
        long now = now();
        boolean card = com.mmorpg.client.AreaEntryClient.active() || BossTitleCard.active();
        if (current != null) {
            long age = now - current.start();
            // plus courte si d'autres annonces attendent ; toujours le temps de s'effacer
            if (card && end > now + 300) {
                end = now + 300;
                if (age < 1200) BANNERS.addFirst(new Banner(current.kind(), current.title(), current.subtitle(), current.color(), 0));
            } else if (!BANNERS.isEmpty()) end = Math.min(end, Math.max(current.start() + 1600, now + BANNER_FADE_MS));
            if (now >= end) current = null;
        }
        if (current == null && !card && !BANNERS.isEmpty()) {
            Banner b = BANNERS.pollFirst();
            current = new Banner(b.kind(), b.title(), b.subtitle(), b.color(), now);
            end = now + BANNER_LIFE_MS;
        }
        return current;
    }

    /** Secondes ecoulees depuis le debut de la banniere en cours. */
    public static synchronized float bannerSeconds() {
        return current == null ? 0F : (now() - current.start()) / 1000F;
    }

    /** Opacite de fin de la banniere en cours. */
    public static synchronized float bannerAlpha() {
        return current == null ? 0F : Math.clamp((end - now()) / (float) BANNER_FADE_MS, 0F, 1F);
    }

    private static long now() {
        return com.mmorpg.client.ShowClock.nanos() / 1_000_000L;
    }

    public static synchronized void clear() {
        TEXTS.clear();
        BANNERS.clear();
        current = null;
    }
}
