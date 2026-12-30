package com.mmorpg.client.screen;

import com.mmorpg.achievement.Achievement;
import com.mmorpg.achievement.Achievements;
import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;

import java.util.ArrayList;
import java.util.List;

/** Succes par categorie et titres debloques (le titre equipe s'affiche apres le pseudo, dans le chat). */
public class AchievementsScreen extends MenuScreen {
    private static Achievement.Category selected = Achievement.Category.PROGRESSION;
    private static boolean titlesPage;
    private int scroll;
    /** Medaille du pack d'art par categorie (ordre de Achievement.Category). */
    private static final String[] MEDALS = {"medal_exploration", "medal_boss", "medal_exploration", "medal_arena", "medal_mining", "medal_crafting", "medal_harvest"};

    /** Vitrine : ouvre la page des titres. */
    public static void previewTitles(boolean on) { titlesPage = on; }

    public AchievementsScreen() {
        super(Tab.SUCCES);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    private static void equip(String title) {
        var t = new CompoundTag();
        t.putString("action", "equip");
        t.putString("title", title);
        ClientNet.send(new Payloads.SocialAction("achievements", t));
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        var d = ClientData.DATA;
        int x0 = left + 8, y0 = contentTop, lw = 132, bottom = top + ph - 8;
        int done = d.achievements.size(), total = Achievement.all().size();
        Ui.inset(g, x0, y0, lw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, "CATÉGORIES");
        int ry = y0 + 18;
        for (var c : Achievement.Category.values()) {
            boolean sel = !titlesPage && c == selected, hov = hovered(x0 + 3, ry, lw - 6, 20);
            long n = Achievement.all().values().stream().filter(x -> x.category() == c && d.achievements.containsKey(x.id())).count();
            long all = Achievement.all().values().stream().filter(x -> x.category() == c).count();
            if (sel || hov) Ui.rounded(g, x0 + 3, ry, lw - 6, 20, 5, sel ? 0xD0382550 : 0x902C1F42);
            if (sel) g.fill(x0 + 3, ry + 4, x0 + 5, ry + 16, Ui.GOLD);
            Ui.squareArt(g, MEDALS[c.ordinal()], 128, x0 + 8, ry + 2, 16);
            String cnt = n + "/" + all;
            int nw = font.width(cnt) + 6;
            g.text(font, Ui.fit(c.label, lw - 38 - nw), x0 + 28, ry + 3, sel ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            Ui.miniBar(g, x0 + 28, ry + 14, lw - 38 - nw, n / (float) Math.max(1, all), n == all ? Ui.GREEN : c.color);
            Ui.rounded(g, x0 + lw - 7 - nw, ry + 5, nw, 10, 4, 0xC0120C1E);
            g.text(font, cnt, x0 + lw - 4 - nw, ry + 6, n == all ? Ui.GREEN : Ui.MUTED, false);
            final var cc = c;
            click(x0 + 3, ry, lw - 6, 20, () -> { selected = cc; titlesPage = false; scroll = 0; });
            ry += 21;
        }
        ry += 4;
        g.fill(x0 + 8, ry, x0 + lw - 8, ry + 1, Ui.LINE);
        ry += 5;
        boolean hov = hovered(x0 + 3, ry, lw - 6, 20);
        if (titlesPage || hov) Ui.rounded(g, x0 + 3, ry, lw - 6, 20, 5, titlesPage ? 0xD0382550 : 0x902C1F42);
        if (titlesPage) g.fill(x0 + 3, ry + 4, x0 + 5, ry + 16, Ui.GOLD);
        Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.NAME_TAG), x0 + 9, ry + 4, 12);
        g.text(font, "Titres", x0 + 28, ry + 6, titlesPage ? Ui.GOLD_LIGHT : Ui.TEXT, false);
        String tc = Integer.toString(Achievements.titles(d).size());
        Ui.rounded(g, x0 + lw - 13 - font.width(tc), ry + 5, font.width(tc) + 6, 10, 4, 0xC0120C1E);
        g.text(font, tc, x0 + lw - 10 - font.width(tc), ry + 6, Ui.GOLD, false);
        click(x0 + 3, ry, lw - 6, 20, () -> { titlesPage = true; scroll = 0; });
        int dx = x0 + lw + 6, dw = left + pw - 8 - dx, dh = bottom - y0;
        Ui.inset(g, dx, y0, dw, dh);
        // total, en haut a droite du panneau
        String pc = done + " / " + total + "  ·  " + Math.round(100f * done / Math.max(1, total)) + " %";
        int pcw = Math.max(font.width(pc), 90);
        g.text(font, "Total", dx + dw - 10 - pcw, y0 + 7, Ui.MUTED, false);
        g.text(font, pc, dx + dw - 10 - font.width(pc), y0 + 7, Ui.GOLD_LIGHT, false);
        Ui.miniBar(g, dx + dw - 10 - pcw, y0 + 19, pcw, done / (float) Math.max(1, total), Ui.GOLD);
        if (titlesPage) renderTitles(g, dx, y0, dw, dh);
        else renderList(g, dx, y0, dw, dh);
    }

