package com.mmorpg.client.ui;

import com.mmorpg.client.cinematic.Ease;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.Holder;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;

import java.util.List;

/**
 * Animations de la Forge Arcanique, entierement procedurales (aucune texture) :
 * <ul>
 * <li>{@link Intro} : ouverture, mur de pierre, hublot de feu entoure de runes qui s'allument une a une,
 * trait de lumiere horizontal puis eclair blanc qui devoile l'interface ;</li>
 * <li>{@link Craft} : fabrication, le panneau s'assombrit, cercle de runes autour du losange de l'objet,
 * la lave monte, les materiaux tournent et plongent au centre, le losange chauffe, eclairs et colonne de lumiere,
 * explosion blanche puis revelation (rayons dores, « OBJET FORGÉ », bouton Récupérer).</li>
 * </ul>
 */
public final class ForgeCinematic {
    private ForgeCinematic() {
    }

    // ------------------------------------------------------------------ runes pixel 5x5 (dessins originaux)
    private static final String[][] RUNES = {
            {"..#..", "..#..", "#####", "..#..", "..#.."},
            {"#...#", "##.##", "#.#.#", "#...#", "#...#"},
            {"###..", "#..#.", "###..", "#.#..", "#..#."},
            {".###.", "#...#", "..#..", "#...#", ".###."},
            {"#....", "##...", "#.#..", "#..#.", "#####"},
            {"..#..", ".#.#.", "#...#", ".#.#.", "..#.."},
            {"#.#.#", ".###.", "..#..", ".###.", "#.#.#"},
            {"#####", "#....", "####.", "#....", "#...."},
            {"#...#", ".#.#.", "..#..", ".#.#.", "#...#"},
            {"..##.", "..#..", "###..", "..#..", ".##.."},
            {"#.#..", "#.#..", "###..", "..#..", "..###"},
            {".#.#.", "#####", ".#.#.", "#####", ".#.#."},
    };

    static float hash(int i) {
        int h = i * 0x27d4eb2d;
        h ^= h >>> 15;
        h *= 0x2c1b3c6d;
        h ^= h >>> 12;
        return (h & 0xFFFFFF) / (float) 0x1000000;
    }

    static int argb(int rgb, float a) {
        return (Mth.clamp(Math.round(a * 255), 0, 255) << 24) | (rgb & 0xFFFFFF);
    }

    /** Rectangle a coordonnees flottantes (le GUI ne connait que des entiers). */
    static void rect(GuiGraphicsExtractor g, float x, float y, float w, float h, int color) {
        if (w <= 0 || h <= 0 || (color >>> 24) == 0) return;
        g.pose().pushMatrix();
        g.pose().translate(x, y);
        g.pose().scale(w, h);
        g.fill(0, 0, 1, 1, color);
        g.pose().popMatrix();
    }

    static void line(GuiGraphicsExtractor g, float x1, float y1, float x2, float y2, float thick, int color) {
        float dx = x2 - x1, dy = y2 - y1, len = (float) Math.sqrt(dx * dx + dy * dy);
        if (len < .01f || (color >>> 24) == 0) return;
        g.pose().pushMatrix();
        g.pose().translate(x1, y1);
        g.pose().rotate((float) Math.atan2(dy, dx));
        g.pose().translate(0, -thick / 2);
        g.pose().scale(len, thick);
        g.fill(0, 0, 1, 1, color);
        g.pose().popMatrix();
    }

    /** Losange plein de demi-diagonale {@code half}. */
    static void diamond(GuiGraphicsExtractor g, float cx, float cy, float half, int color) {
        if (half <= 0) return;
        float side = half * 1.41421356f;
        g.pose().pushMatrix();
        g.pose().translate(cx, cy);
        g.pose().rotate((float) (Math.PI / 4));
        g.pose().translate(-side / 2, -side / 2);
        g.pose().scale(side, side);
        g.fill(0, 0, 1, 1, color);
        g.pose().popMatrix();
    }

    static void rune(GuiGraphicsExtractor g, int idx, float cx, float cy, float px, int color) {
        String[] r = RUNES[Math.floorMod(idx, RUNES.length)];
        float x0 = cx - 2.5f * px, y0 = cy - 2.5f * px;
        for (int y = 0; y < 5; y++) for (int x = 0; x < 5; x++) {
            if (r[y].charAt(x) == '#') rect(g, x0 + x * px, y0 + y * px, px, px, color);
        }
    }

