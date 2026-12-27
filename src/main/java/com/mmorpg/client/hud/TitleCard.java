package com.mmorpg.client.hud;

import com.mmorpg.client.cinematic.Ease;
import com.mmorpg.client.ui.Ui;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;

import java.util.ArrayList;
import java.util.List;

/**
 * Carton-titre commun a tous les textes affiches a l'ecran (zones, donjons, vagues, phases, victoire, annonces, titres vanilla,
 * chargement, mort...), dans le style du carton d'apparition des boss ({@link BossTitleCard}) : bande sombre, deux filets qui
 * s'etirent depuis le centre, losanges, lettres espacees qui se posent une a une, puis les lignes secondaires.
 * <p>Une carte se prepare une fois (les lettres sont mesurees a la construction) puis se dessine a chaque image avec le temps
 * ecoule : elle ne tient aucune horloge elle-meme.</p>
 */
public final class TitleCard {
    /** Couleurs d'une carte. @param title nom @param accent filets @param sub lignes secondaires */
    public record Tone(int title, int accent, int sub) {
        /** Nuances tirees d'une seule couleur : filets francs, titre eclairci, sous-titre presque blanc. */
        public static Tone of(int rgb) {
            int c = 0xFF000000 | rgb;
            return new Tone(Ui.mix(c, 0xFFFFFFFF, 0.38F), c, Ui.mix(c, 0xFFF2EAE0, 0.72F));
        }
    }

    private record Letter(Component text, float width, int color) {
    }

    /** Espace entre deux lettres, en pixels a l'echelle 1. */
    private static final float SPACING = 1.6F;
    /** Bande sombre derriere le texte. */
    private static final int BAND = 0xA0000000;
    private static final float KICKER_SCALE = 0.95F, SUB_SCALE = 1.15F, NOTE_SCALE = 0.9F;

    private final Tone tone;
    private final List<Letter> title;
    private final List<Letter> kicker;
    private final Component sub;
    private final String note;
    private final float scale;
    private float pace = 1F;
    /** Demi-largeur de la bande sombre ; negative : toute la largeur de l'ecran. */
    private float bandHalf = -1F;

    private TitleCard(List<Letter> title, String kicker, Component sub, String note, Tone tone, float scale) {
        this.title = title;
        this.kicker = letters(Component.literal(kicker));
        this.sub = sub;
        this.note = note;
        this.tone = tone;
        this.scale = scale;
    }

    /** @param kicker petite ligne au-dessus du filet du haut (vide : aucune) */
    public static TitleCard of(String kicker, String title, String sub, String note, Tone tone, float scale) {
        return new TitleCard(letters(Component.literal(title)), kicker, Component.literal(sub), note, tone, scale);
    }

    /** Titre deja mis en forme (titres vanilla) : les couleurs du texte sont gardees. */
    public static TitleCard of(Component title, Component sub, Tone tone, float scale) {
        return new TitleCard(letters(title), "", sub, "", tone, scale);
    }

    /** Vitesse de l'arrivee (1 = carton de boss ; plus grand pour une annonce breve). */
    public TitleCard pace(float value) {
        pace = value;
        return this;
    }

    /** Bande limitee a cette demi-largeur, estompee sur les cotes. */
    public TitleCard band(float half) {
        bandHalf = half;
        return this;
    }

    private static List<Letter> letters(Component text) {
        Font f = Minecraft.getInstance().font;
        List<Letter> out = new ArrayList<>();
        text.getVisualOrderText().accept((index, style, codePoint) -> {
            Component c = Component.literal(Character.toString(Character.toUpperCase(codePoint))).withStyle(style);
            out.add(new Letter(c, f.width(c), style.getColor() == null ? 0 : 0xFF000000 | style.getColor().getValue()));
            return true;
        });
        return out;
    }

    private static float width(List<Letter> letters) {
        float w = 0;
        for (Letter l : letters) w += l.width() + SPACING;
        return Math.max(0F, w - SPACING);
    }

    /** Echelle du titre reduite s'il ne tient pas dans {@code maxWidth}. */
    private float fitted(float maxWidth) {
        return Math.min(scale, maxWidth / Math.max(1F, width(title)));
    }

    /** Hauteur prise au-dessus du centre du titre (surtitre compris). */
    public float above() {
        return scale * 4.5F + 4F + (kicker.isEmpty() ? 4F : 16F);
    }

    private static float in(float t, float from, float length) {
        return Ease.OUT_CUBIC.apply(Mth.clamp((t - from) / length, 0F, 1F));
    }

