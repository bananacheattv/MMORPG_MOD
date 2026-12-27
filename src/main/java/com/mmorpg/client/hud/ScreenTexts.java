package com.mmorpg.client.hud;

import com.mmorpg.client.ui.Ui;
import com.mmorpg.mixin.HudTextAccessor;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;

/**
 * Textes vanilla redessines dans le style des cartons du mod : titre et sous-titre ({@code /title}, scenes de Flammeche,
 * avertissements) et message d'action au-dessus de la barre d'objets. Les durees et fondus demandes par le serveur sont gardes.
 */
public final class ScreenTexts {
    private static final int DEFAULT_COLOR = 0xFFFFD27A;
    private static Component lastTitle, lastSub;
    private static TitleCard card;

    private ScreenTexts() {
    }

    public static void title(GuiGraphicsExtractor g, DeltaTracker delta) {
        HudTextAccessor hud = (HudTextAccessor) Minecraft.getInstance().gui.hud;
        Component title = hud.aeloria$title();
        if (title == null || hud.aeloria$titleTime() <= 0) {
            card = null;
            lastTitle = null;
            return;
        }
        Component sub = hud.aeloria$subtitle() == null ? Component.empty() : hud.aeloria$subtitle();
        if (card == null || !title.equals(lastTitle) || !sub.equals(lastSub)) {
            lastTitle = title;
            lastSub = sub;
            card = TitleCard.of(title, sub, TitleCard.Tone.of(firstColor(title)), 2.6F).pace(1.5F);
        }
        float left = hud.aeloria$titleTime() - delta.getGameTimeDeltaPartialTick(false);
        int fadeOut = hud.aeloria$fadeOut();
        float t = (hud.aeloria$fadeIn() + hud.aeloria$stay() + fadeOut - left) / 20F;
        // sans fondu d'entree (compte a rebours...) la carte est posee d'emblee
        if (hud.aeloria$fadeIn() <= 0) t += 10F;
        float a = fadeOut <= 0 ? 1F : Mth.clamp(left / fadeOut, 0F, 1F);
        g.nextStratum();
        card.draw(g, g.guiWidth() / 2F, Math.round(g.guiHeight() * 0.30F), g.guiWidth() * 0.84F, Math.max(0F, t), a);
    }

    private static int firstColor(Component text) {
        int[] found = {0};
        text.getVisualOrderText().accept((i, style, cp) -> {
            if (style.getColor() != null) found[0] = 0xFF000000 | style.getColor().getValue();
            return found[0] == 0;
        });
        return found[0] == 0 || found[0] == 0xFFFFFFFF ? DEFAULT_COLOR : found[0];
    }

    public static void overlay(GuiGraphicsExtractor g, DeltaTracker delta) {
        HudTextAccessor hud = (HudTextAccessor) Minecraft.getInstance().gui.hud;
        Component text = hud.aeloria$overlay();
        if (text == null || hud.aeloria$overlayTime() <= 0) return;
        float left = hud.aeloria$overlayTime() - delta.getGameTimeDeltaPartialTick(false);
        float a = Mth.clamp(left / 20F, 0F, 1F);
        int base = hud.aeloria$overlayRainbow() ? Mth.hsvToArgb(Math.max(0F, left) / 50F, 0.45F, 1F, 255) : 0xFFF6EEE4;
        g.nextStratum();
        ribbon(g, text, g.guiWidth() / 2, g.guiHeight() - 72, base, firstColor(text), a);
    }

    /** Ligne courte (message d'action, alerte) : bande estompee, texte, filet et losanges dessous. */
    public static void ribbon(GuiGraphicsExtractor g, Component text, int cx, int y, int textColor, int accent, float a) {
        if (a <= 0.02F || text.getString().isEmpty()) return;
        Font f = Minecraft.getInstance().font;
        int w = f.width(text);
        float s = Math.min(1F, (g.guiWidth() - 40F) / Math.max(1, w));
        int half = Math.round(w * s / 2F) + 10;
        TitleCard.softBand(g, cx, y - 2, y + 11, 7, half + 34, a);
        TitleCard.rule(g, cx, y + 11, half, TitleCard.Tone.of(accent), 2, a * 0.9F);
        g.pose().pushMatrix();
        g.pose().translate(cx, y);
        g.pose().scale(s, s);
        g.text(f, text, -w / 2, 0, Ui.alpha(textColor, a), true);
        g.pose().popMatrix();
    }
}