    static void dottedRing(GuiGraphicsExtractor g, float cx, float cy, float r, int dots, float size, float rot, int color) {
        for (int i = 0; i < dots; i++) {
            double a = rot + Math.PI * 2 * i / dots;
            rect(g, (float) (cx + Math.cos(a) * r) - size / 2, (float) (cy + Math.sin(a) * r) - size / 2, size, size, color);
        }
    }

    static void ring(GuiGraphicsExtractor g, float cx, float cy, float r, float thick, int color) {
        int seg = Math.max(24, Math.round(r * 0.9f));
        for (int i = 0; i < seg; i++) {
            double a0 = Math.PI * 2 * i / seg, a1 = Math.PI * 2 * (i + 1) / seg;
            line(g, (float) (cx + Math.cos(a0) * r), (float) (cy + Math.sin(a0) * r),
                    (float) (cx + Math.cos(a1) * r), (float) (cy + Math.sin(a1) * r), thick, color);
        }
    }

    static void bigItem(GuiGraphicsExtractor g, ItemStack s, float cx, float cy, float scale) {
        if (s.isEmpty() || scale <= 0) return;
        g.pose().pushMatrix();
        g.pose().translate(cx - 8 * scale, cy - 8 * scale);
        g.pose().scale(scale, scale);
        g.item(s, 0, 0);
        g.pose().popMatrix();
    }

    static void sound(Object event, float pitch, float volume) {
        var sm = Minecraft.getInstance().getSoundManager();
        if (event instanceof SoundEvent e) sm.play(SimpleSoundInstance.forUI(e, pitch, volume));
        else if (event instanceof Holder<?> h && h.value() instanceof SoundEvent e) sm.play(SimpleSoundInstance.forUI(e, pitch, volume));
    }

    /** Lave ondulante sur le bas de la zone, avec braises montantes. Renvoie le haut moyen de la lave. */
    static float lava(GuiGraphicsExtractor g, float x, float y, float w, float h, float level, float t) {
        if (level <= .5f) return y + h;
        float base = y + h - level;
        for (int i = 0; i < w; i += 2) {
            float wave = Mth.sin(i * .11f + t * .16f) * 2.6f + Mth.sin(i * .043f - t * .09f) * 2.2f;
            float top = base + wave;
            g.fillGradient(Math.round(x + i), Math.round(top), Math.round(x + Math.min(w, i + 2)), Math.round(y + h), 0xFFFF8A26, 0xFF9E2208);
            rect(g, x + i, top, Math.min(2, w - i), 1.2f, 0xFFFFD45A);
        }
        // bulles
        for (int b = 0; b < 6; b++) {
            float period = 30 + hash(b * 17) * 30, ph = ((t + hash(b * 5) * period) % period) / period;
            float bx = x + 10 + hash(b * 31) * (w - 20), r = 1.5f + 3 * Mth.sin(ph * Mth.PI);
            float by = base + 3 + Mth.sin(bx * .11f + t * .16f) * 2.6f;
            rect(g, bx - r, by - r * .6f, r * 2, r * .9f, 0xFFFFC040);
            rect(g, bx - r + 1, by - r * .6f, r * 2 - 2, 1, 0xFFFFF0A0);
        }
        // braises
        for (int i = 0; i < 46; i++) {
            float period = 34 + hash(i * 7 + 3) * 40;
            float p = ((t + hash(i * 13) * period) % period) / period;
            float ex = x + 4 + hash(i * 29 + 1) * (w - 8) + Mth.sin(t * .08f + i) * 5;
            float ey = base - p * h * .75f;
            float s = hash(i * 3) < .3f ? 2 : 1;
            rect(g, ex, ey, s, s, argb(hash(i) < .5f ? 0xFFB040 : 0xFF6A20, (1 - p) * .9f));
        }
        return base;
    }

    // ================================================================== ouverture

    /** Ouverture de la forge : hublot de feu, runes, trait de lumiere puis eclair. */
    public static final class Intro {
        public static final int LENGTH = 46;
        private static final int RUNE_COUNT = 10, BEAM = 26, FLASH = LENGTH - 9;
        public int ticks;

        public boolean done() {
            return ticks >= LENGTH;
        }