    private void renderList(GuiGraphicsExtractor g, int dx, int y0, int dw, int dh) {
        var d = ClientData.DATA;
        List<Achievement> list = new ArrayList<>();
        for (var a : Achievement.all().values()) if (a.category() == selected) list.add(a);
        long n = list.stream().filter(x -> d.achievements.containsKey(x.id())).count();
        Ui.squareArt(g, MEDALS[selected.ordinal()], 128, dx + 8, y0 + 5, 22);
        Ui.scaledText(g, selected.label, dx + 36, y0 + 7, 1.2f, Ui.lighter(selected.color | 0xFF000000, 0.2f), false);
        g.text(font, n + " sur " + list.size() + " accomplis", dx + 36, y0 + 20, Ui.MUTED, false);
        g.fill(dx + 8, y0 + 31, dx + dw - 8, y0 + 32, Ui.LINE);
        int ch = 38, top = y0 + 36, visible = Math.max(1, (dh - 40) / (ch + 3));
        scroll = Math.min(scroll, Math.max(0, list.size() - visible));
        for (int i = 0; i < Math.min(visible, list.size() - scroll); i++) {
            Achievement a = list.get(i + scroll);
            int y = top + i * (ch + 3), w = dw - 20, x = dx + 6;
            boolean ok = d.achievements.containsKey(a.id());
            long value = Math.min(a.target(), d.counters.getOrDefault(a.stat(), 0L));
            boolean hov = hovered(x, y, w, ch);
            Ui.rounded(g, x, y, w, ch, 6, ok ? Ui.withAlpha(selected.color, 0x30) : hov ? 0xA02C1F42 : 0x80201832);
            Ui.roundedOutline(g, x, y, w, ch, 6, ok ? Ui.withAlpha(selected.color, 0xD0) : 0x705A5070);
            // medaillon
            int mcx = x + 17, mcy = y + ch / 2;
            Ui.rounded(g, x + 5, y + 6, 24, 24, 12, ok ? Ui.withAlpha(selected.color, 0x70) : 0x90120C1E);
            Ui.roundedOutline(g, x + 5, y + 6, 24, 24, 12, ok ? Ui.GOLD : 0xFF4A4060);
            if (ok) Ui.diamond(g, mcx, mcy, 5, Ui.GOLD_LIGHT);
            else g.centeredText(font, net.minecraft.network.chat.Component.literal("?"), mcx, mcy - 4, 0xFF6E6486);
            int tx = x + 36, tw = w - 42;
            String right = a.hasTitle() ? "Titre « " + a.title() + " »" : "";
            int rw = right.isEmpty() ? 0 : Math.min(font.width(right) + 10, tw / 2);
            g.text(font, Ui.fit(a.name(), tw - rw - 4), tx, y + 5, ok ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            if (!right.isEmpty()) {
                Ui.rounded(g, x + w - 6 - rw, y + 3, rw, 12, 5, ok ? 0x60402A10 : 0x60201832);
                Ui.roundedOutline(g, x + w - 6 - rw, y + 3, rw, 12, 5, ok ? Ui.GOLD : 0x705A5070);
                g.text(font, Ui.fit(right, rw - 8), x + w - 1 - rw, y + 5, ok ? 0xFFE8C36A : Ui.MUTED, false);
            }
            g.text(font, Ui.fit(a.description(), tw), tx, y + 16, 0xFFA89EBE, false);
            String prog = ok ? "Accompli" : Ui.gold(value) + " / " + Ui.gold(a.target());
            int pw2 = font.width(prog);
            Ui.miniBar(g, tx, y + 30, tw - pw2 - 8, (float) value / a.target(), ok ? Ui.GREEN : selected.color);
            g.text(font, prog, x + w - 6 - pw2, y + 27, ok ? Ui.GREEN : Ui.MUTED, false);
        }
        if (list.size() > visible) {
            int trackH = visible * (ch + 3) - 3, maxScroll = list.size() - visible;
            int th = Math.max(12, trackH * visible / list.size());
            int tyy = top + (trackH - th) * scroll / Math.max(1, maxScroll);
            Ui.rounded(g, dx + dw - 9, top, 3, trackH, 1, 0x60100B20);
            Ui.rounded(g, dx + dw - 9, tyy, 3, th, 1, Ui.GOLD);
        }
    }

    private void renderTitles(GuiGraphicsExtractor g, int dx, int y0, int dw, int dh) {
        var d = ClientData.DATA;
        String current = d.pvpTitle == null ? "" : d.pvpTitle;
        Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.NAME_TAG), dx + 9, y0 + 7, 18);
        Ui.scaledText(g, "Titres", dx + 36, y0 + 7, 1.2f, Ui.GOLD_LIGHT, false);
        g.text(font, "Affiché après votre pseudo dans le chat", dx + 36, y0 + 20, Ui.MUTED, false);
        String cur = current.isEmpty() ? "Aucun" : "« " + current + " »";
        int cw = font.width(cur) + 12;
        int chx = dx + 50 + font.width("Titres") * 6 / 5;
        Ui.rounded(g, chx, y0 + 6, cw, 13, 5, 0x60402A10);
        Ui.roundedOutline(g, chx, y0 + 6, cw, 13, 5, Ui.GOLD);
        g.text(font, cur, chx + 6, y0 + 9, Ui.GOLD_LIGHT, false);
        g.fill(dx + 8, y0 + 31, dx + dw - 8, y0 + 32, Ui.LINE);
        List<String> list = new ArrayList<>();
        list.add("");
        list.addAll(Achievements.titles(d));
        if (!current.isEmpty() && !list.contains(current)) list.add(current);        // titre PvP equipe
        int ch = 24, top = y0 + 36, visible = Math.max(1, (dh - 40) / (ch + 3));
        scroll = Math.min(scroll, Math.max(0, list.size() - visible));
        for (int i = 0; i < Math.min(visible, list.size() - scroll); i++) {
            String t = list.get(i + scroll);
            int y = top + i * (ch + 3), w = dw - 20, x = dx + 6;
            boolean on = t.equals(current), hov = hovered(x, y, w, ch);
            Ui.rounded(g, x, y, w, ch, 6, on ? 0xD0382550 : hov ? 0xA02C1F42 : 0x80201832);
            Ui.roundedOutline(g, x, y, w, ch, 6, on ? Ui.GOLD : 0x705A5070);
            Ui.diamond(g, x + 12, y + ch / 2, 3, on ? Ui.GOLD : 0xFF5A5070);
            g.text(font, t.isEmpty() ? "Aucun titre" : "« " + t + " »", x + 22, y + 8, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            if (on) g.text(font, "Équipé", x + w - 8 - font.width("Équipé"), y + 8, Ui.GREEN, false);
            else {
                goldButton(g, x + w - 66, y + 4, 60, ch - 8, "Afficher", true, () -> equip(t));
                click(x, y, w, ch, () -> equip(t));
            }
        }
        if (list.size() == 1) Ui.wrap(g, "Débloquez des succès pour obtenir des titres.", dx + 10, top + ch + 10, dw - 20, Ui.MUTED);
    }
}
