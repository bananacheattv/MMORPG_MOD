package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** Dialogue avec un Maitre des Quetes : quetes a rendre, en cours et disponibles. */
public class QuestGiverScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    private final int npc;
    private final String npcName;
    private final List<CompoundTag> entries = new ArrayList<>();
    private final int completed;
    private String selected;
    private int scroll;
    private String greeting;private boolean greetingPage;private int dialogueScroll;

    public QuestGiverScreen(CompoundTag data) {
        super("Maître des Quêtes");
        this.npc = data.getIntOr("npc", -1);
        this.npcName = data.getStringOr("name", "Maître des Quêtes");
        this.completed = data.getIntOr("completed", 0);greeting=data.getStringOr("dialogue","");greetingPage=!greeting.isBlank();
        ListTag active = data.getListOrEmpty("active");
        List<CompoundTag> ready = new ArrayList<>();
        List<CompoundTag> progress = new ArrayList<>();
        for (int i = 0; i < active.size(); i++) {
            CompoundTag q = active.getCompoundOrEmpty(i);
            (q.getBooleanOr("completable", false) ? ready : progress).add(q);
        }
        entries.addAll(ready);
        ListTag available = data.getListOrEmpty("available");
        for (int i = 0; i < available.size(); i++) entries.add(available.getCompoundOrEmpty(i));
        entries.addAll(progress);
        if (!entries.isEmpty()) selected = entries.get(0).getStringOr("id", "");
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        if(greetingPage)dialogueScroll=Math.max(0,dialogueScroll-(int)Math.signum(sy));else if(x>left+190)QuestPanel.scrollBy(-(int)Math.signum(sy));else scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 30, Ui.fit(npcName.toUpperCase(java.util.Locale.ROOT), pw - 40), "Maître des Quêtes");
        if (greetingPage) {
            int art = Math.min(ph - 80, Math.max(60, pw / 3));
            int tx = left + 14 + art + 8;
            int bw = left + pw - 10 - tx, bh = ph - 80;
            var lines = font.split(Component.literal(greeting), bw - 24);
            int rows = Math.max(1, (bh - 20) / 12);
            dialogueScroll = Math.clamp(dialogueScroll, 0, Math.max(0, lines.size() - rows));
            Ui.rounded(g, left + 10, top + 38, art + 8, bh, 8, 0x80120C1E);
            Ui.squareArt(g, "quest_guide_portrait", 512, left + 14, top + 38 + (bh - art) / 2, art);
            Ui.roundedOutline(g, left + 10, top + 38, art + 8, bh, 8, Ui.withAlpha(Ui.GOLD, 0x90));
            Ui.rounded(g, tx, top + 38, bw, bh, 8, 0xC01C1430);
            Ui.roundedOutline(g, tx, top + 38, bw, bh, 8, 0x887D659D);
            Ui.diamond(g, tx, top + 38 + bh / 2, 4, Ui.GOLD);
            for (int i = 0; i < rows && i + dialogueScroll < lines.size(); i++) g.text(font, lines.get(i + dialogueScroll), tx + 12, top + 48 + i * 12, 0xFFD8CFE8, false);
            goldButton(g, left + pw / 2 - 90, top + ph - 31, 180, 20, "Voir les quêtes", true, () -> greetingPage = false);
            return;
        }
        int x0 = left + 8, y0 = top + 38, bottom = top + ph - 8;
        int lw = 176, rowH = 28;
        Ui.inset(g, x0, y0, lw, bottom - y0);
        Ui.header(g, x0 + 5, y0 + 6, lw - 10, "QUÊTES  " + entries.size());
        int ly = y0 + 18;
        int visible = Math.max(1, (bottom - 18 - ly) / rowH);
        scroll = Math.min(scroll, Math.max(0, entries.size() - visible));
        if (entries.isEmpty()) Ui.wrap(g, "Je n'ai aucune tâche à vous confier pour le moment. Revenez lorsque vous serez plus expérimenté.", x0 + 8, ly + 2, lw - 16, Ui.MUTED);
        for (int i = 0; i < Math.min(visible, entries.size() - scroll); i++) {
            CompoundTag q = entries.get(i + scroll);
            String id = q.getStringOr("id", "");
            int ry = ly + i * rowH;
            boolean active = q.getBooleanOr("active", false), ready = q.getBooleanOr("completable", false);
            com.mmorpg.quest.QuestKind kind = QuestPanel.kindOf(q);
            int color = ready ? Ui.GREEN : active ? 0xFF9C9282 : kind.color;
            boolean sel = id.equals(selected), hov = hovered(x0 + 3, ry, lw - 6, rowH - 3);
            Ui.rounded(g, x0 + 3, ry, lw - 6, rowH - 3, 5, sel ? 0xD0382550 : hov ? 0xA02C1F42 : 0x70201832);
            if (sel) Ui.roundedOutline(g, x0 + 3, ry, lw - 6, rowH - 3, 5, Ui.GOLD);
            g.fill(x0 + 4, ry + 4, x0 + 6, ry + rowH - 7, kind.color);
            Ui.rounded(g, x0 + 9, ry + 4, 17, 17, 8, Ui.withAlpha(color, 0x40));
            Ui.roundedOutline(g, x0 + 9, ry + 4, 17, 17, 8, color);
            String mark = ready ? "?" : active ? "…" : "!";
            Ui.scaledText(g, mark, x0 + 17.5f, ry + 7, 1.2f, color, true);
            String nm = q.getStringOr("name", "?");
            String shown = Ui.fit(nm, lw - 40);
            g.text(font, shown, x0 + 31, ry + 4, ready ? Ui.GREEN : Ui.TEXT, false);
            if (!shown.equals(nm) && hov) g.setTooltipForNextFrame(font, Component.literal(nm), mx, my);
            String sub = (ready ? "À rendre" : active ? "En cours" : "Nouvelle") + "  ·  " + kind.glyph + " Niv. " + q.getIntOr("minLevel", 1);
            g.text(font, Ui.fit(sub, lw - 40), x0 + 31, ry + 14, ready ? Ui.GREEN : 0xFF8A7FA0, false);
            click(x0 + 3, ry, lw - 6, rowH - 3, () -> selected = id);
        }
        g.fill(x0 + 8, bottom - 16, x0 + lw - 8, bottom - 15, Ui.LINE);
        g.text(font, "Quêtes accomplies : " + completed, x0 + 8, bottom - 11, Ui.MUTED, false);

        int dx = x0 + lw + 6;
        int dw = left + pw - 8 - dx;
        int dh = bottom - y0;
        Ui.inset(g, dx, y0, dw, dh);
        CompoundTag q = entries.stream().filter(e -> e.getStringOr("id", "").equals(selected)).findFirst().orElse(null);
        if (q == null) return;
        int by = y0 + dh - 24;
        QuestPanel.render(g, q, dx, y0, dw, by - 4, mx, my);
        String id = q.getStringOr("id", "");
        if (q.getBooleanOr("completable", false)) {
            goldButton(g, dx + 6, by, dw - 12, 19, "Rendre la quête", true, 0xFF3A8A4A,
                    () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.COMPLETE, id, npc)));
        } else if (q.getBooleanOr("active", false)) {
            goldButton(g, dx + 6, by, dw - 12, 19, "En cours…", false, () -> {
            });
        } else {
            goldButton(g, dx + 6, by, dw - 12, 19, "Accepter la quête", true,
                    () -> ClientNet.send(new Payloads.QuestAction(Payloads.QuestAction.ACCEPT, id, npc)));
        }
    }
}
