package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.job.Job;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;

import java.util.List;

/** Detail d'un metier : apercu (description, bonus), paliers (recompenses, titres equipables) et sources d'XP. */
public class JobDetailScreen extends MenuScreen {
    private static int page;
    private final Job job;

    public JobDetailScreen(Job job) {
        this(job, 0);
    }

    public JobDetailScreen(Job job, int startPage) {
        super(Tab.METIERS);
        this.job = job;
        page = startPage;
    }

    private static void send(Job job, int level) {
        CompoundTag t = new CompoundTag();
        t.putString("action", "title");
        t.putString("job", job == null ? "" : job.id);
        t.putInt("level", level);
        ClientNet.send(new Payloads.SocialAction("jobs", t));
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        int x0 = left + 8, y0 = contentTop, w = pw - 16, dh = ph - 54 - 8;
        Job j = job;
        long total = JobsScreen.xp(j);
        int lvl = Job.levelFor(total);
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        dh = top + ph - 8 - y0;
        Ui.inset(g, x0, y0, w, dh);
        Ui.rounded(g, x0 + 3, y0 + 3, w - 6, 56, 7, Ui.withAlpha(j.color, 0x20));
        JobsScreen.art(g, j, x0 + 8, y0 + 7, 70, 48);
        Ui.roundedOutline(g, x0 + 7, y0 + 6, 72, 50, 5, j.color | 0xFF000000);
        Ui.scaledText(g, j.label, x0 + 86, y0 + 8, 1.5f, Ui.lighter(j.color | 0xFF000000, 0.3f), false);
        goldButton(g, x0 + w - 8 - 80, y0 + 8, 80, 17, "← Métiers", true, 0xFF4A3A6A, () -> MenuScreen.open(Tab.METIERS));
        boolean max = lvl >= Job.MAX_LEVEL;
        long cur = max ? 0 : total - Job.totalFor(lvl), need = max ? 0 : Job.xpToNext(lvl);
        g.text(font, "Niveau " + lvl + " / " + Job.MAX_LEVEL, x0 + 86, y0 + 26, Ui.TEXT, false);
        float fr = max ? 1f : (float) cur / need;
        Ui.rounded(g, x0 + 86, y0 + 40, w - 96, 11, 4, 0xA0100B20);
        int fw = Math.round((w - 96) * fr);
        if (fw > 2) Ui.rounded(g, x0 + 86, y0 + 40, fw, 11, 4, j.color | 0xFF000000);
        g.centeredText(font, net.minecraft.network.chat.Component.literal(max ? "Niveau maximal" : Ui.gold(cur) + " / " + Ui.gold(need) + " XP"), x0 + 86 + (w - 96) / 2, y0 + 42, 0xFFFFFFFF);

        String[] names = j == Job.PECHEUR ? new String[]{"Aperçu", "Paliers", "Sources d'XP", "Journal de pêche"} : new String[]{"Aperçu", "Paliers", "Sources d'XP"};
        int ty = y0 + 66, tx = x0 + 8;
        if (page >= names.length) page = 0;
        for (int i = 0; i < names.length; i++) {
            final int pg = i;
            int pw2 = Ui.tabPill(g, tx, ty, names[i], null, page == i, mouseX, mouseY);
            click(tx, ty, pw2, 16, () -> page = pg);
            tx += pw2 + 4;
        }
        int cy = ty + 24, cx = x0 + 8, cw = w - 16, bottom = y0 + dh - 4;
        switch (page) {
            case 0 -> overview(g, cx, cy, cw, bottom, lvl);
            case 1 -> rewards(g, cx, cy, cw, bottom, lvl);
            case 3 -> journal(g, cx, cy, cw, bottom, mx, my);
            default -> sources(g, cx, cy, cw, bottom);
        }
    }

    private void overview(GuiGraphicsExtractor g, int x, int y, int w, int bottom, int lvl) {
        y += Ui.wrap(g, job.description, x, y, w, Ui.MUTED) + 6;
        Ui.header(g, x, y, w, "BONUS ACTUELS");
        y += 15;
        for (String line : Job.bonusLines(job, lvl)) {
            g.text(font, font.plainSubstrByWidth(line, w), x, y, Ui.TEXT, false);
            y += 11;
        }
        Job.Reward next = job.rewards.stream().filter(r -> r.level() > lvl).findFirst().orElse(null);
        y += 3;
        String txt = next == null ? "Tous les paliers sont atteints." : "Prochain palier : niveau " + next.level() + " — « " + next.title() + " »";
        g.text(font, font.plainSubstrByWidth(txt, w), x, y, next == null ? Ui.GREEN : Ui.GOLD_LIGHT, false);
    }