    /** Effacement standard de fin de carton. */
    public static float fadeOut(float t, float life, float length) {
        return 1F - Ease.IN_OUT_CUBIC.apply(Mth.clamp((t - (life - length)) / length, 0F, 1F));
    }

    /**
     * Dessine la carte.
     *
     * @param cy       centre vertical du titre
     * @param maxWidth largeur disponible pour le texte
     * @param seconds  temps ecoule depuis le debut
     * @param a        opacite d'ensemble (fondu de sortie compris)
     */
    public void draw(GuiGraphicsExtractor g, float cx, int cy, float maxWidth, float seconds, float a) {
        if (a <= 0.02F || seconds < 0F) return;
        Font f = Minecraft.getInstance().font;
        float t = seconds * pace;
        float s = fitted(maxWidth);
        float textWidth = width(title) * s;
        int ly1 = cy - Math.round(4.5F * s + 3.3F), ly2 = cy + Math.round(4.5F * s + 5.3F);
        List<FormattedCharSequence> subLines = sub.getString().isEmpty() ? List.of() : f.split(sub, Math.max(60, (int) (maxWidth / SUB_SCALE)));
        int subY = ly2 + 5;
        int noteY = subY + (subLines.isEmpty() ? 1 : subLines.size() * 12 + 2);
        int bottom = note.isEmpty() ? (subLines.isEmpty() ? ly2 : subY + subLines.size() * 12) : noteY + 9;

        float open = in(t, 0F, 0.5F);
        int top = kicker.isEmpty() ? ly1 : ly1 - 12;
        band(g, cx, cy, Math.round((cy - top) * open), Math.round((bottom - cy) * open), Math.round(18 * open), a);
        // filets : au moins la largeur du titre, sans deborder
        float full = Math.min(maxWidth / 2F + 12F, Math.max(Math.min(maxWidth * 0.5F, 230F * s / 2.6F), textWidth / 2F + 14F));
        rules(g, Math.round(cx), ly1, ly2, Math.round(full * in(t, 0.15F, 0.9F)), a);

        if (!kicker.isEmpty()) {
            float k = in(t, 0.1F, 0.5F);
            line(g, kicker, cx - width(kicker) * KICKER_SCALE / 2F, ly1 - 14 - 3F * (1F - k), KICKER_SCALE, tone.sub(), 9F, 0F, k * a);
        }
        line(g, title, cx - textWidth / 2F, cy - 4.3F * s, s, tone.title(), t, Math.min(0.045F, 0.75F / Math.max(1, title.size())), a);
        float sa = in(t, 0.9F, 0.5F);
        for (int i = 0; i < subLines.size(); i++) {
            text(g, f, subLines.get(i), cx, subY + i * 12 + 3F * (1F - sa), SUB_SCALE, Ui.alpha(tone.sub(), sa * a));
        }
        float na = in(t, 1.3F, 0.5F);
        if (!note.isEmpty()) {
            text(g, f, Component.literal(note).getVisualOrderText(), cx, noteY, Math.min(NOTE_SCALE, maxWidth / Math.max(1, f.width(note))), Ui.alpha(0xFFD8D0DC, na * a * 0.9F));
        }
    }

    /** Titre de plan, aligne a gauche en bas de l'ecran (cinematiques) : filet unique sous le nom. */
    public void drawLeft(GuiGraphicsExtractor g, float x, int y, float maxWidth, float seconds, float a) {
        if (a <= 0.02F || seconds < 0F) return;
        float t = seconds * pace;
        float s = fitted(maxWidth);
        int ly = y + Math.round(9F * s) + 3;
        int len = Math.round(Math.min(maxWidth, width(title) * s + 26F) * in(t, 0.15F, 0.9F));
        int x0 = Math.round(x);
        g.fill(x0, ly, x0 + len, ly + 1, Ui.alpha(tone.accent(), a));
        g.fill(x0, ly + 1, x0 + len / 2, ly + 2, Ui.alpha(tone.accent(), a * 0.35F));
        if (len > 6) {
            Ui.diamond(g, x0, ly, 3, Ui.alpha(tone.title(), a));
            Ui.diamond(g, x0 + len, ly, 3, Ui.alpha(tone.title(), a));
        }
        line(g, title, x + 6F, y, s, tone.title(), t, Math.min(0.045F, 0.75F / Math.max(1, title.size())), a);
        float sa = in(t, 0.9F, 0.5F);
        if (sa * a > 0.02F) Ui.scaledText(g, sub.getString(), x + 6F, ly + 7 + 3F * (1F - sa), SUB_SCALE, Ui.alpha(tone.sub(), sa * a), false);
    }