        public void tick() {
            ticks++;
            if (ticks == 1) sound(SoundEvents.FIRECHARGE_USE, .7f, .6f);
            for (int i = 0; i < RUNE_COUNT; i++) if (ticks == litAt(i)) sound(SoundEvents.AMETHYST_BLOCK_CHIME, .8f + i * .07f, .5f);
            if (ticks == BEAM) sound(SoundEvents.BEACON_ACTIVATE, 1.4f, .5f);
            if (ticks == FLASH) sound(SoundEvents.FIRECHARGE_USE, 1.3f, .5f);
        }

        private static int litAt(int i) {
            return 3 + Math.round(i * 2.2f);
        }

        public void render(GuiGraphicsExtractor g, Font font, int w, int h, float partial) {
            float t = ticks + partial;
            if (t < FLASH) scene(g, font, w, h, t);
            float f = 1 - Mth.clamp((t - FLASH) / (LENGTH - FLASH), 0, 1);
            if (t >= FLASH) rect(g, 0, 0, w, h, argb(0xFFF6DC, f * f));
        }

        private void scene(GuiGraphicsExtractor g, Font font, int w, int h, float t) {
            g.fill(0, 0, w, h, 0xFF15121E);
            // mur de pierre
            int bh = Math.max(10, h / 11), bw = bh * 2;
            for (int row = 0, y = 0; y < h; row++, y += bh) {
                int off = row % 2 == 0 ? 0 : bw / 2;
                for (int x = -off, col = 0; x < w; x += bw, col++) {
                    float k = hash(row * 131 + col * 7);
                    int c = Ui.mix(0xFF2C2838, 0xFF3A3548, k);
                    g.fill(x + 1, y + 1, x + bw - 1, y + bh - 1, c);
                    g.fill(x + 1, y + 1, x + bw - 1, y + 2, Ui.lighter(c, .12f));
                    g.fill(x + 1, y + bh - 2, x + bw - 1, y + bh - 1, Ui.darker(c, .7f));
                }
            }
            float cx = w / 2f, cy = h / 2f, rp = h * .19f;
            float lit = 0;
            for (int i = 0; i < RUNE_COUNT; i++) if (t >= litAt(i)) lit++;
            float fire = .35f + .65f * lit / RUNE_COUNT;
            // poutre horizontale de pierre
            rect(g, 0, cy - bh * .45f, w, bh * .9f, 0xFF242030);
            rect(g, 0, cy - bh * .45f, w, 1, 0xFF4A4458);
            rect(g, 0, cy + bh * .45f - 1, w, 1, 0xFF0E0C14);
            // lueur du feu sur le mur
            for (int k = 6; k >= 1; k--) {
                float r = rp * (1.4f + k * .32f);
                diskGlow(g, cx, cy, r, argb(0xFF7A20, .035f * fire));
            }
            // cadre de pierre du hublot
            disk(g, cx, cy, rp * 1.5f, 0xFF3E384C);
            disk(g, cx, cy, rp * 1.42f, 0xFF4E4760);
            disk(g, cx, cy, rp * 1.04f, 0xFF231E2C);
            // feu (balayage vertical)
            for (float dx = -rp; dx < rp; dx += 2) {
                float half = (float) Math.sqrt(Math.max(0, rp * rp - (dx + 1) * (dx + 1)));
                float top = cy - half, bottom = cy + half;
                g.fillGradient(Math.round(cx + dx), Math.round(top), Math.round(cx + dx + 2), Math.round(bottom), 0xFF8E1E0A, 0xFFE0541A);
                float flame = rp * fire * (.9f + .35f * Mth.sin(dx * .45f + t * .55f) + .2f * Mth.sin(dx * .17f - t * .31f));
                float ft = Math.max(top, bottom - flame);
                g.fillGradient(Math.round(cx + dx), Math.round(ft), Math.round(cx + dx + 2), Math.round(bottom), 0xFFFF9A2A, 0xFFFFE070);
            }
            // barreaux
            for (int b = -2; b <= 2; b++) {
                float bx = cx + b * rp * .38f;
                float half = (float) Math.sqrt(Math.max(0, rp * rp - (bx - cx) * (bx - cx)));
                rect(g, bx - rp * .045f, cy - half, rp * .09f, half * 2, 0xFF2A2232);
                rect(g, bx - rp * .045f, cy - half, 1, half * 2, 0xFF4A4058);
            }
            ring(g, cx, cy, rp * 1.04f, 2, 0xFF6A6280);
            // runes autour
            float px = Math.max(1, rp * .055f);
            for (int i = 0; i < RUNE_COUNT; i++) {
                double a = -Math.PI / 2 + Math.PI * 2 * i / RUNE_COUNT + t * .006f;
                float rx = (float) (cx + Math.cos(a) * rp * 1.23f), ry = (float) (cy + Math.sin(a) * rp * 1.23f);
                float on = Mth.clamp((t - litAt(i)) / 4f, 0, 1);
                if (on > 0) rune(g, i, rx + px * .5f, ry + px * .5f, px * 1.25f, argb(0xFF8020, .45f * on));
                rune(g, i, rx, ry, px, Ui.mix(0xFF231E2C, 0xFFFFC24A, on));
            }
            // trait de lumiere horizontal + etincelles
            if (t >= BEAM) {
                float p = Ease.OUT_CUBIC.apply((t - BEAM) / 7f), half = w * .55f * p;
                rect(g, cx - half, cy - 4, half * 2, 8, argb(0xFFB040, .25f));
                rect(g, cx - half, cy - 2, half * 2, 4, argb(0xFFD070, .6f));
                rect(g, cx - half, cy - .75f, half * 2, 1.5f, 0xFFFFFAE0);
                for (int s = 0; s < 70; s++) {
                    float sx = cx + (hash(s * 11) * 2 - 1) * half;
                    float sy = cy + (hash(s * 23 + (int) t) * 2 - 1) * (4 + 10 * hash(s));
                    rect(g, sx, sy, 1.5f, 1.5f, argb(hash(s * 3) < .5f ? 0xFFE080 : 0xFF9030, .9f));
                }
            }
            // vignette
            g.fillGradient(0, 0, w, h / 4, 0xA0000000, 0x00000000);
            g.fillGradient(0, h - h / 4, w, h, 0x00000000, 0xA0000000);
            String hint = "Clique pour passer";
            g.text(font, hint, w - font.width(hint) - 8, h - 14, argb(0xB9ABCF, .7f), false);
        }

