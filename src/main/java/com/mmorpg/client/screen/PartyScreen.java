package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.rpg.PlayerClass;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;

/** Gestion du groupe : membres, invitations, chef, exclusion. */
public class PartyScreen extends MenuScreen {
    @Override protected String backdrop() { return "group_banner"; }
    private EditBox nameBox;

    public PartyScreen() {
        super(Tab.GROUPE);
    }

    @Override
    protected void init() {
        super.init();
        nameBox = new EditBox(this.font, left, top, 100, 10, Component.literal("Joueur"));
        nameBox.setHint(Component.literal("Pseudo du joueur").withColor(0xFF8A7FA0));
        nameBox.setMaxLength(16);
        this.addRenderableWidget(nameBox);
    }

    @Override
    protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        CompoundTag party = ClientData.party;
        ListTag members = party.getListOrEmpty("members");
        boolean isLeader = party.getBooleanOr("isLeader", false);
        String myName = Minecraft.getInstance().player != null ? Minecraft.getInstance().player.getName().getString() : "";
        int y0 = contentTop, bottom = top + ph - 8;
        int rw = Math.min(170, pw * 32 / 100), lx = left + 8, lw = pw - 16 - rw - 6, rx = lx + lw + 6;
        // --- membres
        Ui.inset(g, lx, y0, lw, bottom - y0);
        String head = members.isEmpty() ? "AUCUN GROUPE" : "MON GROUPE  " + members.size() + " / 5";
        Ui.header(g, lx + 6, y0 + 6, lw - 12, head);
        int ty = y0 + 20;
        String invite = party.getStringOr("invite", "");
        if (!invite.isEmpty()) {
            Ui.rounded(g, lx + 4, ty, lw - 8, 24, 6, 0x80203048);
            Ui.roundedOutline(g, lx + 4, ty, lw - 8, 24, 6, 0xFF62A8FF);
            g.text(font, Ui.fit(invite + " vous invite dans son groupe", lw - 150), lx + 10, ty + 8, Ui.TEXT, false);
            goldButton(g, lx + lw - 134, ty + 4, 62, 16, "Accepter", true, 0xFF3AA05A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.ACCEPT, "")));
            button(g, lx + lw - 68, ty + 4, 60, 16, "Refuser", true, 0xFF9A4A3A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.DECLINE, "")));
            ty += 28;
        }
        int footer = members.isEmpty() ? 0 : 24;
        int slotH = Math.max(26, Math.min(36, (bottom - footer - 4 - ty) / 5));
        for (int i = 0; i < 5; i++) {
            int ry = ty + i * slotH, sx = lx + 4, sw = lw - 8, sh = slotH - 3;
            if (i >= members.size()) {
                Ui.rounded(g, sx, ry, sw, sh, 6, 0x40150F22);
                Ui.roundedOutline(g, sx, ry, sw, sh, 6, 0xFF2A2438);
                Ui.diamond(g, sx + 14, ry + sh / 2, 3, 0xFF3A3346);
                g.text(font, members.isEmpty() && i == 0 ? "Invitez un joueur pour former un groupe" : "Place libre", sx + 26, ry + (sh - 8) / 2, 0xFF6E6486, false);
                continue;
            }
            CompoundTag m = members.getCompoundOrEmpty(i);
            boolean online = m.getBooleanOr("online", false), leader = m.getBooleanOr("leader", false);
            String name = m.getStringOr("name", "Hors ligne");
            PlayerClass cls = PlayerClass.byId(m.getIntOr("class", 0));
            int c = online ? cls.color : 0xFF505050;
            Ui.rounded(g, sx, ry, sw, sh, 6, 0xB5221738);
            Ui.roundedOutline(g, sx, ry, sw, sh, 6, Ui.withAlpha(c, 0xB0));
            g.fill(sx + 1, ry + 4, sx + 3, ry + sh - 4, c);
            int ib = sh - 6;
            Ui.rounded(g, sx + 6, ry + 3, ib, ib, 5, 0xFF2C2440);
            if (online && cls != PlayerClass.NONE) Ui.icon(g, Ui.classIcon(cls.id(), false), sx + 7, ry + 4, ib - 2, 32);
            int nx = sx + ib + 12;
            g.text(font, (leader ? "♛ " : "") + name + (name.equals(myName) ? " (vous)" : ""), nx, ry + 4, leader ? Ui.GOLD_LIGHT : Ui.TEXT, true);
            if (online) {
                int barW = Math.min(110, sw / 4), bx = sx + sw - barW - (isLeader && !name.equals(myName) ? 72 : 10);
                String lv = "Niv. " + m.getIntOr("level", 1) + " · " + cls.title(m.getIntOr("level", 1));
                g.text(font, Ui.fit(lv, bx - nx - 8), nx, ry + sh - 12, cls.color, false);
                Ui.bar(g, bx, ry + 6, barW, 6, m.getFloatOr("hp", 1), 0xFFE84848, 0xFF801818, null);
                Ui.bar(g, bx, ry + sh - 11, barW, 5, m.getFloatOr("mana", 1), 0xFF4C90FF, 0xFF1A3A90, null);
            } else g.text(font, "Hors ligne", nx, ry + sh - 12, 0xFF6E6486, false);
            if (isLeader && !name.equals(myName) && online) {
                button(g, sx + sw - 62, ry + 3, 56, (sh - 9) / 2, "Nommer chef", true, 0xFFE2B85A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.PROMOTE, name)));
                button(g, sx + sw - 62, ry + 6 + (sh - 9) / 2, 56, (sh - 9) / 2, "Exclure", true, 0xFFC04A3A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.KICK, name)));
            }
        }
        if (!members.isEmpty()) {
            button(g, lx + 4, bottom - 21, 120, 16, "Quitter le groupe", true, 0xFFC04A3A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.LEAVE, "")));
            g.text(font, "/g <message> : chat de groupe", lx + 132, bottom - 17, 0xFF8A7FA0, false);
        }
        // --- inviter
        boolean canInvite = members.isEmpty() || (isLeader && members.size() < 5);
        Ui.inset(g, rx, y0, rw, 60);
        Ui.header(g, rx + 6, y0 + 6, rw - 12, "INVITER");
        inputFrame(g, nameBox, rx + 6, y0 + 18, rw - 12, null);
        goldButton(g, rx + 6, y0 + 40, rw - 12, 15, "Envoyer l'invitation", canInvite && !nameBox.getValue().isBlank(), () -> {
            String n = nameBox.getValue().strip();
            if (!n.isEmpty()) {
                ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.INVITE, n));
                nameBox.setValue("");
            }
        });
        int py = y0 + 66;
        Ui.inset(g, rx, py, rw, bottom - py);
        Ui.header(g, rx + 6, py + 6, rw - 12, "À PROXIMITÉ");
        py += 20;
        Minecraft mc = Minecraft.getInstance();
        int shown = 0;
        if (mc.level != null && mc.player != null) {
            for (var p : mc.level.players()) {
                if (p == mc.player || p.distanceToSqr(mc.player) > 48 * 48 || py + 18 > bottom) continue;
                String n = p.getName().getString();
                boolean inParty = false;
                for (int i = 0; i < members.size(); i++) if (n.equals(members.getCompoundOrEmpty(i).getStringOr("name", ""))) inParty = true;
                if (inParty) continue;
                Ui.rounded(g, rx + 4, py, rw - 8, 17, 5, 0x70221738);
                g.text(font, Ui.fit(n, rw - 70), rx + 9, py + 5, Ui.TEXT, false);
                button(g, rx + rw - 58, py + 1, 52, 15, "+ Inviter", canInvite, 0xFF3AA05A, () -> ClientNet.send(new Payloads.PartyAction(Payloads.PartyAction.INVITE, n)));
                py += 19;
                shown++;
            }
        }
        if (shown == 0) g.text(font, "Personne autour de vous.", rx + 8, py + 2, 0xFF6E6486, false);
        if (members.isEmpty() && bottom - py > 60) {
            Ui.wrap(g, "Un groupe partage l'expérience (+10 % par membre) et la progression des quêtes ; ses membres ne peuvent pas se blesser.", rx + 8, bottom - 44, rw - 16, 0xFF8A7FA0);
        }
    }
}
