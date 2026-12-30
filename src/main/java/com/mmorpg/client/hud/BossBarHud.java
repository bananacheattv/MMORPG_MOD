package com.mmorpg.client.hud;

import com.mmorpg.client.cinematic.Ease;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.entity.RpgMob;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.rpg.MobData;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import org.jspecify.annotations.Nullable;

import java.util.Locale;
import java.util.UUID;

/**
 * Barre de vie des boss, entierement dessinee pour chaque boss (habillage {@link BossBarStyles}) : cadre peint avec le portrait,
 * nom et epithete, barre texturee qui se remplit a l'apparition, trainee claire de la vie perdue, eclat a chaque coup,
 * reflet qui balaie la barre, marques de phase (75 / 50 / 25 %) qui s'eteignent une a une, secousse et eclair aux changements
 * de phase, protection (boss invulnerable) en voile scintillant, lueur rouge quand la vie est basse, pastille « ENRAGÉ », et
 * sous le cadre l'annonce de l'attaque en cours (nom et jauge jusqu'a l'impact).
 */
public final class BossBarHud {
    /** Taille de l'element (cadre 300 x 58, annonce d'attaque en dessous). */
    public static final int W = 300, H = 76;
    static final int FRAME_H = 58, TEX_W = 600, TEX_H = 116, FILL_TEX_W = 468, FILL_TEX_H = 26;
    static final int BX = 60, BY = 19, BW = 230, BH = 13;
    private static final float[] MARKS = {0.75F, 0.5F, 0.25F};

    private static @Nullable UUID current;
    private static long introNanos, hitNanos, phaseNanos, castEndNanos;
    private static float ghost = 1F, shown = 1F, lastFrac = 1F;
    private static long ghostHold;
    private static int lastPhase = 1;
    private static String castLabel = "";
    private static String hint = "";
    private static float castFrom;

    private BossBarHud() {
    }

    private static float secs(long from) {
        return (com.mmorpg.client.ShowClock.nanos() - from) / 1.0E9F;
    }

    /** Nom affiche du boss et son epithete (« Geodrax, le Coeur de la Geode » -> « Geodrax » / « le Coeur de la Geode »). */
    public static String[] splitName(String full) {
        int i = full.indexOf(", ");
        return i < 0 ? new String[]{full, ""} : new String[]{full.substring(0, i), full.substring(i + 2)};
    }

    public static void render(GuiGraphicsExtractor g, LivingEntity boss, MobData md, String fullName) {
        String key = boss instanceof RpgMob rm ? rm.mobKey() : "";
        float frac = md.hpFraction();
        long now = com.mmorpg.client.ShowClock.nanos();
        if (!boss.getUUID().equals(current)) {
            current = boss.getUUID();
            introNanos = now;
            ghost = shown = lastFrac = frac;
            lastPhase = Math.max(1, md.phase);
            castLabel = "";
            castEndNanos = 0;
        }
        // trainee : la vie perdue reste visible un instant, puis s'efface
        if (frac < lastFrac - 0.0005F) {
            hitNanos = now;
            ghostHold = now + 450_000_000L;
        } else if (frac > lastFrac) {
            ghost = Math.max(ghost, frac);
        }
        lastFrac = frac;
        if (now > ghostHold) ghost = Math.max(frac, ghost - 0.012F);
        shown = Mth.lerp(0.35F, shown, frac);
        int phase = Math.max(1, md.phase);
        if (phase > lastPhase) {
            phaseNanos = now;
            lastPhase = phase;
        }
        boolean shield = false, enraged = false;
        hint = boss instanceof RpgBoss hb ? hb.barHint() : "";
        if (boss instanceof RpgBoss rb) {
            shield = rb.barShielded();
            enraged = rb.barEnraged();
            int ci = rb.clientCastIndex;
            if (ci >= 0 && ci < rb.moves().size() && boss.tickCount - rb.clientCastStart <= rb.castTicks(ci)) {
                String label = rb.moveLabel(rb.moves().get(ci).id());
                if (label != null) {
                    castLabel = label;
                    castFrom = Mth.clamp((boss.tickCount - rb.clientCastStart) / (float) rb.castTicks(ci), 0F, 1F);
                    castEndNanos = now + 350_000_000L;
                }
            }
        }
        String[] name = splitName(fullName);
        draw(g, BossBarStyles.of(key), name[0], name[1], md.level, phase, frac, Ui.fmt(md.hp) + " / " + Ui.fmt(md.maxHp), shield, enraged);
    }

