package com.mmorpg.client.screen;

import com.mmorpg.MMORPG;
import com.mmorpg.client.ClientData;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.job.Job;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.RenderPipelines;

/** Metiers : trois grandes cartes illustrees (Mineur, Fermier, Pecheur) ; un clic ouvre le detail du metier. */
public class JobsScreen extends MenuScreen {
    private static final Job[] ORDER = {Job.MINEUR, Job.FERMIER, Job.PECHEUR};
    @Override protected String backdrop() { return "professions_background"; }

    public JobsScreen() {
        super(Tab.METIERS);
    }

    static long xp(Job j) {
        return ClientData.DATA.jobXp.getOrDefault(j.id, 0L);
    }

    /** Illustration du metier (carte 512x512 dont seule la partie haute, sans le titre grave, est affichee). */
    static void art(GuiGraphicsExtractor g, Job j, int x, int y, int w, int h) {
        g.blit(RenderPipelines.GUI_TEXTURED, MMORPG.id("textures/gui/jobs/" + j.id + ".png"), x, y, 0, 0, w, h, 512, 363, 512, 512);
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        int x0 = left + 8, y0 = contentTop, gap = 8, bottom = top + ph - 8;
        int cw = (pw - 16 - gap * 2) / 3;
        int ch = bottom - y0 - 16;
        int ih = Math.min(cw * 363 / 512, ch - 62);
        int total = 0;
        for (int i = 0; i < ORDER.length; i++) {
            Job j = ORDER[i];
            int cx = x0 + i * (cw + gap);
            boolean hover = hovered(cx, y0, cw, ch);
            int lvl = Job.levelFor(xp(j));
            total += lvl;
            Ui.rounded(g, cx, y0, cw, ch, 8, hover ? 0xC0241A38 : 0xB01C1430);
            art(g, j, cx + 4, y0 + 4, cw - 8, ih);
            g.fill(cx + 4, y0 + 4 + ih - 18, cx + cw - 4, y0 + 4 + ih, 0x90100818);
            Ui.scaledText(g, j.label, cx + 10, y0 + ih - 10, 1.25f, hover ? Ui.GOLD_LIGHT : Ui.lighter(j.color | 0xFF000000, 0.3f), false);
            String lv = "Niv. " + lvl;
            int lvw = font.width(lv) + 12;
            Ui.rounded(g, cx + cw - 10 - lvw, y0 + ih - 11, lvw, 13, 5, Ui.withAlpha(j.color, 0x60));
            Ui.roundedOutline(g, cx + cw - 10 - lvw, y0 + ih - 11, lvw, 13, 5, j.color | 0xFF000000);
            g.text(font, lv, cx + cw - 4 - lvw, y0 + ih - 8, 0xFFFFFFFF, false);
            Ui.roundedOutline(g, cx, y0, cw, ch, 8, hover ? Ui.GOLD : Ui.withAlpha(j.color, 0xA0));
            int ty = y0 + ih + 12;
            float frac = lvl >= Job.MAX_LEVEL ? 1f : (float) (xp(j) - Job.totalFor(lvl)) / Job.xpToNext(lvl);
            String xpTxt = lvl >= Job.MAX_LEVEL ? "Maîtrise atteinte" : Ui.gold(xp(j) - Job.totalFor(lvl)) + " / " + Ui.gold(Job.xpToNext(lvl)) + " XP";
            Ui.recapLine(g, cx + 10, ty, cw - 20, "Niveau " + lvl + " / " + Job.MAX_LEVEL, Math.round(frac * 100) + " %", Ui.GOLD_LIGHT);
            ty += 12;
            Ui.rounded(g, cx + 10, ty, cw - 20, 8, 3, 0xA0100B20);
            int fw = Math.round((cw - 20) * frac);
            if (fw > 2) Ui.rounded(g, cx + 10, ty, fw, 8, 3, j.color | 0xFF000000);
            ty += 11;
            g.text(font, Ui.fit(xpTxt, cw - 20), cx + 10, ty, 0xFF8A7FA0, false);
            if (ty + 30 < y0 + ch) goldButton(g, cx + 10, y0 + ch - 24, cw - 20, 17, "Paliers et bonus", true, 0xFF4A3A6A, () -> { });
            final Job jj = j;
            click(cx, y0, cw, ch, () -> Minecraft.getInstance().gui.setScreen(new JobDetailScreen(jj)));
        }
        g.centeredText(font, net.minecraft.network.chat.Component.literal("Niveau total des métiers : " + total + "  ·  cliquez sur un métier pour ses paliers et bonus"), left + pw / 2, bottom - 11, Ui.MUTED);
    }
}
