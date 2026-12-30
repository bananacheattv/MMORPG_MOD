package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.*;
import com.mmorpg.competition.ArenaRules;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.*;

public final class ArenaScreen extends MmoScreen {
    @Override protected MenuScreen.Tab navActive() { return MenuScreen.Tab.ARENE; }

    private final CompoundTag data;
    private int refreshTicks;
    @Override public void tick(){super.tick();if(++refreshTicks>=40){refreshTicks=0;action("open","");}}
    public ArenaScreen(CompoundTag data){super("Arènes");this.data=data;}
    @Override protected int designHeight(){return 310;}
    private void action(String action,String kind){var t=new CompoundTag();t.putString("action",action);t.putString("kind",kind);t.putInt("bracket",data.getIntOr("bracket",0));ClientNet.send(new Payloads.SocialAction("arena",t));}
    @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 32, "ARÈNES", "Niveaux " + ArenaRules.range(data.getIntOr("bracket", 0)) + " · capture du cristal");
        boolean queued = data.getBooleanOr("queued", false);
        String qk = data.getStringOr("queueKind", "");
        int cw = (pw - 26) / 2, y = top + 40, ch = ph - 40 - 62;
        for (var kind : ArenaRules.Kind.values()) {
            int x = left + 8 + kind.ordinal() * (cw + 10);
            int color = kind == ArenaRules.Kind.FEU ? 0xFFE87936 : 0xFF65C9DF;
            boolean mine = kind.name().equals(qk), hov = hovered(x, y, cw, ch);
            Ui.rounded(g, x, y, cw, ch, 8, hov ? 0xC0241A38 : 0xB01C1430);
            int coverH = Math.min(78, ch / 2 - 10);
            Ui.cover(g, kind == ArenaRules.Kind.FEU ? "arena_fire_cover" : "arena_dunes_cover", x + 3, y + 3, cw - 6, coverH);
            g.fill(x + 3, y + 3 + coverH - 16, x + cw - 3, y + 3 + coverH, 0x90100818);
            Ui.scaledText(g, kind.label, x + 10, y + coverH - 10, 1.2f, Ui.lighter(color, 0.3f), false);
            String sz = kind.size + " contre " + kind.size;
            int szw = font.width(sz) + 12;
            Ui.rounded(g, x + cw - 10 - szw, y + coverH - 11, szw, 13, 5, Ui.withAlpha(color, 0x50));
            Ui.roundedOutline(g, x + cw - 10 - szw, y + coverH - 11, szw, 13, 5, color);
            g.text(font, sz, x + cw - 4 - szw, y + coverH - 8, 0xFFFFFFFF, false);
            Ui.roundedOutline(g, x, y, cw, ch, 8, mine ? Ui.GOLD : Ui.withAlpha(color, hov ? 0xFF : 0xA0));
            int ty = y + coverH + 10;
            int reg = data.getIntOr(kind.name(), 0), max = kind.size * 2;
            Ui.recapLine(g, x + 10, ty, cw - 20, "Inscrits", reg + " / " + max, Ui.GOLD_LIGHT);
            ty += 11;
            Ui.miniBar(g, x + 10, ty, cw - 20, reg / (float) max, color);
            ty += 9;
            for (String line : new String[]{"Cristal mobile à capturer", "Vous restez sur place", "Départ dès que c'est complet"}) {
                Ui.diamond(g, x + 13, ty + 3, 2, color);
                g.text(font, Ui.fit(line, cw - 30), x + 20, ty, 0xFFD8CFE8, false);
                ty += 11;
            }
            goldButton(g, x + 8, y + ch - 26, cw - 16, 19, mine ? "Inscrit ✓" : "S'inscrire", !queued, mine ? 0xFF3A8A4A : Ui.GOLD, () -> action("join", kind.name()));
        }
        int ry = top + ph - 58;
        String rules = "500 points pour gagner  ·  Cristal : 1 pt / 2 s  ·  Élimination : 10 pts";
        int rw = font.width(rules) + 16;
        Ui.rounded(g, left + pw / 2 - rw / 2, ry, rw, 14, 5, 0xA0120C1E);
        g.centeredText(font, Component.literal(rules), left + pw / 2, ry + 3, Ui.MUTED);
        String status = data.getStringOr("status", "");
        if (!status.isEmpty()) g.centeredText(font, Component.literal(Ui.fit(status, pw - 24)), left + pw / 2, ry + 18, Ui.GOLD);
        int by = top + ph - 26;
        goldButton(g, left + 10, by, 110, 18, "Actualiser", true, 0xFF4A3A6A, () -> action("open", ""));
        goldButton(g, left + pw / 2 - 60, by, 120, 18, "Boutique PvP", true, () -> action("pvp", ""));
        goldButton(g, left + pw - 150, by, 140, 18, "Quitter l'arène / file", queued, 0xFFA03A3A, () -> action("leave", ""));
    }
}
