package com.mmorpg.client.hud;

import com.mmorpg.MMORPG;
import com.mmorpg.client.cinematic.Ease;
import com.mmorpg.client.ui.Ui;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;

/**
 * Carton d'apparition d'un boss : quand un boss vient de surgir pres du joueur, une bande sombre s'ouvre au tiers de l'ecran,
 * deux filets aux couleurs du boss s'etirent depuis le centre, son nom s'ecrit lettre a lettre en grand, puis son epithete et
 * son niveau ; le tout s'efface au bout de quatre secondes. Affiche aussi pendant la camera du rituel ({@code BossRevealClient}).
 */
public final class BossTitleCard {
    public static final Identifier LAYER = MMORPG.id("boss_title");
    private static final float DELAY = 0.9F, LIFE = 4.6F;
    private static final Set<UUID> SHOWN = new HashSet<>();
    private static long startNanos;
    private static boolean active;
    private static boolean spoken = true;
    private static String full = "";
    private static String name = "", epithet = "", sub = "";
    private static BossBarStyles.Style style = BossBarStyles.DEFAULT;

    private BossTitleCard() {
    }

    /** Lance le carton pour un boss (une seule fois par boss). */
    public static void trigger(UUID id, String key, String fullName, int level) {
        if (!SHOWN.add(id)) return;
        String[] n = BossBarHud.splitName(fullName);
        name = n[0];
        epithet = n[1];
        sub = "Niveau " + level + "  ·  Boss";
        style = BossBarStyles.of(key);
        startNanos = com.mmorpg.client.ShowClock.nanos();
        active = true;
        spoken = false;
        full = fullName;
    }

    public static boolean active() {
        return active;
    }

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        if (!active) return;
        float t = (com.mmorpg.client.ShowClock.nanos() - startNanos) / 1.0E9F - DELAY;
        if (t < 0) return;
        if (!spoken) {
            spoken = true;
            com.mmorpg.client.VoiceClient.narrate(full);
        }
        if (t > LIFE) {
            active = false;
            return;
        }
        Font f = Minecraft.getInstance().font;
        int w = g.guiWidth(), h = g.guiHeight();
        float open = Ease.OUT_CUBIC.apply(Mth.clamp(t / 0.5F, 0F, 1F));
        float out = 1F - Ease.IN_OUT_CUBIC.apply(Mth.clamp((t - (LIFE - 0.7F)) / 0.7F, 0F, 1F));
        float a = out;
        int cy = Math.round(h * 0.30F);
        int band = Math.round(34 * open);
        // bande sombre degradee (plus dense au centre)
        g.fillGradient(0, cy - band, w, cy, Ui.alpha(0x00000000, a), Ui.alpha(0xB0000000, a));
        g.fillGradient(0, cy, w, cy + band, Ui.alpha(0xB0000000, a), Ui.alpha(0x00000000, a));
        // filets qui s'etirent depuis le centre, losanges aux extremites
        float line = Ease.OUT_CUBIC.apply(Mth.clamp((t - 0.15F) / 0.9F, 0F, 1F));
        int half = Math.round(Math.min(w * 0.42F, 230) * line);
        int ly1 = cy - 15, ly2 = cy + 17;
        g.fill(w / 2 - half, ly1, w / 2 + half, ly1 + 1, Ui.alpha(style.accent(), a));
        g.fill(w / 2 - half, ly2, w / 2 + half, ly2 + 1, Ui.alpha(style.accent(), a));
        g.fill(w / 2 - half / 2, ly1 - 1, w / 2 + half / 2, ly1, Ui.alpha(style.accent(), a * 0.35F));
        g.fill(w / 2 - half / 2, ly2 + 1, w / 2 + half / 2, ly2 + 2, Ui.alpha(style.accent(), a * 0.35F));
        if (half > 6) {
            for (int s = -1; s <= 1; s += 2) {
                Ui.diamond(g, w / 2 + s * half, ly1, 3, Ui.alpha(style.title(), a));
                Ui.diamond(g, w / 2 + s * half, ly2, 3, Ui.alpha(style.title(), a));
            }
            Ui.diamond(g, w / 2, ly1, 4, Ui.alpha(style.title(), a));
            Ui.diamond(g, w / 2, ly2 + 1, 2, Ui.alpha(style.title(), a));
        }
        // nom : lettres espacees qui apparaissent une a une (chacune descend et s'eclaircit)
        String title = name.toUpperCase(Locale.ROOT);
        float scale = 2.6F, spacing = 1.6F;
        float total = 0;
        for (int i = 0; i < title.length(); i++) total += f.width(String.valueOf(title.charAt(i))) * scale + spacing * scale;
        total -= spacing * scale;
        float x = w / 2F - total / 2F;
        for (int i = 0; i < title.length(); i++) {
            String c = String.valueOf(title.charAt(i));
            float lt = Mth.clamp((t - 0.25F - i * 0.045F) / 0.35F, 0F, 1F);
            float e = Ease.OUT_CUBIC.apply(lt);
            if (lt > 0) {
                int col = Ui.mix(0xFFFFFFFF, style.title(), Mth.clamp((t - 0.25F - i * 0.045F) / 0.8F, 0F, 1F));
                Ui.scaledText(g, c, x, cy - 11 - 5F * (1F - e), scale, Ui.alpha(col, e * a), false);
            }
            x += f.width(c) * scale + spacing * scale;
        }
        // epithete puis niveau
        float ep = Ease.OUT_CUBIC.apply(Mth.clamp((t - 0.9F) / 0.5F, 0F, 1F));
        if (!epithet.isEmpty() && ep > 0) Ui.scaledText(g, epithet, w / 2F, cy + 21 + 3F * (1F - ep), 1.15F, Ui.alpha(style.epithet(), ep * a), true);
        float sb = Ease.OUT_CUBIC.apply(Mth.clamp((t - 1.3F) / 0.5F, 0F, 1F));
        if (sb > 0) Ui.scaledText(g, sub, w / 2F, cy + 35, 0.8F, Ui.alpha(0xFFD8D0DC, sb * a * 0.9F), true);
    }

    public static void reset() {
        SHOWN.clear();
        active = false;
    }
}
