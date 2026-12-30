package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.*;
import com.mmorpg.network.Payloads;
import com.mmorpg.social.FriendService;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;

/** Liste d'amis : statuts, demandes en attente, ajout par pseudo. */
public final class FriendsScreen extends MmoScreen {
    private final CompoundTag data;
    private EditBox name;
    private int page;

    public FriendsScreen(CompoundTag data) { super("Amis"); this.data = data; }

    @Override protected MenuScreen.Tab navActive() { return MenuScreen.Tab.AMIS; }

    @Override protected int designHeight() { return 232; }

    @Override protected void init() {
        super.init();
        name = new EditBox(font, left, top, 100, 10, Component.literal("Pseudo"));
        name.setMaxLength(32);
        name.setHint(Component.literal("Pseudo du joueur").withColor(0xFF8A7FA0));
        addRenderableWidget(name);
    }

    private void send(String action, java.util.function.Consumer<CompoundTag> fill) {
        var t = new CompoundTag(); t.putString("action", action); fill.accept(t);
        ClientNet.send(new Payloads.SocialAction("friends", t));
    }

    private static String label(String state) {
        return switch (state) { case "EN_LIGNE" -> "En ligne"; case "OCCUPE" -> "Occupé"; case "ABSENT" -> "Absent"; case "INVISIBLE" -> "Invisible"; default -> "Hors ligne"; };
    }
    private static int color(String state) {
        return switch (state) { case "EN_LIGNE" -> 0xFF3FB868; case "OCCUPE" -> 0xFFC8363E; case "ABSENT" -> 0xFFE6B83A; default -> 0xFF6A6478; };
    }