        private static void disk(GuiGraphicsExtractor g, float cx, float cy, float r, int color) {
            for (float dy = -r; dy < r; dy += 1) {
                float half = (float) Math.sqrt(Math.max(0, r * r - (dy + .5f) * (dy + .5f)));
                rect(g, cx - half, cy + dy, half * 2, 1, color);
            }
        }

        private static void diskGlow(GuiGraphicsExtractor g, float cx, float cy, float r, int color) {
            for (float dy = -r; dy < r; dy += 2) {
                float half = (float) Math.sqrt(Math.max(0, r * r - (dy + 1) * (dy + 1)));
                rect(g, cx - half, cy + dy, half * 2, 2, color);
            }
        }
    }

    // ================================================================== fabrication

    /** Sequence de fabrication. Le serveur recoit la commande a l'explosion ({@link #FLASH}). */
    public static final class Craft {
        public static final int FLASH = 54;
        private static final int RUNE_COUNT = 10, BUTTON = FLASH + 14;
        private final ItemStack result;
        private final List<ItemStack> ingredients;
        private final int rarity;
        private final String title;
        private com.mmorpg.client.hud.TitleCard card;
        public int ticks;

        public Craft(ItemStack result, List<ItemStack> ingredients, int rarityColor, boolean several) {
            this.result = result;
            this.ingredients = ingredients;
            this.rarity = rarityColor;
            this.title = several ? "OBJETS FORGÉS" : "OBJET FORGÉ";
        }

        public boolean revealed() {
            return ticks >= FLASH;
        }

        public void skip() {
            if (ticks < FLASH) ticks = FLASH;
        }

        private static int litAt(int i) {
            return 6 + Math.round(i * 2.4f);
        }

