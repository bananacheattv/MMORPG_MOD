package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.server.WeeklyQuests;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;

import java.util.ArrayList;
import java.util.List;

/** Pancarte des quetes hebdomadaires : trois cartes (facile, difficile, tres difficile) propres au joueur, a accepter puis a remettre ici. */
public class WeeklyQuestScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    private BlockPos pos = BlockPos.ZERO;
    private final List<CompoundTag> tiers = new ArrayList<>();
    private long resetSeconds;
    private int doneCount;
    private final List<CompoundTag> dailies = new ArrayList<>();
    private boolean dailyMode;

    public WeeklyQuestScreen(CompoundTag data) {
        super("Quêtes hebdomadaires");
        receive(data);
    }

    public void receive(CompoundTag data) {
        this.pos = BlockPos.of(data.getLongOr("pos", 0));
        this.resetSeconds = data.getLongOr("reset", 0);
        this.doneCount = data.getIntOr("doneCount", 0);
        tiers.clear();
        ListTag list = data.getListOrEmpty("tiers");
        for (int i = 0; i < list.size(); i++) tiers.add(list.getCompoundOrEmpty(i));
        dailies.clear();
        ListTag dl = data.getListOrEmpty("daily");
        for (int i = 0; i < dl.size(); i++) dailies.add(dl.getCompoundOrEmpty(i));
    }


    @Override
    protected int designHeight(){return 262;}

    public void send(int action, int tier) {
        ClientNet.send(new Payloads.ServiceAction(Payloads.ServiceAction.WEEKLY, action, dailyMode ? tier + 10 : tier, "", 0, pos));
    }

    private static String reset(long s) {
        long d = s / 86400, h = s % 86400 / 3600, m = s % 3600 / 60;
        return d > 0 ? d + " j " + h + " h" : h > 0 ? h + " h " + m + " min" : Math.max(1, m) + " min";
    }

    private static String targetName(CompoundTag o) {
        String type = o.getStringOr("type", "kill"), target = o.getStringOr("target", "*");
        int count = o.getIntOr("count", 1);
        if (type.equals("collect")) {
            var item = net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(net.minecraft.resources.Identifier.parse(target));
            return "Rapporter " + count + " × " + new net.minecraft.world.item.ItemStack(item).getHoverName().getString();
        }
        if (target.equals("boss")) return "Vaincre " + count + " boss";
        return "Vaincre " + count + " monstres";
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
        Ui.panel(g, left, top, pw, ph);
        Ui.headerBand(g, left, top, pw, 34);
        Ui.title(g, left + pw / 2, top + 7, dailyMode ? "QUÊTES QUOTIDIENNES" : "QUÊTES HEBDOMADAIRES", Ui.GOLD_LIGHT);
        int doneDaily = (int) dailies.stream().filter(q -> q.getIntOr("state", 0) == 2).count();
        String sub = dailyMode ? doneDaily + " / 3 terminées · nouvelles quêtes demain" : doneCount + " / 3 terminées · remise à zéro dans " + reset(resetSeconds);
        g.centeredText(font, net.minecraft.network.chat.Component.literal(Ui.fit(sub, pw - 240)), left + pw / 2, top + 21, Ui.MUTED);
        int tx = left + 10;
        tx += Ui.tabPill(g, tx, top + 9, "Hebdo", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.CLOCK), !dailyMode, mouseX, mouseY) + 4;
        int w1 = font.width("Hebdo") + 28;
        click(left + 10, top + 9, w1, 16, () -> dailyMode = false);
        int w2 = Ui.tabPill(g, tx, top + 9, "Jour", new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.SUNFLOWER), dailyMode, mouseX, mouseY);
        final int tx2 = tx;
        click(tx2, top + 9, w2, 16, () -> dailyMode = true);
        // progression de la serie, a droite
        int done = dailyMode ? doneDaily : doneCount;
        int bx = left + pw - 96;
        for (int i = 0; i < 3; i++) {
            boolean on = i < done;
            Ui.rounded(g, bx + i * 28, top + 10, 24, 14, 5, on ? 0xC03A8A4A : 0x80201832);
            Ui.roundedOutline(g, bx + i * 28, top + 10, 24, 14, 5, on ? Ui.GREEN : 0x887D659D);
            Ui.diamond(g, bx + i * 28 + 12, top + 17, 3, on ? 0xFFE8FFE8 : 0xFF5A5070);
        }
        int gap = 6, cw = (pw - 16 - gap * 2) / 3, cy = top + 42, ch = ph - 42 - 34;
        List<CompoundTag> shown = dailyMode ? dailies : tiers;
        for (int i = 0; i < shown.size(); i++) card(g, shown.get(i), left + 8 + i * (cw + gap), cy, cw, ch);
        if (shown.isEmpty()) g.centeredText(font, net.minecraft.network.chat.Component.literal("Aucune quête disponible pour l'instant."), left + pw / 2, cy + ch / 2, Ui.MUTED);
        int by = top + ph - 26;
        goldButton(g, left + pw / 2 - 64, by, 128, 18, "Revenir au jeu", true, this::onClose);
    }

    private void card(GuiGraphicsExtractor g, CompoundTag q, int x, int y, int w, int h) {
        int tier = q.getIntOr("tier", 0), state = q.getIntOr("state", 0);
        int accent = 0xFF000000 | WeeklyQuests.TIER_COLOR[Math.clamp(tier, 0, 2)];
        boolean complete = q.getBooleanOr("completable", false);
        boolean hov = hovered(x, y, w, h);
        Ui.rounded(g, x, y, w, h, 8, state == 2 ? 0xB0183020 : hov ? 0xC0241A38 : 0xB01C1430);
        Ui.rounded(g, x + 1, y + 1, w - 2, 30, 8, Ui.withAlpha(accent, 0x50));
        Ui.roundedOutline(g, x, y, w, h, 8, state == 2 ? Ui.GREEN : Ui.withAlpha(accent, hov ? 0xFF : 0xC0));
        Ui.scaledText(g, Ui.fit(q.getStringOr("tierName", ""), (int) ((w - 12) / 1.1f)), x + w / 2f, y + 5, 1.1f, Ui.lighter(accent, 0.45f), true);
        for (int s = 0; s <= tier; s++) Ui.diamond(g, x + w / 2 - tier * 6 + s * 12, y + 22, 3, Ui.GOLD_LIGHT);
        if (state == 2) {
            String t = "Terminée";
            int tw = font.width(t) + 10;
            Ui.rounded(g, x + w - tw - 5, y + 35, tw, 12, 5, 0x603A8A4A);
            g.text(font, t, x + w - tw, y + 37, Ui.GREEN, false);
        } else if (state == 1) {
            String t = complete ? "À remettre" : "En cours";
            int tw = font.width(t) + 10;
            int c = complete ? Ui.GREEN : Ui.GOLD;
            Ui.rounded(g, x + w - tw - 5, y + 35, tw, 12, 5, Ui.withAlpha(c, 0x30));
            Ui.roundedOutline(g, x + w - tw - 5, y + 35, tw, 12, 5, c);
            g.text(font, t, x + w - tw, y + 37, c, false);
        }
        int ty = y + 37;
        var nameLines = font.split(net.minecraft.network.chat.FormattedText.of(q.getStringOr("name", "")), w - (state == 0 ? 14 : 80));
        for (int i = 0; i < Math.min(2, nameLines.size()); i++) {
            g.text(font, nameLines.get(i), x + 7, ty, Ui.GOLD_LIGHT, false);
            ty += 10;
        }
        ty += 4;
        boolean compact = h < 170;
        int rewardH = compact ? 50 : 76;
        g.enableScissor(x + 1, ty, x + w - 1, y + h - rewardH);
        ListTag objs = q.getListOrEmpty("objectives");
        for (int i = 0; i < objs.size(); i++) {
            CompoundTag o = objs.getCompoundOrEmpty(i);
            int count = o.getIntOr("count", 1), prog = state == 1 ? o.getIntOr("progress", 0) : state == 2 ? count : 0;
            boolean ok = prog >= count;
            if (!compact) ty += Ui.wrap(g, targetName(o), x + 7, ty, w - 14, ok ? Ui.GREEN : 0xFFD8CFE8) + 2;
            float f = Math.min(1f, prog / (float) count);
            Ui.rounded(g, x + 7, ty, w - 14, 10, 4, 0xA0100B20);
            int fw = Math.round((w - 14) * f);
            if (fw > 2) Ui.rounded(g, x + 7, ty, fw, 10, 4, ok ? 0xFF3FAA5A : accent);
            g.centeredText(font, net.minecraft.network.chat.Component.literal(prog + " / " + count), x + w / 2, ty + 1, 0xFFFFFFFF);
            ty += compact ? 13 : 16;
        }
        g.disableScissor();
        CompoundTag rw = q.getCompoundOrEmpty("rewards");
        int ry = y + h - rewardH + 2;
        g.fill(x + 8, ry - 3, x + w - 8, ry - 2, Ui.withAlpha(accent, 0x60));
        if (!compact) {
            Ui.squareArt(g, "weekly_reward_chest", 256, x + w - 38, ry + 2, 32);
            g.text(font, "Récompenses", x + 7, ry + 1, Ui.GOLD, false);
            ry += 12;
        }
        int rx = x + 7;
        String gt = Ui.gold(rw.getLongOr("gold", 0));
        int gw = font.width(gt) + 22;
        Ui.rounded(g, rx, ry, gw, 14, 5, 0x60402A10);
        Ui.roundedOutline(g, rx, ry, gw, 14, 5, Ui.GOLD);
        Ui.coin(g, rx + 3, ry + 2, 10);
        g.text(font, gt, rx + 16, ry + 3, Ui.GOLD_LIGHT, false);
        rx += gw + 4;
        String xt = Ui.gold(rw.getLongOr("xp", 0)) + " XP";
        int xw = font.width(xt) + 10;
        if (rx + xw < x + w - (compact ? 5 : 40)) {
            Ui.rounded(g, rx, ry, xw, 14, 5, 0x60402060);
            Ui.roundedOutline(g, rx, ry, xw, 14, 5, 0xFFC080FF);
            g.text(font, xt, rx + 5, ry + 3, 0xFFD8A8FF, false);
        }
        ListTag items = rw.getListOrEmpty("items");
        int iy = ry + 17;
        for (int i = 0; i < items.size() && 7 + i * 21 + 18 <= w - (compact ? 5 : 40); i++) {
            CompoundTag it = items.getCompoundOrEmpty(i);
            var item = net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(net.minecraft.resources.Identifier.parse(it.getStringOr("item", "minecraft:air")));
            var stack = new net.minecraft.world.item.ItemStack(item, it.getIntOr("count", 1));
            if (iy + 18 > y + h - 20) break;
            Ui.rarityBox(g, stack, x + 7 + i * 21, iy, 18);
            g.itemDecorations(font, stack, x + 8 + i * 21, iy + 1);
            if (hovered(x + 7 + i * 21, iy, 18, 18)) g.setTooltipForNextFrame(font, stack, mouseX, mouseY);
        }
        int by = y + h - 20;
        if (state == 2) {
            goldButton(g, x + 6, by, w - 12, 15, "Terminée", false, () -> { });
        } else if (state == 0) {
            goldButton(g, x + 6, by, w - 12, 15, "Accepter", true, () -> send(WeeklyQuests.ACT_ACCEPT, tier));
        } else {
            int half = (w - 16) / 2;
            goldButton(g, x + 6, by, w - 12 - half - 4, 15, "Remettre", complete, 0xFF3A8A4A, () -> send(WeeklyQuests.ACT_CLAIM, tier));
            goldButton(g, x + w - 6 - half, by, half, 15, "Abandonner", true, 0xFF6A3040, () -> send(WeeklyQuests.ACT_ABANDON, tier));
        }
    }
}