    @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        Ui.panel(g, left, top, pw, ph);
        var friends = data.getListOrEmpty("friends");
        int online = 0;
        for (int i = 0; i < friends.size(); i++) if (!friends.getCompoundOrEmpty(i).getStringOr("state", "HORS_LIGNE").equals("HORS_LIGNE")) online++;
        Ui.screenHeader(g, left, top, pw, 30, "AMIS", online + " en ligne sur " + friends.size());
        int y0 = top + 38, bottom = top + ph - 8;
        int rw = Math.min(170, pw * 2 / 5), lw = pw - 16 - rw - 6, lx = left + 8, rx = lx + lw + 6;
        // --- liste d'amis
        Ui.inset(g, lx, y0, lw, bottom - y0);
        Ui.header(g, lx + 6, y0 + 6, lw - 12, "MES AMIS");
        int rh = 24, ly = y0 + 20;
        int rows = Math.max(1, (bottom - 24 - ly) / rh);
        var fmt = java.time.format.DateTimeFormatter.ofPattern("dd/MM HH:mm").withZone(java.time.ZoneId.systemDefault());
        for (int i = 0; i < rows && page * rows + i < friends.size(); i++) {
            var f = friends.getCompoundOrEmpty(page * rows + i);
            String id = f.getStringOr("id", ""), state = f.getStringOr("state", "HORS_LIGNE");
            int ry = ly + i * rh, rxx = lx + 4, rww = lw - 8;
            boolean off = state.equals("HORS_LIGNE"), hov = hovered(rxx, ry, rww, rh - 3);
            Ui.rounded(g, rxx, ry, rww, rh - 3, 5, hov ? 0xC02C1F42 : off ? 0x50221738 : 0x80221738);
            int c = color(state);
            g.fill(rxx + 1, ry + 4, rxx + 3, ry + rh - 7, c);
            Ui.itemBox(g, font, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.PLAYER_HEAD), rxx + 6, ry + 2, rh - 7);
            Ui.rounded(g, rxx + rh - 6, ry + rh - 11, 7, 7, 3, c);
            Ui.roundedOutline(g, rxx + rh - 6, ry + rh - 11, 7, 7, 3, 0xFF120C1E);
            long seen = f.getLongOr("seen", 0);
            String info = label(state) + (off && seen > 0 ? " · vu le " + fmt.format(java.time.Instant.ofEpochMilli(seen)) : "");
            g.text(font, Ui.fit(f.getStringOr("name", "?"), rww - 100), rxx + rh + 6, ry + 3, off ? Ui.MUTED : Ui.TEXT, false);
            g.text(font, Ui.fit(info, rww - 100), rxx + rh + 6, ry + 12, Ui.withAlpha(c, 0xFF), false);
            button(g, rxx + rww - 62, ry + 3, 58, 15, "Retirer", true, 0xFF9A4A3A, () -> send("remove", t -> t.putString("id", id)));
        }
        if (friends.isEmpty()) {
            Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.PLAYER_HEAD), lx + lw / 2 - 8, y0 + 50, 16);
            g.centeredText(font, Component.literal("Aucun ami pour l’instant."), lx + lw / 2, y0 + 72, Ui.MUTED);
        }
        button(g, lx + 4, bottom - 20, 22, 14, "‹", page > 0, 0xFF6A5A9A, () -> page--);
        String st = data.getStringOr("status", "");
        g.centeredText(font, Component.literal(Ui.fit(st.isEmpty() ? "Page " + (page + 1) : st, lw - 70)), lx + lw / 2, bottom - 17, st.isEmpty() ? Ui.MUTED : 0xFFFFB070);
        button(g, lx + lw - 26, bottom - 20, 22, 14, "›", (page + 1) * rows < friends.size(), 0xFF6A5A9A, () -> page++);
        // --- colonne droite : statut, ajout, demandes
        String mine = data.getStringOr("mine", "EN_LIGNE");
        int sh = 20 + FriendService.STATUS.size() * 16 + 4;
        Ui.inset(g, rx, y0, rw, sh);
        Ui.header(g, rx + 6, y0 + 6, rw - 12, "MON STATUT");
        for (int i = 0; i < FriendService.STATUS.size(); i++) {
            String s = FriendService.STATUS.get(i);
            int by = y0 + 19 + i * 16;
            boolean on = mine.equals(s), hov = hovered(rx + 4, by, rw - 8, 15);
            if (on || hov) Ui.rounded(g, rx + 4, by, rw - 8, 15, 5, on ? 0xD0382550 : 0x902C1F42);
            if (on) Ui.roundedOutline(g, rx + 4, by, rw - 8, 15, 5, Ui.GOLD);
            Ui.rounded(g, rx + 10, by + 4, 7, 7, 3, color(s));
            g.text(font, label(s), rx + 22, by + 4, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(rx + 4, by, rw - 8, 15, () -> send("status", t -> t.putString("value", s)));
        }
        int ay = y0 + sh + 6;
        Ui.inset(g, rx, ay, rw, 58);
        Ui.header(g, rx + 6, ay + 6, rw - 12, "AJOUTER UN AMI");
        inputFrame(g, name, rx + 6, ay + 18, rw - 12, null);
        goldButton(g, rx + 6, ay + 39, rw - 12, 15, "Envoyer la demande", !name.getValue().isBlank(), () -> send("add", t -> t.putString("name", name.getValue())));
        var requests = data.getListOrEmpty("requests");
        int qy = ay + 64;
        Ui.inset(g, rx, qy, rw, bottom - qy);
        Ui.header(g, rx + 6, qy + 6, rw - 12, "DEMANDES  " + requests.size());
        int y = qy + 19;
        for (int i = 0; i < requests.size() && y + 34 <= bottom; i++) {
            var r = requests.getCompoundOrEmpty(i);
            String id = r.getStringOr("id", "");
            Ui.rounded(g, rx + 4, y, rw - 8, 32, 5, 0x80221738);
            g.text(font, Ui.fit(r.getStringOr("name", "?"), rw - 16), rx + 9, y + 3, Ui.GOLD_LIGHT, false);
            int bw = (rw - 19) / 2;
            goldButton(g, rx + 8, y + 14, bw, 14, "Accepter", true, 0xFF3AA05A, () -> send("accept", t -> t.putString("id", id)));
            button(g, rx + 11 + bw, y + 14, bw, 14, "Refuser", true, 0xFF9A4A3A, () -> send("decline", t -> t.putString("id", id)));
            y += 35;
        }
        if (requests.isEmpty()) g.text(font, "Aucune demande.", rx + 8, qy + 22, 0xFF6E6486, false);
    }
}