        public void tick() {
            ticks++;
            if (ticks == 1) sound(SoundEvents.FIRECHARGE_USE, .8f, .6f);
            if (ticks == 6) sound(SoundEvents.LAVA_AMBIENT, 1f, .6f);
            for (int i = 0; i < RUNE_COUNT; i++) if (ticks == litAt(i)) sound(SoundEvents.AMETHYST_BLOCK_CHIME, .7f + i * .08f, .45f);
            if (ticks == 34) sound(SoundEvents.BLAZE_SHOOT, 1.2f, .45f);
            if (ticks == 42) sound(SoundEvents.BEACON_POWER_SELECT, 1.5f, .5f);
            if (ticks == FLASH) {
                sound(SoundEvents.ANVIL_USE, .9f, .7f);
                sound(SoundEvents.FIRECHARGE_USE, 1.2f, .7f);
            }
            if (ticks == FLASH + 5) sound(SoundEvents.PLAYER_LEVELUP, 1.1f, .6f);
        }

        /** Dessine la sequence dans le panneau ; renvoie le rectangle du bouton Récupérer (ou null). */
        public int[] render(GuiGraphicsExtractor g, Font font, int x, int y, int w, int h, float partial, int mx, int my) {
            float t = ticks + partial;
            float cx = x + w / 2f, cy = y + h * .45f;
            float d = Math.min(w, h) * .14f, r = d * 1.85f;
            // fond sombre
            Ui.rounded(g, x, y, w, h, 6, argb(0x0B0814, .95f * Ease.OUT_CUBIC.apply(t / 10f)));
            float lavaLevel = h * .2f * Ease.OUT_CUBIC.apply((t - 4) / 26f);
            g.fillGradient(x, Math.round(y + h * .35f), x + w, y + h, 0x00FF6A20, argb(0xFF6A20, .22f * lavaLevel / (h * .2f + 1)));
            g.enableScissor(x + 1, y + 1, x + w - 1, y + h - 1);
            // tremblement juste avant l'explosion
            float shake = t >= 44 && t < FLASH ? (t - 44) / (FLASH - 44) * 2.2f : 0;
            float ox = shake * (hash(ticks * 7) * 2 - 1), oy = shake * (hash(ticks * 13) * 2 - 1);
            g.pose().pushMatrix();
            g.pose().translate(ox, oy);
            if (t >= FLASH) rays(g, cx, cy, d, Math.max(w, h), t);
            float lavaTop = lava(g, x, y, w, h, lavaLevel, t);
            if (t < FLASH) charge(g, cx, cy, d, r, lavaTop, t);
            else reveal(g, font, cx, cy, d, t, x, y, w);
            g.pose().popMatrix();
            // explosion : eclair blanc, onde de choc et gerbe d'etincelles
            if (t >= FLASH && t < FLASH + 30) {
                float e = t - FLASH;
                float wave = r * (1 + e * .38f);
                ring(g, cx, cy, wave, 2.5f, argb(0xFFE6A0, Mth.clamp(1 - e / 18f, 0, 1)));
                ring(g, cx, cy, wave * .8f, 1.2f, argb(0xFFFFFF, Mth.clamp(.7f - e / 18f, 0, 1)));
                for (int i = 0; i < 60; i++) {
                    double a = hash(i * 19) * Math.PI * 2;
                    float dist = (2 + hash(i * 41) * 5) * 16 * Ease.OUT_CUBIC.apply(e / 22f);
                    float s = hash(i * 7) < .35f ? 2.5f : 1.5f;
                    int col = hash(i * 3) < .4f ? 0xFFF2B0 : hash(i * 3) < .8f ? 0xFF9A30 : 0xFFFFFF;
                    rect(g, (float) (cx + Math.cos(a) * dist), (float) (cy + Math.sin(a) * dist), s, s, argb(col, Mth.clamp(1 - e / 26f, 0, 1)));
                }
                float f = Mth.clamp(1 - e / 12f, 0, 1);
                rect(g, x, y, w, h, argb(0xFFF8E8, f * f * .95f));
            }
            g.disableScissor();
            if (t >= BUTTON) {
                int bw = 130, bh = 20, bx = Math.round(cx - bw / 2f), by = y + h - 34;
                Ui.button(g, bx, by, bw, bh, "Récupérer", true, mx, my, 0xFFE07A2A);
                return new int[]{bx, by, bw, bh};
            }
            return null;
        }