    /** Apercu (edition de l'interface). */
    public static void preview(GuiGraphicsExtractor g) {
        current = null;
        hint = "";
        ghost = 0.84F;
        shown = 0.72F;
        introNanos = com.mmorpg.client.ShowClock.nanos() - 5_000_000_000L;
        castLabel = "Pluie de stalactites";
        castFrom = 0.6F;
        castEndNanos = com.mmorpg.client.ShowClock.nanos() + 100_000_000L;
        draw(g, BossBarStyles.of("geodrax"), "Géodrax", "le Cœur de la Géode", 8, 2, 0.72F, "1 728 / 2 400", false, false);
    }

    private static void draw(GuiGraphicsExtractor g, BossBarStyles.Style st, String name, String epithet, int level, int phase, float frac,
                             String hpText, boolean shield, boolean enraged) {
        Font f = Minecraft.getInstance().font;
        float in = secs(introNanos);
        float slide = Ease.OUT_CUBIC.apply(Mth.clamp(in / 0.55F, 0F, 1F));
        float alpha = slide;
        float fill = Math.min(shown, Ease.IN_OUT_CUBIC.apply(Mth.clamp((in - 0.35F) / 1.3F, 0F, 1F)));
        float gh = Math.min(ghost, fill + (ghost - shown));
        float ph = secs(phaseNanos), hit = secs(hitNanos);
        float shake = ph < 0.45F ? (1F - ph / 0.45F) * 2.2F : 0F;
        g.pose().pushMatrix();
        g.pose().translate((float) Math.sin(ph * 61F) * shake, -14F * (1F - slide) + (float) Math.cos(ph * 47F) * shake * 0.6F);

        // lueur de danger derriere le cadre (vie basse, enrage, changement de phase)
        float danger = frac < 0.2F ? 0.35F + 0.25F * Mth.sin(in * 6F) : 0F;
        if (enraged) danger = Math.max(danger, 0.4F + 0.3F * Mth.sin(in * 9F));
        if (ph < 0.8F) danger = Math.max(danger, 1F - ph / 0.8F);
        if (danger > 0.01F) {
            int c = Ui.alpha(st.glow(), Mth.clamp(danger * 0.55F * alpha, 0F, 1F));
            for (int i = 0; i < 4; i++) Ui.rounded(g, BX - 6 - 3 * i, BY - 5 - 2 * i, BW + 12 + 6 * i, BH + 10 + 4 * i, 8 + 2 * i, Ui.alpha(c, 0.45F - 0.1F * i));
        }

        // fond de la barre, trainee, remplissage texture
        g.fill(BX, BY, BX + BW, BY + BH, Ui.alpha(0xF0100A14, alpha));
        int gw = Math.round(BW * Mth.clamp(gh, 0F, 1F)), fw = Math.round(BW * Mth.clamp(fill, 0F, 1F));
        if (gw > fw) g.fill(BX + fw, BY, BX + gw, BY + BH, Ui.alpha(st.ghost(), alpha * 0.85F));
        if (fw > 0) {
            int u = Math.round(FILL_TEX_W * fw / (float) BW);
            g.blit(RenderPipelines.GUI_TEXTURED, st.fill(), BX, BY, 0, 0, fw, BH, u, FILL_TEX_H, FILL_TEX_W, FILL_TEX_H, Ui.alpha(0xFFFFFFFF, alpha));
            // reflet qui balaie la barre toutes les 3,2 s
            float sweep = (in % 3.2F) / 1.1F;
            if (sweep < 1F) {
                int cx = BX + Math.round((BW + 40) * sweep) - 20;
                for (int i = -10; i <= 10; i++) {
                    int x = cx + i;
                    if (x < BX || x >= BX + fw) continue;
                    float a = (1F - Math.abs(i) / 10F) * 0.32F * alpha;
                    g.fill(x, BY + 1, x + 1, BY + BH - 1, Ui.alpha(0xFFFFFFFF, a));
                }
            }
            // eclat blanc au bord a chaque coup
            if (hit < 0.18F) {
                float a = (1F - hit / 0.18F) * 0.8F * alpha;
                g.fill(Math.max(BX, BX + fw - 6), BY, BX + fw + 2, BY + BH, Ui.alpha(0xFFFFFFFF, a));
            }
            // vie basse : la barre bat
            if (frac < 0.2F) g.fill(BX, BY, BX + fw, BY + BH, Ui.alpha(0xFFFF3020, (0.12F + 0.12F * Mth.sin(in * 6F)) * alpha));
        }
        // protection : voile scintillant de l'accent
        if (shield) {
            float t = in * 2.2F;
            g.fill(BX, BY, BX + BW, BY + BH, Ui.alpha(st.accent(), (0.28F + 0.08F * Mth.sin(t * 2F)) * alpha));
            for (int x = BX + 3; x < BX + BW - 2; x += 9) {
                float a = 0.35F + 0.35F * Mth.sin(t * 3F + x * 0.21F);
                Ui.diamond(g, x, BY + BH / 2, 2, Ui.alpha(0xFFFFFFFF, a * alpha));
            }
        }
        // eclair de changement de phase
        if (ph < 0.35F) g.fill(BX, BY, BX + BW, BY + BH, Ui.alpha(0xFFFFFFFF, (1F - ph / 0.35F) * 0.7F * alpha));

        // cadre peint (portrait compris) par-dessus le bord de la barre
        g.blit(RenderPipelines.GUI_TEXTURED, st.frame(), 0, 0, 0, 0, W, FRAME_H, TEX_W, TEX_H, TEX_W, TEX_H, Ui.alpha(0xFFFFFFFF, alpha));

        // marques de phase : allumees tant que le seuil n'est pas franchi
        for (int i = 0; i < MARKS.length; i++) {
            int x = BX + Math.round(BW * MARKS[i]);
            boolean lit = frac > MARKS[i];
            g.fill(x, BY + 1, x + 1, BY + BH - 1, Ui.alpha(0xFF000000, 0.55F * alpha));
            Ui.diamond(g, x, BY - 1, 3, Ui.alpha(0xFF1A1018, alpha));
            Ui.diamond(g, x, BY - 1, 2, Ui.alpha(lit ? st.accent() : 0xFF4A3A44, alpha));
            if (lit) Ui.diamond(g, x, BY - 1, 1, Ui.alpha(0xFFFFFFFF, (0.5F + 0.4F * Mth.sin(in * 3F + i)) * alpha));
        }

        // textes : nom, epithete, niveau et phase, vie
        String title = name.toUpperCase(Locale.ROOT);
        Ui.scaledText(g, title, BX + 1, 4, 1.0F, Ui.alpha(st.title(), alpha), false);
        int tw = f.width(title);
        if (!epithet.isEmpty()) Ui.scaledText(g, epithet, BX + tw + 6, 5.5F, 0.72F, Ui.alpha(st.epithet(), alpha), false);
        String lv = "Niv. " + level + "  ·  Phase " + phase;
        Ui.scaledText(g, lv, BX + BW - f.width(lv) * 0.72F, 5.5F, 0.72F, Ui.alpha(st.epithet(), alpha), false);
        String pct = Math.round(frac * 100F) + " %";
        Ui.scaledText(g, hpText, BX + 2, BY + BH + 4, 0.72F, Ui.alpha(0xFFF2EAF0, alpha), false);
        Ui.scaledText(g, pct, BX + BW - f.width(pct) * 0.72F - 2, BY + BH + 4, 0.72F, Ui.alpha(0xFFF2EAF0, alpha), false);
        int chipX = BX + BW / 2;
        if (shield) badge(g, f, "PROTÉGÉ", chipX - (enraged ? 34 : 0), BY + BH + 3, st.accent(), alpha);
        if (enraged) badge(g, f, "ENRAGÉ", chipX + (shield ? 34 : 0), BY + BH + 3, 0xFFFF4030, alpha * (0.75F + 0.25F * Mth.sin(in * 9F)));
        if (ph < 1.6F && phase > 1) {
            float a = ph < 0.2F ? ph / 0.2F : ph > 1.2F ? (1.6F - ph) / 0.4F : 1F;
            float s = 1.3F + 0.4F * (1F - Ease.OUT_CUBIC.apply(Mth.clamp(ph / 0.3F, 0F, 1F)));
            Ui.scaledText(g, "PHASE " + phase, BX + BW / 2F, BY + 2.5F - 4F * (s - 1.3F), s * 0.75F, Ui.alpha(0xFFFFFFFF, a * alpha), true);
        }

        // annonce de l'attaque en cours, sous le cadre
        long now = com.mmorpg.client.ShowClock.nanos();
        if (now < castEndNanos && !castLabel.isEmpty()) {
            float left = (castEndNanos - now) / 350_000_000F;
            float a = Mth.clamp(left * 3F, 0F, 1F) * alpha;
            int cw = 150, cx = (W - cw) / 2 + 20, cy = FRAME_H + 2;
            Ui.rounded(g, cx - 3, cy - 1, cw + 6, 15, 5, Ui.alpha(0xE0140C18, a));
            Ui.roundedOutline(g, cx - 3, cy - 1, cw + 6, 15, 5, Ui.alpha(st.accent(), a * 0.9F));
            Ui.scaledText(g, castLabel, cx + cw / 2F, cy + 1.5F, 0.72F, Ui.alpha(0xFFFFFFFF, a), true);
            int bw = Math.round((cw - 4) * castFrom);
            g.fill(cx + 2, cy + 9, cx + cw - 2, cy + 12, Ui.alpha(0xFF2A1E2C, a));
            g.fill(cx + 2, cy + 9, cx + 2 + bw, cy + 12, Ui.alpha(st.accent(), a));
            g.fill(cx + 2, cy + 9, cx + 2 + bw, cy + 10, Ui.alpha(0xFFFFFFFF, a * 0.5F));
        }
        // explication de la mecanique : reste affichee jusqu'a la fin de la phase
        if (!hint.isEmpty()) {
            var lines = f.split(net.minecraft.network.chat.Component.literal(hint), 330);
            int hy = FRAME_H + (now < castEndNanos && !castLabel.isEmpty() ? 18 : 2);
            int hw = 0;
            for (var l : lines) hw = Math.max(hw, Math.round(f.width(l) * 0.8F));
            int hh = lines.size() * 8 + 5, mid = BX + BW / 2;
            Ui.rounded(g, mid - hw / 2 - 6, hy, hw + 12, hh, 5, Ui.alpha(0xE0140C18, alpha));
            Ui.roundedOutline(g, mid - hw / 2 - 6, hy, hw + 12, hh, 5, Ui.alpha(st.accent(), alpha * 0.9F));
            for (int i = 0; i < lines.size(); i++) {
                g.pose().pushMatrix();
                g.pose().translate(mid - f.width(lines.get(i)) * 0.4F, hy + 3 + i * 8);
                g.pose().scale(0.8F, 0.8F);
                g.text(f, lines.get(i), 0, 0, Ui.alpha(0xFFFFB080, alpha), true);
                g.pose().popMatrix();
            }
        }
        g.pose().popMatrix();
    }

    private static void badge(GuiGraphicsExtractor g, Font f, String text, int cx, int y, int color, float a) {
        int w = Math.round(f.width(text) * 0.66F) + 8;
        Ui.rounded(g, cx - w / 2, y, w, 9, 4, Ui.alpha(0xE0100810, a));
        Ui.roundedOutline(g, cx - w / 2, y, w, 9, 4, Ui.alpha(color, a));
        Ui.scaledText(g, text, cx, y + 2, 0.66F, Ui.alpha(color, a), true);
    }
}