    private int scroll;

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        if (page == 1) {
            scroll = Math.max(0, scroll - (int) Math.signum(sy) * 20);
            return true;
        }
        return super.mouseScrolled(x, y, sx, sy);
    }

    private void rewards(GuiGraphicsExtractor g, int x, int y, int w, int bottom, int lvl) {
        List<Job.Perk> perks = Job.perks(job);
        int total = 0;
        for (Job.Perk perk : perks) total += (hasReward(perk.level()) ? 28 : 14);
        int view = bottom - y;
        scroll = Math.min(scroll, Math.max(0, total - view));
        int top = y;
        g.enableScissor(x, top, x + w, bottom);
        y -= scroll;
        for (Job.Perk perk : perks) {
            Job.Reward r = job.rewards.stream().filter(q -> q.level() == perk.level()).findFirst().orElse(null);
            boolean ok = lvl >= perk.level();
            int rowH = r == null ? 14 : 28;
            if (y + rowH > top && y < bottom) {
                boolean full = y >= top && y + rowH <= bottom;
                int col = ok ? job.color : 0xFF6A6478;
                Ui.rounded(g, x, y, w - 8, rowH - 2, 5, ok ? Ui.withAlpha(job.color, 0x28) : 0x70201832);
                Ui.roundedOutline(g, x, y, w - 8, rowH - 2, 5, full && hovered(x, y, w - 8, rowH - 2) ? Ui.GOLD : Ui.withAlpha(col, ok ? 0xC0 : 0x60));
                int ty = r == null ? y + 3 : y + 3;
                g.text(font, font.plainSubstrByWidth((ok ? "✔ " : "🔒 ") + "Niv. " + perk.level() + " — " + perk.text(), w - 16 - (r != null && ok ? 66 : 0)), x + 5, ty, ok ? Ui.TEXT : Ui.MUTED, false);
                if (r != null) {
                    if (ok && full) {
                        boolean on = r.title().equals(ClientData.DATA.pvpTitle);
                        final int level = r.level();
                        goldButton(g, x + w - 8 - 4 - 60, y + 2, 60, 12, on ? "Retirer" : "Équiper", true, on ? 0xFF3A8A4A : Ui.GOLD, () -> send(on ? null : job, on ? 0 : level));
                    }
                    g.text(font, font.plainSubstrByWidth("« " + r.title() + " » · " + rewardLine(r), w - 18), x + 5, y + 15, ok ? Ui.GOLD_LIGHT : Ui.MUTED, false);
                }
            }
            y += rowH;
        }
        g.disableScissor();
        if (total > view) {
            int bh = Math.max(12, view * view / total);
            int by = top + (view - bh) * scroll / Math.max(1, total - view);
            Ui.rounded(g, x + w - 5, top, 3, bottom - top, 1, 0x60100B20);
            Ui.rounded(g, x + w - 5, by, 3, bh, 1, Ui.GOLD);
        }
    }

    private boolean hasReward(int level) {
        return job.rewards.stream().anyMatch(q -> q.level() == level);
    }

    private static String rewardLine(Job.Reward r) {
        StringBuilder sb = new StringBuilder();
        if (r.recipeLabel() != null) sb.append("Recette : ").append(r.recipeLabel()).append("  ·  ");
        if (r.cosmeticId() != null) {
            Cosmetic c = Cosmetic.byId(r.cosmeticId());
            sb.append("Cosmétique : ").append(c == null ? r.cosmeticId() : c.label).append("  ·  ");
        }
        if (r.itemId() != null) sb.append(r.itemCount()).append(" × ").append(net.minecraft.network.chat.Component.translatable(ModItems.get(r.itemId()).getDescriptionId()).getString()).append("  ·  ");
        if (r.gold() > 0) sb.append(r.gold()).append(" or  ·  ");
        String out = sb.toString();
        return out.endsWith("  ·  ") ? out.substring(0, out.length() - 5) : out;
    }

    private void sources(GuiGraphicsExtractor g, int x, int y, int w, int bottom) {
        Ui.header(g, x, y, w, "CE QUI DONNE DE L'EXPÉRIENCE");
        y += 15;
        List<Job.Source> list = Job.sources(job);
        int colW = (w - 8) / 2, rowH = 24;
        for (int i = 0; i < list.size(); i++) {
            Job.Source s = list.get(i);
            int cx = x + (i % 2) * (colW + 8), cy = y + (i / 2) * rowH;
            Ui.rounded(g, cx - 3, cy - 3, colW + 6, rowH - 2, 5, 0x70201832);
            g.text(font, font.plainSubstrByWidth(s.label(), colW - 46), cx, cy, Ui.TEXT, false);
            if (s.xp() > 0) {
                String xp = "+" + s.xp() + " XP";
                g.text(font, xp, cx + colW - font.width(xp), cy, job.color, false);
            }
            g.text(font, font.plainSubstrByWidth(s.note(), colW), cx, cy + 10, Ui.MUTED, false);
        }
    }

    /** Journal de peche : une case par prise possible (poissons, coffres, dechets), grisee tant qu'elle n'a pas ete remontee. */
    private void journal(GuiGraphicsExtractor g, int x, int y, int w, int bottom, int mx, int my) {
        var all = com.mmorpg.fishing.FishCatalog.ALL;
        int found = 0;
        for (var e : all) if (ClientData.DATA.fishCaught.getOrDefault(e.id(), 0) > 0) found++;
        Ui.header(g, x, y, w, "JOURNAL DE PÊCHE — " + found + " / " + all.size() + " prises découvertes");
        y += 15;
        int cols = 9, cell = Math.min(w / cols, 36), rows = (all.size() + cols - 1) / cols;
        cell = Math.max(24, Math.min(cell, (bottom - y - 12) / rows));
        int gx = x + (w - cols * cell) / 2;                              // centree avec la taille de case finale
        java.util.List<net.minecraft.network.chat.Component> tip = null;
        for (int i = 0; i < all.size(); i++) {
            var e = all.get(i);
            int cx = gx + (i % cols) * cell, cy = y + (i / cols) * cell;
            int n = ClientData.DATA.fishCaught.getOrDefault(e.id(), 0);
            int col = n > 0 ? 0xFF000000 | e.rarity().rgb() : 0xFF4A4658;
            Ui.rounded(g, cx, cy, cell - 2, cell - 2, 5, n > 0 ? Ui.withAlpha(col, 0x30) : 0x80120C1E);
            Ui.roundedOutline(g, cx, cy, cell - 2, cell - 2, 5, hovered(cx, cy, cell - 2, cell - 2) ? Ui.GOLD : Ui.withAlpha(col, n > 0 ? 0xD0 : 0x70));
            var item = ModItems.get(e.id());
            if (item != null && n > 0) g.item(new net.minecraft.world.item.ItemStack(item), cx + (cell - 18) / 2, cy + 2);
            else g.centeredText(font, "?", cx + (cell - 2) / 2, cy + (cell - 10) / 2 - 1, 0xFF6A6478);
            if (n > 0) g.text(font, "×" + n, cx + 3, cy + cell - 12, Ui.MUTED, false);
            if (hovered(cx, cy, cell - 2, cell - 2)) {
                tip = new java.util.ArrayList<>();
                if (n > 0) {
                    tip.add(net.minecraft.network.chat.Component.translatable("item.mmorpg." + e.id()).withColor(e.rarity().rgb()));
                    tip.add(net.minecraft.network.chat.Component.literal(e.rarity().label + " · " + (e.fish() ? "Poisson" : e.kind() == com.mmorpg.fishing.FishCatalog.Kind.TRESOR ? "Coffre" : "Déchet")).withColor(0xFF9A9488));
                    tip.add(net.minecraft.network.chat.Component.literal("Remonté " + n + " fois").withColor(0xFFB9ABCF));
                    int best = ClientData.DATA.fishBest.getOrDefault(e.id(), 0);
                    if (best > 0) tip.add(net.minecraft.network.chat.Component.literal("Record : " + best + " cm").withColor(0xFFE2B85A));
                } else {
                    tip.add(net.minecraft.network.chat.Component.literal("Prise inconnue").withColor(0xFF9A9488));
                    String hab = e.habitats().size() >= com.mmorpg.fishing.FishCatalog.Habitat.values().length ? "partout"
                            : e.habitats().stream().map(hh -> hh.label).collect(java.util.stream.Collectors.joining(", "));
                    tip.add(net.minecraft.network.chat.Component.literal("Indice : " + hab + " · " + e.moment().label).withColor(0xFF7FD0F0));
                    tip.add(net.minecraft.network.chat.Component.literal("Pêcheur niveau " + e.minLevel()).withColor(0xFF9A9488));
                }
            }
        }
        if (tip != null) g.setComponentTooltipForNextFrame(font, tip, mx, my);
    }
}