        private void charge(GuiGraphicsExtractor g, float cx, float cy, float d, float r, float lavaTop, float t) {
            float appear = Ease.OUT_CUBIC.apply(t / 14f);
            float rr = r * (.7f + .3f * appear);
            float heat = Mth.clamp((t - 26) / 26f, 0, 1);
            // colonne de lumiere depuis la lave
            if (t >= 36) {
                float pw = d * .55f * Ease.OUT_CUBIC.apply((t - 36) / 10f) * (1 + .15f * Mth.sin(t * 1.3f));
                g.fillGradient(Math.round(cx - pw / 2), Math.round(cy), Math.round(cx + pw / 2), Math.round(lavaTop + 4), 0x30FFE0A0, 0xE0FFB040);
                g.fillGradient(Math.round(cx - pw / 5), Math.round(cy), Math.round(cx + pw / 5), Math.round(lavaTop + 4), 0x60FFFFFF, 0xF0FFF0C0);
            }
            // cercle runique : anneau de points, anneau fin, runes, anneau interieur
            int ringCol = argb(0xFF8A30, appear * .85f);
            dottedRing(g, cx, cy, rr + 7, 84, 1.5f, t * .012f, ringCol);
            ring(g, cx, cy, rr - 8, 1, argb(0xFF7020, appear * .6f));
            dottedRing(g, cx, cy, rr - 14, 48, 1, -t * .02f, argb(0xFFB050, appear * .5f));
            float px = Math.max(1, d * .085f);
            for (int i = 0; i < RUNE_COUNT; i++) {
                double a = -Math.PI / 2 + Math.PI * 2 * i / RUNE_COUNT - t * .01f;
                float rx = (float) (cx + Math.cos(a) * rr), ry = (float) (cy + Math.sin(a) * rr);
                float on = Mth.clamp((t - litAt(i)) / 4f, 0, 1);
                if (on > 0) rune(g, i + 3, rx + px * .5f, ry + px * .5f, px * 1.3f, argb(0xFF6010, .5f * on * appear));
                rune(g, i + 3, rx, ry, px, argb(Ui.mix(0xFF6A2A10, 0xFFFFD070, on), appear));
            }
            // halo du losange qui chauffe
            for (int k = 5; k >= 1; k--) diamond(g, cx, cy, d * (1 + k * .16f * heat), argb(0xFF7A20, .10f * heat));
            float half = d * (.6f + .4f * appear);
            int border = Ui.mix(rarity | 0xFF000000, 0xFFFFC040, Mth.clamp(t / 20f, 0, 1));
            diamond(g, cx, cy, half + 2.5f, border);
            int fill = heat < .7f ? Ui.mix(0xFF1A1426, 0xFFD8561A, heat / .7f) : Ui.mix(0xFFD8561A, 0xFFFFE6A0, (heat - .7f) / .3f);
            diamond(g, cx, cy, half, fill);
            diamond(g, cx, cy, half * .82f, argb(0x000000, .18f));
            bigItem(g, result, cx, cy, Math.max(1, half * 1.05f / 16f));
            // materiaux : tournent puis plongent dans le losange
            int n = Math.max(1, ingredients.size());
            for (int i = 0; i < ingredients.size(); i++) {
                float pop = Ease.OUT_CUBIC.apply((t - 2 - i * 1.5f) / 6f);
                float p = Mth.clamp((t - 12 - i * 2.5f) / 22f, 0, 1);
                if (p >= 1 || pop <= 0) continue;
                float e = Ease.IN_OUT_CUBIC.apply(p);
                double a = -Math.PI / 2 + Math.PI * 2 * i / n + e * 2.4;
                float dist = r * 1.4f * (1 - e);
                float ix = (float) (cx + Math.cos(a) * dist), iy = (float) (cy + Math.sin(a) * dist);
                for (int k = 1; k <= 4 && p > 0; k++) {
                    float pe = Ease.IN_OUT_CUBIC.apply(Math.max(0, p - k * .03f));
                    double ta = -Math.PI / 2 + Math.PI * 2 * i / n + pe * 2.4;
                    float td = r * 1.4f * (1 - pe);
                    rect(g, (float) (cx + Math.cos(ta) * td) - 1, (float) (cy + Math.sin(ta) * td) - 1, 2, 2, argb(0xFFA040, .6f - k * .12f));
                }
                diamond(g, ix, iy, 11 * pop, argb(0x1A1426, .85f));
                bigItem(g, ingredients.get(i), ix, iy, 1.1f * pop * (1 - p * .6f));
            }
            // eclairs entre le losange et le cercle
            if (t >= 34) {
                int seed = (int) (t / 2);
                for (int b = 0; b < 3; b++) {
                    double a = hash(seed * 7 + b * 101) * Math.PI * 2;
                    float px0 = (float) (cx + Math.cos(a) * half * .9f), py0 = (float) (cy + Math.sin(a) * half * .9f);
                    for (int s = 1; s <= 6; s++) {
                        float k = s / 6f, dist = half * .9f + (rr - half * .9f) * k;
                        float jit = s == 6 ? 0 : (hash(seed * 31 + b * 17 + s) * 2 - 1) * 7;
                        float nx = (float) (cx + Math.cos(a) * dist - Math.sin(a) * jit), ny = (float) (cy + Math.sin(a) * dist + Math.cos(a) * jit);
                        line(g, px0, py0, nx, ny, 3, 0x60FFA040);
                        line(g, px0, py0, nx, ny, 1.2f, 0xFFFFF4D0);
                        px0 = nx;
                        py0 = ny;
                    }
                }
            }
        }