    private void band(GuiGraphicsExtractor g, float cx, int cy, int up, int down, int fade, float a) {
        if (bandHalf >= 0F) {
            softBand(g, cx, cy - up, cy + down, fade, bandHalf, a);
            return;
        }
        int w = g.guiWidth(), c = Ui.alpha(BAND, a);
        g.fillGradient(0, cy - up - fade, w, cy - up, 0, c);
        g.fill(0, cy - up, w, cy + down, c);
        g.fillGradient(0, cy + down, w, cy + down + fade, c, 0);
    }

    /** Bande sombre de {@code y0} a {@code y1}, estompee sur {@code fade} pixels en haut et en bas, et sur les cotes. */
    public static void softBand(GuiGraphicsExtractor g, float cx, int y0, int y1, int fade, float half, float a) {
        int steps = 14;
        int x0 = Math.round(cx - half), x1 = Math.round(cx + half), edge = Math.round(half * 0.4F);
        column(g, x0 + edge, x1 - edge, y0, y1, fade, a);
        for (int i = 0; i < steps; i++) {
            int o0 = edge * i / steps, o1 = edge * (i + 1) / steps;
            float k = (i + 0.5F) / steps;
            k = k * k * (3F - 2F * k);
            column(g, x0 + o0, x0 + o1, y0, y1, fade, a * k);
            column(g, x1 - o1, x1 - o0, y0, y1, fade, a * k);
        }
    }

    private static void column(GuiGraphicsExtractor g, int x0, int x1, int y0, int y1, int fade, float a) {
        int c = Ui.alpha(BAND, a);
        g.fillGradient(x0, y0 - fade, x1, y0, 0, c);
        g.fill(x0, y0, x1, y1, c);
        g.fillGradient(x0, y1, x1, y1 + fade, c, 0);
    }

    private void rules(GuiGraphicsExtractor g, int cx, int ly1, int ly2, int half, float a) {
        rule(g, cx, ly1, half, tone, 3, a);
        rule(g, cx, ly2, half, tone, 3, a);
        if (half <= 6) return;
        g.fill(cx - half / 2, ly1 - 1, cx + half / 2, ly1, Ui.alpha(tone.accent(), a * 0.35F));
        g.fill(cx - half / 2, ly2 + 1, cx + half / 2, ly2 + 2, Ui.alpha(tone.accent(), a * 0.35F));
        Ui.diamond(g, cx, ly1, 4, Ui.alpha(tone.title(), a));
        Ui.diamond(g, cx, ly2 + 1, 2, Ui.alpha(tone.title(), a));
    }

    /** Filet horizontal centre, un losange a chaque bout. */
    public static void rule(GuiGraphicsExtractor g, int cx, int y, int half, Tone tone, int diamond, float a) {
        if (half <= 0) return;
        g.fill(cx - half, y, cx + half, y + 1, Ui.alpha(tone.accent(), a));
        if (half <= 6) return;
        Ui.diamond(g, cx - half, y, diamond, Ui.alpha(tone.title(), a));
        Ui.diamond(g, cx + half, y, diamond, Ui.alpha(tone.title(), a));
    }

    /** Lettres espacees ; {@code step} secondes entre deux lettres (0 : toutes ensemble). */
    private static void line(GuiGraphicsExtractor g, List<Letter> letters, float x, float y, float scale, int color, float t, float step, float a) {
        Font f = Minecraft.getInstance().font;
        for (int i = 0; i < letters.size(); i++) {
            Letter l = letters.get(i);
            float start = t - 0.25F - i * step;
            float e = Ease.OUT_CUBIC.apply(Mth.clamp(start / 0.35F, 0F, 1F));
            if (e * a > 0.02F) {
                int col = Ui.mix(0xFFFFFFFF, l.color() == 0 ? color : l.color(), Mth.clamp(start / 0.8F, 0F, 1F));
                g.pose().pushMatrix();
                g.pose().translate(x, y - 5F * (1F - e));
                g.pose().scale(scale, scale);
                g.text(f, l.text(), 0, 0, Ui.alpha(col, e * a), true);
                g.pose().popMatrix();
            }
            x += (l.width() + SPACING) * scale;
        }
    }

    private static void text(GuiGraphicsExtractor g, Font f, FormattedCharSequence s, float cx, float y, float scale, int color) {
        if ((color >>> 24) < 5) return;
        g.pose().pushMatrix();
        g.pose().translate(cx, y);
        g.pose().scale(scale, scale);
        g.text(f, s, -f.width(s) / 2, 0, color, true);
        g.pose().popMatrix();
    }
}
