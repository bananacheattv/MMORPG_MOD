package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.quest.QuestKind;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;

/** Journal de quetes : quetes en cours, progression et abandon. */
public class QuestLogScreen extends MenuScreen {
    private static String selected;
    private boolean confirmAbandon, dropdown;
    private int page, filter;
    private static final String[] FILTERS = {"Toutes", "Principales", "Secondaires", "Réputation", "Journalières", "À rendre", "Important", "Histoire", "Découvertes"};

    public QuestLogScreen() {
        super(Tab.QUETES);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        QuestPanel.scrollBy(-(int) Math.signum(sy));
        return true;
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        ListTag quests = new ListTag();
        ListTag source = filter == 6 ? ClientData.declined : filter == 7 ? ClientData.questExtra.getListOrEmpty("story")
                : filter == 8 ? ClientData.questExtra.getListOrEmpty("explore") : ClientData.quests;
        if (filter == 4) {
            source = new ListTag();
            source.addAll(ClientData.quests);
            source.addAll(ClientData.questExtra.getListOrEmpty("offers"));
        }
        for (int k = 0; k < QuestKind.values().length; k++) {
            for (int i = 0; i < source.size(); i++) {
                CompoundTag entry = source.getCompoundOrEmpty(i);
                QuestKind kind = QuestPanel.kindOf(entry);
                if (kind.ordinal() != k) continue;
                boolean ok = switch (filter) {
                    case 1 -> kind == QuestKind.PRINCIPALE;
                    case 2 -> kind == QuestKind.SECONDAIRE || kind == QuestKind.EVENEMENT;
                    case 3 -> kind == QuestKind.REPUTATION;
                    case 4 -> kind == QuestKind.JOURNALIERE;
                    case 5 -> entry.getBooleanOr("completable", false);
                    default -> true;
                };
                if (ok) quests.add(entry);
            }
        }
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        int x0 = left + 8, y0 = contentTop, bottom = top + ph - 8;
        int lw = 178;
        Ui.inset(g, x0, y0, lw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, filter == 8 ? "DÉCOUVERTES  " + quests.size() + " / " + ClientData.questExtra.getIntOr("exploreTotal", 0) : "JOURNAL  " + ClientData.quests.size() + " / 10");
        // filtre : liste deroulante
        {
            int fx = x0 + 5, fy = y0 + 18, fw = lw - 10;
            boolean hov = hovered(fx, fy, fw, 15);
            Ui.rounded(g, fx, fy, fw, 15, 5, hov || dropdown ? 0xC02C1F42 : 0xA0120C1E);
            Ui.roundedOutline(g, fx, fy, fw, 15, 5, hov || dropdown ? Ui.GOLD : 0x887D659D);
            g.text(font, "Afficher", fx + 6, fy + 4, Ui.MUTED, false);
            g.text(font, FILTERS[filter], fx + 12 + font.width("Afficher"), fy + 4, Ui.GOLD_LIGHT, false);
            g.text(font, "▼", fx + fw - 11, fy + 4, Ui.GOLD, false);
            click(fx, fy, fw, 15, () -> dropdown = !dropdown, () -> { filter = (filter + FILTERS.length - 1) % FILTERS.length; page = 0; });
        }
        int ly = y0 + 38;
        if (quests.isEmpty()) {
            Ui.wrap(g, (filter == 6 ? "Aucune quête refusée. Celles que vous repoussez avec « Plus tard » arrivent ici."
                    : filter == 7 ? "L'histoire d'Aeloria commence après le tutoriel. Chaque chapitre se débloque en jouant."
                    : filter == 8 ? "Des lieux secrets se cachent dans le monde : explorez, sans aucune indication."
                    : filter == 4 ? "Plus de quête du jour : revenez demain pour de nouveaux contrats."
                    : filter == 1 ? "Aucune quête principale en cours. L'histoire avance en parlant à Flammèche et aux PNJ."
                    : filter == 2 ? "Aucune quête secondaire en cours. Parlez aux PNJ marqués d'un !."
                    : filter == 3 ? "Aucune quête de réputation en cours. Elles améliorent votre renom auprès des factions."
                    : "Aucune quête dans cette catégorie. Parlez à un Maître des Quêtes pour en obtenir."), x0 + 8, ly + 2, lw - 16, Ui.MUTED);
        }
        boolean found = false;
        for (int i = 0; i < quests.size(); i++) {
            if (quests.getCompoundOrEmpty(i).getStringOr("id", "").equals(selected)) found = true;
        }
        if (!found) {
            selected = quests.isEmpty() ? null : quests.getCompoundOrEmpty(0).getStringOr("id", "");
            confirmAbandon = false;
        }
        int rowH = 28;
        int listBottom = bottom - 34;
        int capacity = Math.max(1, (listBottom - ly) / rowH);
        int pages = Math.max(1, (quests.size() + capacity - 1) / capacity);
        page = Math.min(page, pages - 1);
        for (int i = page * capacity; i < Math.min(quests.size(), (page + 1) * capacity); i++) {
            CompoundTag q = quests.getCompoundOrEmpty(i);
            String id = q.getStringOr("id", "");
            int ry = ly + (i - page * capacity) * rowH;
            boolean ready = q.getBooleanOr("completable", false), sel = id.equals(selected), hov = hovered(x0 + 3, ry, lw - 6, rowH - 3);
            QuestKind kind = QuestPanel.kindOf(q);
            int kc = ready ? Ui.GREEN : kind.color;
            Ui.rounded(g, x0 + 3, ry, lw - 6, rowH - 3, 5, sel ? 0xD0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (sel) Ui.roundedOutline(g, x0 + 3, ry, lw - 6, rowH - 3, 5, Ui.GOLD);
            g.fill(x0 + 4, ry + 4, x0 + 6, ry + rowH - 7, kind.color);
            Ui.rounded(g, x0 + 9, ry + 4, 17, 17, 8, Ui.withAlpha(kind.color, 0x40));
            Ui.roundedOutline(g, x0 + 9, ry + 4, 17, 17, 8, kind.color);
            g.centeredText(font, net.minecraft.network.chat.Component.literal(kind.glyph), x0 + 18, ry + 9, kind.color);
            String full = (q.getBooleanOr("tracked", false) ? "\u2605 " : "") + q.getStringOr("name", "?");
            String shown = Ui.fit(full, lw - 40);
            g.text(font, shown, x0 + 31, ry + 4, ready ? Ui.GREEN : Ui.TEXT, false);
            if (!shown.equals(full) && hov) g.setTooltipForNextFrame(font, net.minecraft.network.chat.Component.literal(full), mx, my);
            ListTag objs = q.getListOrEmpty("objectives");
            int doneN = 0, prog = 0, need = 0;
            for (int k = 0; k < objs.size(); k++) {
                CompoundTag o = objs.getCompoundOrEmpty(k);
                if (com.mmorpg.client.QuestText.done(o)) doneN++;
                prog += Math.min(o.getIntOr("progress", 0), o.getIntOr("count", 1));
                need += o.getIntOr("count", 1);
            }
            String sub = ready ? "À rendre" : "Niv. " + q.getIntOr("minLevel", 1) + (objs.isEmpty() ? "" : "  ·  " + doneN + "/" + objs.size());
            g.text(font, sub, x0 + 31, ry + 14, ready ? Ui.GREEN : 0xFF8A7FA0, false);
            if (!objs.isEmpty() && q.getBooleanOr("active", true)) {
                int bx = x0 + 37 + font.width(sub), bw = x0 + lw - 10 - bx;
                if (bw > 16) Ui.miniBar(g, bx, ry + 17, bw, need == 0 ? 0 : prog / (float) need, kc);
            }
            click(x0 + 3, ry, lw - 6, rowH - 3, () -> {
                selected = id;
                confirmAbandon = false;
            });
        }
        // pagination + legende
        int py = bottom - 32;
        if (pages > 1) {
            goldButton(g, x0 + 5, py, 20, 13, "<", page > 0, 0xFF4A3A6A, () -> page--);
            g.centeredText(font, net.minecraft.network.chat.Component.literal((page + 1) + " / " + pages), x0 + lw / 2, py + 3, Ui.MUTED);
            goldButton(g, x0 + lw - 25, py, 20, 13, ">", page + 1 < pages, 0xFF4A3A6A, () -> page++);
        }
        g.fill(x0 + 8, bottom - 17, x0 + lw - 8, bottom - 16, Ui.LINE);
        int lx = x0 + 8;
        for (QuestKind k : QuestKind.values()) {
            if (k == QuestKind.EVENEMENT) continue;
            String nm = k == QuestKind.JOURNALIERE ? "Jour." : k == QuestKind.REPUTATION ? "Rép." : k == QuestKind.PRINCIPALE ? "Princ." : "Second.";
            g.text(font, k.glyph, lx, bottom - 12, k.color, false);
            g.text(font, nm, lx + font.width(k.glyph) + 2, bottom - 12, 0xFF8A7FA0, false);
            lx += font.width(k.glyph) + 2 + font.width(nm) + 5;
        }
        String acc = "✓ " + ClientData.DATA.completedQuests.size();
        g.text(font, acc, x0 + lw - 8 - font.width(acc), bottom - 12, Ui.GREEN, false);
        if (hovered(x0 + lw - 8 - font.width(acc), bottom - 13, font.width(acc), 10)) tooltip(g, java.util.List.of(net.minecraft.network.chat.Component.literal("Quêtes accomplies : " + ClientData.DATA.completedQuests.size())));

        int dx = x0 + lw + 6;
        int dw = left + pw - 8 - dx;
        int dh = bottom - y0;
        Ui.inset(g, dx, y0, dw, dh);
        CompoundTag q = null;
        for (int i = 0; i < quests.size(); i++) {
            if (quests.getCompoundOrEmpty(i).getStringOr("id", "").equals(selected)) q = quests.getCompoundOrEmpty(i);
        }
        if (q == null) {
            int side = Math.max(32, Math.min(Math.min(dw - 16, dh - 40), 128));
            Ui.squareArt(g, "quest_master", 256, dx + (dw - side) / 2, y0 + (dh - side) / 2 - 8, side);
            g.centeredText(font, net.minecraft.network.chat.Component.literal("Parlez au Maître des Quêtes"), dx + dw / 2, y0 + (dh + side) / 2 - 2, Ui.MUTED);
            return;
        }
        int by = y0 + dh - 24;
        QuestPanel.render(g, q, dx, y0, dw, by - 4, mx, my);
        String id = q.getStringOr("id", "");
        if (filter == 8) return;
        if (filter == 7) {
            goldButton(g, dx + 6, by, dw - 12, 18, "▶ Rejouer la cinématique", true, 0xFF4A3A6A, () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.STORY_REPLAY, id, -1)));
            return;
        }
        if (q.getBooleanOr("offer", false)) {
            goldButton(g, dx + 6, by, dw - 12, 18, "Accepter la quête du jour", ClientData.quests.size() < 10, Ui.GOLD, () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.ACCEPT, id, -1)));
            return;
        }
        if (q.getBooleanOr("completable", false) && id.startsWith("rdaily:")) {
            goldButton(g, dx + 6, by, dw - 12, 18, "Rendre la quête", true, 0xFF3A8A4A, () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.COMPLETE, id, -1)));
            return;
        }
        if (filter == 6) {
            goldButton(g, dx + 6, by, dw - 12, 18, "Accepter la quête", ClientData.quests.size() < 10, Ui.GOLD, () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.ACCEPT, id, -1)));
            return;
        }
        boolean tracked = q.getBooleanOr("tracked", false);
        int half = (dw - 16) / 2;
        if (!confirmAbandon) goldButton(g, dx + 6, by, half, 18, tracked ? "Ne plus suivre" : "★ Suivre en priorité", true, tracked ? 0xFF4A3A6A : Ui.GOLD, () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.TRACK, tracked ? "" : id, -1)));
        if (q.getBooleanOr("completable", false)) {
            int gx = dx + 10 + half;
            Ui.rounded(g, gx, by, dw - 16 - half, 18, 6, 0x503A8A4A);
            Ui.roundedOutline(g, gx, by, dw - 16 - half, 18, 6, Ui.GREEN);
            g.centeredText(font, net.minecraft.network.chat.Component.literal(Ui.fit("À rendre : " + (q.getStringOr("giver", "").isEmpty() ? "Maître des Quêtes" : q.getStringOr("giver", "")), dw - 24 - half)), gx + (dw - 16 - half) / 2, by + 5, Ui.GREEN);
        } else if (confirmAbandon) {
            goldButton(g, dx + 6, by, dw / 2 - 9, 18, "Confirmer l'abandon", true, 0xFFA03A3A, () -> {
                ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.ABANDON, id, -1));
                confirmAbandon = false;
            });
            goldButton(g, dx + dw / 2 + 3, by, dw / 2 - 9, 18, "Annuler", true, 0xFF4A3A6A, () -> confirmAbandon = false);
        } else {
            goldButton(g, dx + 10 + half, by, dw - 16 - half, 18, "Abandonner", true, 0xFF6A3040, () -> confirmAbandon = true);
        }
    }

    @Override
    protected void renderOverlay(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (!dropdown) return;
        int x = left + 13, y = contentTop + 35, w = 168;
        hits.clear();
        click(0, 0, width, height, () -> dropdown = false);
        Ui.rounded(g, x - 2, y - 2, w + 4, FILTERS.length * 16 + 4, 6, 0xF5150F22);
        Ui.roundedOutline(g, x - 2, y - 2, w + 4, FILTERS.length * 16 + 4, 6, Ui.GOLD);
        for (int i = 0; i < FILTERS.length; i++) {
            final int idx = i;
            int oy = y + i * 16;
            boolean on = filter == i;
            if (on || hovered(x, oy, w, 16)) Ui.rounded(g, x, oy, w, 16, 5, on ? 0xD0382550 : 0x902C1F42);
            if (on) Ui.diamond(g, x + 8, oy + 8, 3, Ui.GOLD);
            g.text(font, FILTERS[i], x + 16, oy + 4, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(x, oy, w, 16, () -> { filter = idx; page = 0; dropdown = false; });
        }
    }
}