        private void rays(GuiGraphicsExtractor g, float cx, float cy, float d, float size, float t) {
            float a = Ease.OUT_CUBIC.apply((t - FLASH) / 10f);
            float len = size * .75f;
            int rays = 18;
            for (int i = 0; i < rays; i++) {
                g.pose().pushMatrix();
                g.pose().translate(cx, cy);
                g.pose().rotate((float) (Math.PI * 2 * i / rays) + (t - FLASH) * .006f);
                boolean wide = i % 2 == 0;
                int segs = 8;
                for (int s = 0; s < segs; s++) {
                    float r0 = d * .5f + len * s / segs, r1 = d * .5f + len * (s + 1) / segs;
                    float hw = (wide ? 2.5f : 1.2f) + (wide ? 5.5f : 2.2f) * (s + .5f) / segs;
                    float al = (wide ? .55f : .35f) * (1 - s / (float) segs) * a;
                    rect(g, r0, -hw, r1 - r0, hw * 2, argb(0xF0C060, al));
                }
                g.pose().popMatrix();
            }
            for (int k = 4; k >= 1; k--) diamond(g, cx, cy, d * (1 + k * .22f), argb(0xFFD070, .06f * a));
        }

        private void reveal(GuiGraphicsExtractor g, Font font, float cx, float cy, float d, float t, int x, int y, int w) {
            float e = t - FLASH;
            float pop = 1 + .25f * (1 - Ease.OUT_CUBIC.apply(e / 8f));
            float half = d * pop;
            diamond(g, cx, cy, half + 3, 0xFFFFC94A);
            diamond(g, cx, cy, half + 1, 0xFF6A4A18);
            diamond(g, cx, cy, half, 0xFF16121C);
            diamond(g, cx, cy, half * .86f, 0xFF201A2A);
            bigItem(g, result, cx, cy, Math.max(1, half * 1.15f / 16f));
            // etoiles scintillantes
            for (int i = 0; i < 12; i++) {
                double a = hash(i * 53) * Math.PI * 2;
                float dist = d * (1.5f + hash(i * 71) * 2.2f);
                float sx = (float) (cx + Math.cos(a) * dist), sy = (float) (cy + Math.sin(a) * dist * .7f);
                float tw = Math.max(0, Mth.sin(t * .18f + i * 1.9f)) * Mth.clamp(e / 10f, 0, 1);
                float s = 1 + 3 * tw;
                rect(g, sx - s, sy - .5f, s * 2 + 1, 1, argb(0xFFF4D0, tw));
                rect(g, sx, sy - s - .5f, 1, s * 2 + 1, argb(0xFFF4D0, tw));
            }
            float ta = Mth.clamp((e - 3) / 6f, 0, 1);
            if (ta > 0) {
                if (card == null) card = com.mmorpg.client.hud.TitleCard.of("", title, "", "", com.mmorpg.client.hud.TitleCard.Tone.of(0xFFB83A), 2f).pace(2f).band(w * .45f);
                card.draw(g, cx, y + 24, w * .84f, (e - 3) / 20f, 1f);
                String name = result.getHoverName().getString() + (result.getCount() > 1 ? " ×" + result.getCount() : "");
                Ui.scaledText(g, font.plainSubstrByWidth(name, Math.round(w / 1.3f) - 20), cx, cy + half + 12, 1.3f, argb(rarity, ta), true);
            }
        }
    }
}
