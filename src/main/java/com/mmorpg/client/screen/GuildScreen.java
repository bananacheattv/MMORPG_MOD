package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.*;
import com.mmorpg.guild.*;
import com.mmorpg.network.Payloads;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.*;

/**
 * Guilde (style hotel des ventes) : onglets en colonne a gauche avec icones, contenu en cartes a droite.
 * Dans le menu et chez Elyra : resume en lecture seule ; toutes les options se font dans le hall.
 */
public final class GuildScreen extends MmoScreen {
    @Override protected MenuScreen.Tab navActive() { return MenuScreen.Tab.GUILDE; }
    /** Barre d'onglets du menu : seulement pour le résumé en lecture seule ; dans le hall et chez Élyra l'écran est une interface de lieu. */
    @Override protected boolean hasNav() { return "menu".equals(place()) && super.hasNav(); }
    private String place() { return data == null ? "hall" : data.getStringOr("place", "hall"); }

    @Override protected String backdrop() { return "guild_hall_header"; }
    @Override protected int designHeight() { return 320; }

    private static final String[] TABS = {"Guilde", "Membres", "Banque", "Boutique", "Quêtes", "Yggdrasil", "Trophées", "Buffs", "Journal", "Identité"};
    private static final net.minecraft.world.item.Item[] TAB_ICONS = {Items.BELL, Items.PLAYER_HEAD, Items.GOLD_INGOT, Items.EMERALD, Items.WRITABLE_BOOK,
            Items.OAK_SAPLING, Items.GOLDEN_HELMET, Items.BLAZE_POWDER, Items.BOOK, Items.SHIELD};

    private final CompoundTag data;
    private final GuildStore.Guild guild;
    private final UUID self;
    private int tab, page, boss;
    private UUID selected;
    private EditBox name, amount, motto, confirmation, notice;
    private int view;

    public void showTab(int value) { tab = Math.clamp(value, 0, 9); page = 0; }

    public GuildScreen(CompoundTag data) {
        super("Guilde");
        this.data = data;
        String json = data.getStringOr("guild", "");
        guild = json.isEmpty() ? null : new com.google.gson.Gson().fromJson(json, GuildStore.Guild.class);
        self = UUID.fromString(data.getStringOr("self", new UUID(0, 0).toString()));
        boss = guild == null ? 0 : guild.level - 1;
        showTab(data.getIntOr("tab", 0));
    }

    private EditBox field(int max, String value, String hint) {
        var f = new EditBox(font, left, top, 100, 10, Component.literal(hint));
        f.setBordered(false);
        f.setMaxLength(max);
        f.setValue(value);
        f.setHint(Component.literal(hint).withColor(0xFF8A7FA0));
        addRenderableWidget(f);
        return f;
    }

    @Override
    protected void init() {
        super.init();
        name = field(28, "", "Nom de la guilde");
        amount = field(10, "1000", "Montant");
        amount.setTextColor(0xFFFFD040);
        motto = field(120, guild == null ? "" : guild.motto, "Devise de la guilde");
        confirmation = field(28, "", "Nom exact de la guilde");
        notice = field(200, "", "Message du jour ou annonce à épingler");
    }

    private void send(String action, java.util.function.Consumer<CompoundTag> fill) {
        var t = new CompoundTag();
        t.putString("action", action);
        fill.accept(t);
        ClientNet.send(new Payloads.SocialAction("guild", t));
    }

    private void send(String action) { send(action, t -> { }); }
    private boolean chief() { return guild != null && guild.members.get(self).rank.equals("CHEF"); }
    private boolean officer() { return guild != null && !guild.members.get(self).rank.equals("MEMBRE"); }

    private static int rankColor(String rank) {
        return switch (rank) {
            case "CHEF" -> Ui.GOLD;
            case "OFFICIER" -> 0xFF62A8FF;
            default -> 0xFFB9ABCF;
        };
    }

    private static String rankLabel(String rank) {
        return switch (rank) {
            case "CHEF" -> "Chef";
            case "OFFICIER" -> "Officier";
            default -> "Membre";
        };
    }

    /** Petit blason (couleur, emblème) dessine dans une boite. */
    private void crest(GuiGraphicsExtractor g, int x, int y, int cell) {
        Ui.rounded(g, x - 2, y - 2, 7 * cell + 4, 5 * cell + 4, 3, 0xFF000000);
        g.fill(x, y, x + 7 * cell, y + 5 * cell, GuildCrest.argb(guild.banner));
        for (int cx = -3; cx <= 3; cx++)
            for (int cy = 0; cy <= 4; cy++)
                if (GuildCrest.shape(guild.bannerPattern, cx, cy))
                    g.fill(x + (cx + 3) * cell, y + (4 - cy) * cell, x + (cx + 3) * cell + cell, y + (4 - cy) * cell + cell, GuildCrest.argb(guild.banner2));
        Ui.roundedOutline(g, x - 2, y - 2, 7 * cell + 4, 5 * cell + 4, 3, Ui.GOLD);
    }

    // ------------------------------------------------------------------ cadre

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        Ui.panel(g, left, top, pw, ph);
        for (var f : List.of(name, amount, motto, confirmation, notice)) { f.visible = false; f.active = false; }
        String place = place();
        int bandTop = top + (hasNav() ? bandHeight() : 0);
        Ui.headerBand(g, left, bandTop, pw, 34);
        if (guild != null) {
            crest(g, left + 12, bandTop + 8, 3);
            Ui.title(g, left + pw / 2, bandTop + 7, guild.name.toUpperCase(Locale.ROOT), Ui.GOLD_LIGHT);
            var me = guild.members.get(self);
            g.centeredText(font, Component.literal("Niveau " + guild.level + " / 10 · " + guild.members.size() + " / 50 membres · " + (me == null ? "—" : rankLabel(me.rank))),
                    left + pw / 2, bandTop + 19, Ui.MUTED);
            int cx = Ui.walletChip(g, guild.gold, left + pw - 8, bandTop + 8);
            g.text(font, "Banque", cx - 4 - font.width("Banque"), bandTop + 13, 0xFF8A7FA0, false);
        } else Ui.title(g, left + pw / 2, bandTop + 12, "GUILDES", Ui.GOLD_LIGHT);
        int y0 = bandTop + 42, bottom = top + ph - 8;
        if (place.equals("menu")) { summary(g, false, y0, bottom); return; }
        if (place.equals("keeper") && guild != null) { summary(g, true, y0, bottom); return; }
        if (guild == null) { noGuild(g, y0, bottom); return; }
        // colonne d'onglets
        int sbW = 104, sx = left + 8;
        Ui.inset(g, sx, y0, sbW, bottom - y0);
        int ry = y0 + 5;
        for (int i = 0; i < TABS.length; i++) {
            final int n = i;
            boolean on = tab == i, hov = hovered(sx + 3, ry, sbW - 6, 17);
            if (on || hov) Ui.rounded(g, sx + 3, ry, sbW - 6, 17, 5, on ? 0xD0382550 : 0x902C1F42);
            if (on) g.fill(sx + 3, ry + 3, sx + 5, ry + 14, Ui.GOLD);
            Ui.smallItem(g, new ItemStack(TAB_ICONS[i]), sx + 8, ry + 2, 12);
            g.text(font, TABS[i], sx + 24, ry + 5, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(sx + 3, ry, sbW - 6, 17, () -> { tab = n; page = 0; view = 0; });
            ry += 18;
        }
        int byy = bottom - 40;
        if (byy > ry + 4) {
            button(g, sx + 5, byy, sbW - 10, 15, "Actualiser", true, 0xFF6A5A9A, () -> send("open"));
            button(g, sx + 5, byy + 18, sbW - 10, 15, "Fermer", true, 0xFF9A4A3A, this::onClose);
        }
        int cx = sx + sbW + 6, cw = left + pw - 8 - cx;
        String status = data.getStringOr("status", "");
        int cb = status.isEmpty() ? bottom : bottom - 14;
        switch (tab) {
            case 0 -> home(g, cx, y0, cw, cb);
            case 1 -> members(g, cx, y0, cw, cb);
            case 2 -> bank(g, cx, y0, cw, cb);
            case 3 -> shop(g, cx, y0, cw, cb);
            case 4 -> quests(g, cx, y0, cw, cb);
            case 5 -> tree(g, cx, y0, cw, cb);
            case 6 -> trophies(g, cx, y0, cw, cb);
            case 7 -> buffs(g, cx, y0, cw, cb);
            case 9 -> identity(g, cx, y0, cw, cb);
            default -> history(g, cx, y0, cw, cb);
        }
        if (!status.isEmpty()) g.text(font, Ui.fit(status, cw - 8), cx + 4, bottom - 9, 0xFFFFB070, false);
    }

    /** Carte de contenu (fond, filet d'accent en haut) avec titre de section. */
    private void card(GuiGraphicsExtractor g, int x, int y, int w, int h, String title) {
        Ui.rounded(g, x, y, w, h, 7, 0xB5221738);
        Ui.roundedOutline(g, x, y, w, h, 7, 0x887D659D);
        if (title != null) Ui.header(g, x + 6, y + 6, w - 12, title);
    }

    // ------------------------------------------------------------------ resume et sans guilde

    /** Résumé en lecture seule : les options de guilde se font dans le hall. */
    private void summary(GuiGraphicsExtractor g, boolean keeper, int y0, int bottom) {
        if (guild == null) { noGuild(g, y0, bottom); return; }
        int x = left + 8, w = pw - 16, half = (w - 6) / 2;
        var me = guild.members.get(self);
        card(g, x, y0, half, 62, "MA GUILDE");
        Ui.recapLine(g, x + 8, y0 + 20, half - 16, "Rang", me == null ? "—" : rankLabel(me.rank), me == null ? Ui.TEXT : rankColor(me.rank));
        Ui.recapLine(g, x + 8, y0 + 32, half - 16, "Membres", guild.members.size() + " / 50", Ui.TEXT);
        Ui.recapLine(g, x + 8, y0 + 44, half - 16, "Banque", Ui.gold(guild.gold) + " or", 0xFFFFD040);
        card(g, x + half + 6, y0, w - half - 6, 62, "YGGDRASIL");
        long need = Yggdrasil.xpRequired(guild.level);
        Ui.recapLine(g, x + half + 14, y0 + 20, w - half - 22, "Niveau", guild.level + " / 10", Ui.GOLD_LIGHT);
        Ui.bar(g, x + half + 14, y0 + 36, w - half - 22, 9, guild.level >= 10 ? 1f : Math.min(1f, guild.xp / (float) Math.max(1, need)), 0xFF7CE08A, 0, guild.level >= 10 ? "Niveau max" : Ui.gold(guild.xp) + " / " + Ui.gold(need));
        int ty = y0 + 72;
        card(g, x, ty, w, 48, null);
        Ui.wrap(g, keeper ? "Toutes les options de guilde (membres, rangs, banque, quêtes, boss, améliorations) se font dans ton hall."
                : "Rendez-vous au hall de guilde : membres, rangs, banque, quêtes, boss et améliorations s’y gèrent. Élyra, au hub, t’y conduit.", x + 8, ty + 8, w - 16, Ui.GOLD_LIGHT);
        goldButton(g, x, ty + 56, w, 20, "Aller au hall de guilde", true, () -> { send("hall"); onClose(); });
    }

    private void noGuild(GuiGraphicsExtractor g, int y0, int bottom) {
        int x = left + 8, w = pw - 16;
        card(g, x, y0, w, 64, "FONDER UNE GUILDE");
        inputFrame(g, name, x + 8, y0 + 20, w - 150, null);
        goldButton(g, x + w - 136, y0 + 20, 128, 18, "Fonder ma guilde", !name.getValue().isBlank(), () -> send("create", t -> t.putString("name", name.getValue())));
        g.text(font, "Crée une guilde ou accepte une invitation ci-dessous.", x + 8, y0 + 46, 0xFF8A7FA0, false);
        int iy = y0 + 72;
        Ui.inset(g, x, iy, w, bottom - iy);
        var invites = data.getListOrEmpty("invites");
        Ui.header(g, x + 6, iy + 6, w - 12, "INVITATIONS  " + invites.size());
        int rows = Math.max(1, (bottom - iy - 22) / 24);
        if (invites.isEmpty()) g.centeredText(font, Component.literal("Aucune invitation pour le moment."), x + w / 2, iy + 34, Ui.MUTED);
        for (int i = 0; i < rows && i + page * rows < invites.size(); i++) {
            var invite = invites.getCompoundOrEmpty(i + page * rows);
            int y = iy + 20 + i * 24;
            String id = invite.getStringOr("id", "");
            Ui.rounded(g, x + 4, y, w - 8, 21, 5, 0x70221738);
            Ui.smallItem(g, new ItemStack(Items.NAME_TAG), x + 9, y + 3, 14);
            g.text(font, invite.getStringOr("name", ""), x + 28, y + 7, Ui.TEXT, false);
            goldButton(g, x + w - 150, y + 2, 70, 17, "Accepter", true, 0xFF3AA05A, () -> send("accept", t -> t.putString("target", id)));
            button(g, x + w - 76, y + 2, 68, 17, "Refuser", true, 0xFF9A4A3A, () -> send("decline", t -> t.putString("target", id)));
        }
    }

    // ------------------------------------------------------------------ onglets

    private void home(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        int half = (w - 6) / 2;
        long need = Yggdrasil.xpRequired(guild.level);
        card(g, x, y0, half, 56, "APERÇU");
        Ui.recapLine(g, x + 8, y0 + 20, half - 16, "Membres", guild.members.size() + " / 50", Ui.TEXT);
        Ui.recapLine(g, x + 8, y0 + 31, half - 16, "Quêtes accomplies", Integer.toString(guild.questsDone), Ui.TEXT);
        Ui.bar(g, x + 8, y0 + 43, half - 16, 8, guild.level >= 10 ? 1f : Math.min(1f, guild.xp / (float) Math.max(1, need)), 0xFF7CE08A, 0, null);
        card(g, x + half + 6, y0, w - half - 6, 56, "DEVISE");
        int mx = x + half + 14, mw = w - half - 22;
        if (officer()) {
            inputFrame(g, motto, mx, y0 + 18, mw, null);
            button(g, mx, y0 + 39, mw, 13, "Enregistrer la devise", true, 0xFFE2B85A, () -> send("motto", t -> t.putString("text", motto.getValue())));
        } else Ui.wrap(g, guild.motto.isEmpty() ? "—" : "« " + guild.motto + " »", mx, y0 + 20, mw, 0xFFD8CFE8);
        int ny = y0 + 62;
        int nh = Math.min(bottom - ny - 50, 120);
        card(g, x, ny, w, nh, "MESSAGE DU JOUR ET ANNONCES");
        int ly = ny + 20;
        Ui.rounded(g, x + 8, ly, w - 16, 16, 5, 0x60382550);
        Ui.diamond(g, x + 14, ly + 8, 2, Ui.GOLD);
        g.text(font, Ui.fit(guild.motd.isEmpty() ? "Aucun message du jour." : guild.motd, w - 34), x + 22, ly + 4, guild.motd.isEmpty() ? 0xFF6E6486 : Ui.GOLD_LIGHT, false);
        ly += 20;
        for (int i = 0; i < guild.pins.size(); i++) {
            final int index = i;
            g.text(font, Ui.fit("• " + guild.pins.get(i), w - 46), x + 10, ly + 2, Ui.TEXT, false);
            if (officer()) button(g, x + w - 26, ly, 18, 12, "×", true, 0xFF9A4A3A, () -> send("unpin", t -> t.putInt("index", index)));
            ly += 14;
        }
        if (officer() && ly + 40 < ny + nh) {
            int fy = ny + nh - 40;
            inputFrame(g, notice, x + 8, fy, w - 16, null);
            int bw = (w - 20) / 2;
            button(g, x + 8, fy + 21, bw, 14, "Publier le message du jour", true, 0xFFE2B85A, () -> send("motd", t -> t.putString("text", notice.getValue())));
            button(g, x + 12 + bw, fy + 21, bw, 14, "Épingler l’annonce", guild.pins.size() < 3 && !notice.getValue().isBlank(), 0xFFE2B85A, () -> send("pin", t -> t.putString("text", notice.getValue())));
        }
        // zone sensible
        int dy = bottom - 40;
        Ui.rounded(g, x, dy, w, 40, 7, 0x60301018);
        Ui.roundedOutline(g, x, dy, w, 40, 7, 0x80A04040);
        g.text(font, chief() ? "DISSOUDRE LA GUILDE" : "QUITTER LA GUILDE", x + 8, dy + 6, 0xFFFF8A7A, false);
        if (chief()) {
            inputFrame(g, confirmation, x + 8, dy + 17, w / 2 - 12, null);
            button(g, x + w / 2, dy + 17, w / 2 - 8, 18, "Dissoudre (nom exact)", confirmation.getValue().equals(guild.name), 0xFFC04A3A, () -> send("disband", t -> t.putString("confirm", confirmation.getValue())));
        } else button(g, x + 8, dy + 17, w - 16, 18, "Quitter la guilde", true, 0xFFC04A3A, () -> send("leave"));
    }

    private void members(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        int lw = w * 58 / 100, rx = x + lw + 6, rw = w - lw - 6;
        Ui.inset(g, x, y0, lw, bottom - y0);
        Ui.header(g, x + 6, y0 + 6, lw - 12, "MEMBRES  " + guild.members.size() + " / 50");
        int ab = bottom - 42, rows = Math.max(1, (ab - y0 - 22) / 21);
        var members = new ArrayList<>(guild.members.values());
        members.sort(Comparator.comparing((GuildStore.Member m) -> m.rank.equals("CHEF") ? 0 : m.rank.equals("OFFICIER") ? 1 : 2).thenComparing(m -> m.name));
        for (int i = 0; i < rows && page * rows + i < members.size(); i++) {
            var m = members.get(page * rows + i);
            int ry = y0 + 20 + i * 21, rxx = x + 4, rww = lw - 8;
            boolean on = m.id.equals(selected), hov = hovered(rxx, ry, rww, 19);
            Ui.rounded(g, rxx, ry, rww, 19, 5, on ? 0xE0382550 : hov ? 0xC02C1F42 : 0x70221738);
            if (on) Ui.roundedOutline(g, rxx, ry, rww, 19, 5, Ui.GOLD);
            int rc = rankColor(m.rank);
            g.fill(rxx + 1, ry + 4, rxx + 3, ry + 15, rc);
            Ui.smallItem(g, new ItemStack(Items.PLAYER_HEAD), rxx + 7, ry + 3, 13);
            g.text(font, Ui.fit(m.name + (m.id.equals(self) ? " (vous)" : ""), rww - 90), rxx + 25, ry + 6, Ui.TEXT, false);
            String rl = rankLabel(m.rank);
            int tw = font.width(rl) + 10;
            Ui.rounded(g, rxx + rww - 6 - tw, ry + 4, tw, 11, 4, Ui.withAlpha(rc, 0x30));
            g.text(font, rl, rxx + rww - 1 - tw, ry + 6, rc, false);
            click(rxx, ry, rww, 19, () -> selected = m.id);
        }
        button(g, x + 4, ab - 2, 22, 14, "‹", page > 0, 0xFF6A5A9A, () -> page--);
        button(g, x + lw - 26, ab - 2, 22, 14, "›", (page + 1) * rows < members.size(), 0xFF6A5A9A, () -> page++);
        String[] actions = {"promote", "demote", "kick", "leader"}, labels = {"Officier", "Membre", "Exclure", "Chef"};
        int bw = (lw - 8 - 9) / 4;
        for (int i = 0; i < 4; i++) {
            String action = actions[i];
            boolean ok = selected != null && !selected.equals(self) && (action.equals("kick") ? officer() : chief());
            button(g, x + 4 + i * (bw + 3), bottom - 22, bw, 16, labels[i], ok, action.equals("kick") ? 0xFFC04A3A : 0xFFE2B85A,
                    () -> send(action, t -> t.putString("target", selected.toString())));
        }
        // invitations
        Ui.inset(g, rx, y0, rw, bottom - y0);
        Ui.header(g, rx + 6, y0 + 6, rw - 12, "INVITER");
        var online = data.getListOrEmpty("online");
        int y = y0 + 20, shown = 0;
        for (int i = 0; i < online.size() && y < bottom - 22; i++) {
            var entry = online.getCompoundOrEmpty(i);
            String id = entry.getStringOr("id", "");
            if (guild.members.containsKey(UUID.fromString(id))) continue;
            Ui.rounded(g, rx + 4, y, rw - 8, 19, 5, 0x70221738);
            g.text(font, Ui.fit(entry.getStringOr("name", ""), rw - 70), rx + 9, y + 6, Ui.TEXT, false);
            button(g, rx + rw - 58, y + 2, 52, 15, "+ Inviter", officer(), 0xFF3AA05A, () -> send("invite", t -> t.putString("target", id)));
            y += 21;
            shown++;
        }
        if (shown == 0) Ui.wrap(g, "Aucun joueur connecté à inviter.", rx + 8, y0 + 24, rw - 16, Ui.MUTED);
    }

    private void bank(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        int half = (w - 6) / 2;
        long wallet = data.getLongOr("wallet", 0);
        balance(g, x, y0, half, 46, "BANQUE DE GUILDE", guild.gold, 0xFFFFD040);
        balance(g, x + half + 6, y0, w - half - 6, 46, "TON OR", wallet, 0xFF7CE08A);
        int ay = y0 + 52;
        card(g, x, ay, w, 66, "DÉPÔT ET RETRAIT");
        long n;
        try { n = Long.parseLong(amount.getValue()); } catch (Exception e) { n = 0; }
        final long number = n;
        int fw = Math.min(130, w / 3);
        inputFrame(g, amount, x + 8, ay + 20, fw, null);
        long[] steps = {100, 1000, 10000};
        int bx = x + 12 + fw;
        for (long st : steps) {
            String lb = "+" + (st >= 1000 ? st / 1000 + "k" : st);
            button(g, bx, ay + 21, 34, 16, lb, true, 0xFF6A5A9A, () -> amount.setValue(Long.toString(number + st)));
            bx += 37;
        }
        int bw = (w - 22) / 2;
        goldButton(g, x + 8, ay + 43, bw, 18, "Déposer", n > 0, 0xFF3AA05A, () -> send("deposit", t -> t.putLong("amount", number)));
        goldButton(g, x + 14 + bw, ay + 43, bw, 18, chief() ? "Retirer" : "Retirer (chef)", n > 0 && chief(), () -> send("withdraw", t -> t.putLong("amount", number)));
        int vy = ay + 72;
        int vc = data.getIntOr("vaultCount", 0);
        card(g, x, vy, w, 60, "COFFRE D’OBJETS DU HALL");
        Ui.itemBox(g, font, new ItemStack(Items.ENDER_CHEST), x + 8, vy + 20, 30);
        g.text(font, vc + " / 27 emplacements", x + 46, vy + 22, Ui.TEXT, false);
        Ui.miniBar(g, x + 46, vy + 34, w - 56, vc / 27f, 0xFFE2B85A);
        int b2 = (w - 60) / 2;
        button(g, x + 46, vy + 41, b2, 14, "Ouvrir (officier)", officer(), 0xFFE2B85A, () -> send("vault"));
        button(g, x + 50 + b2, vy + 41, b2, 14, "Déposer l’objet en main", true, 0xFF3AA05A, () -> send("vaultDeposit"));
        if (vy + 66 < bottom) g.text(font, "Les mouvements sont conservés dans le journal.", x + 4, vy + 66, 0xFF6E6486, false);
    }

    private void balance(GuiGraphicsExtractor g, int x, int y, int w, int h, String label, long value, int color) {
        Ui.rounded(g, x, y, w, h, 8, 0xB5221738);
        Ui.roundedOutline(g, x, y, w, h, 8, Ui.withAlpha(color, 0x90));
        g.fill(x + 10, y, x + w - 10, y + 2, color);
        Ui.coin(g, x + 8, y + 11, 24);
        g.text(font, label, x + 38, y + 9, Ui.MUTED, false);
        Ui.scaledText(g, Ui.gold(value) + " or", x + 38, y + 22, 1.3f, color, false);
    }

    private void shop(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        long wallet = data.getLongOr("wallet", 0);
        Ui.inset(g, x, y0, w, bottom - y0);
        String info = "remise hall −" + guild.hallLevel * 5 + " %";
        Ui.header(g, x + 6, y0 + 6, w - 20 - font.width(info), "BOUTIQUE DE GUILDE");
        g.text(font, info, x + w - 6 - font.width(info), y0 + 6, 0xFF7CE08A, false);
        int rowH = 24, rows = Math.min(GuildExtras.SHOP.size(), Math.max(1, (bottom - y0 - 34) / rowH));
        for (int i = 0; i < rows; i++) {
            final int index = i;
            var it = GuildExtras.SHOP.get(i);
            long price = GuildExtras.price(it, guild.hallLevel);
            boolean ok = guild.level >= it.minLevel();
            int ry = y0 + 20 + i * rowH, rx = x + 4, rw = w - 8;
            var item = com.mmorpg.registry.ModItems.get(it.id());
            ItemStack st = item == null ? new ItemStack(Items.PAPER) : new ItemStack(item, it.count());
            Ui.rounded(g, rx, ry, rw, rowH - 2, 5, ok ? (i % 2 == 0 ? 0x70221738 : 0x50221738) : 0x40150F22);
            Ui.rarityBox(g, st, rx + 4, ry + 2, rowH - 6);
            String label = it.count() + "× " + (item == null ? it.id().replace('_', ' ') : st.getHoverName().getString());
            g.text(font, Ui.fit(label, rw - 190), rx + rowH + 4, ry + 3, ok ? Ui.TEXT : Ui.MUTED, false);
            g.text(font, ok ? "Disponible" : "Niveau de guilde " + it.minLevel(), rx + rowH + 4, ry + 13, ok ? 0xFF7CE08A : 0xFFD06A6A, false);
            Ui.priceTag(g, price, rx + rw - 80, ry + 7, wallet >= price ? 0xFFFFD040 : Ui.RED);
            goldButton(g, rx + rw - 72, ry + 3, 68, 16, "Acheter", ok && wallet >= price, () -> send("shop", t -> t.putInt("item", index)));
            if (hovered(rx + 4, ry + 2, rowH - 6, rowH - 6) && item != null) g.setTooltipForNextFrame(font, st, mouseX, mouseY);
        }
        g.text(font, "Le prix est versé à la banque de guilde.", x + 6, bottom - 12, 0xFF6E6486, false);
    }

    private void quests(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        Ui.inset(g, x, y0, w, bottom - y0);
        String info = guild.questsDone + " accomplies";
        Ui.header(g, x + 6, y0 + 6, w - 20 - font.width(info), "QUÊTES DE GUILDE");
        g.text(font, info, x + w - 6 - font.width(info), y0 + 6, Ui.MUTED, false);
        int y = y0 + 20;
        for (var q : guild.quests) {
            if (y + 40 > bottom) break;
            int accent = q.done ? 0xFF7CE08A : q.weekly ? 0xFFB66CFF : 0xFF62A8FF;
            Ui.rounded(g, x + 4, y, w - 8, 38, 6, 0x80221738);
            Ui.roundedOutline(g, x + 4, y, w - 8, 38, 6, Ui.withAlpha(accent, 0x90));
            String tag = q.weekly ? "HEBDO" : "JOUR";
            int tw = font.width(tag) + 10;
            Ui.rounded(g, x + 10, y + 5, tw, 11, 4, Ui.withAlpha(accent, 0x40));
            g.text(font, tag, x + 15, y + 7, accent, false);
            g.text(font, Ui.fit(GuildExtras.label(q), w - 40 - tw), x + 16 + tw, y + 7, q.done ? 0xFF7CE08A : Ui.TEXT, false);
            float frac = (float) Math.min(1.0, q.progress / (double) Math.max(1, q.target));
            Ui.bar(g, x + 10, y + 21, w - 150, 9, frac, q.done ? 0xFF3FB868 : 0xFF8A55D8, 0, q.progress + " / " + q.target);
            String rw = "+" + Ui.gold(q.rewardXp) + " XP";
            g.text(font, rw, x + w - 132, y + 22, 0xFF62A8FF, false);
            Ui.priceTag(g, q.rewardGold, x + w - 12, y + 22, 0xFFFFD040);
            y += 42;
        }
        if (guild.quests.isEmpty()) g.centeredText(font, Component.literal("Reviens après la prochaine actualisation."), x + w / 2, y0 + 40, Ui.MUTED);
    }

    private final Map<Integer, net.minecraft.world.entity.LivingEntity> guardians = new HashMap<>();

    private net.minecraft.world.entity.LivingEntity guardian(int tier) {
        if (minecraft == null || minecraft.level == null) return null;
        return guardians.computeIfAbsent(tier, t -> {
            var e = com.mmorpg.registry.ModEntities.GUILD_GUARDIANS.get(t).get().create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            if (e == null) return null;
            e.setId(-600 - t);
            return e;
        });
    }

    private void tree(GuiGraphicsExtractor g, int x, int top0, int w, int bottom0) {
        int bottom = bottom0 - 40, h = bottom - top0, lw = w * 42 / 100, lx = x, rx = lx + lw + 6, rw = x + w - rx;
        var def = Yggdrasil.ALL[boss];
        int col = 0xFF000000 | def.color();
        boolean done = Yggdrasil.cleared(guild, boss);
        // gardien
        Ui.inset(g, lx, top0, lw, h);
        Ui.rounded(g, lx + 2, top0 + 2, lw - 4, h - 4, 6, Ui.withAlpha(col, 0x18));
        g.centeredText(font, Component.literal(Ui.fit(def.form(), lw - 8)), lx + lw / 2, top0 + 6, Ui.MUTED);
        var guardian = guardian(boss);
        if (guardian != null) {
            guardian.tickCount = (int) (minecraft.level.getGameTime() % 100000);
            float hh = Math.max(1f, guardian.getBbHeight()), ww = Math.max(1f, guardian.getBbWidth());
            int size = Math.max(6, (int) Math.min((h - 70) / (hh * 1.15f), (lw - 12) / (ww * 1.5f)));
            Ui.entitySpin(g, lx + 4, top0 + 18, lx + lw - 4, bottom - 30, size, .0625f, (float) Math.sin(System.currentTimeMillis() / 1500.0) * .5f - .3f, 0f, guardian);
        }
        g.centeredText(font, Component.literal(Ui.fit(def.name(), lw - 8)), lx + lw / 2, bottom - 26, col);
        g.centeredText(font, Component.literal(done ? "Défi terminé" : "Gardien " + (boss + 1) + " / 10"), lx + lw / 2, bottom - 14, done ? 0xFF7CE08A : Ui.GOLD);
        // carte des epreuves
        Ui.inset(g, rx, top0, rw, h);
        Ui.header(g, rx + 6, top0 + 6, rw - 12, "ROYAUME D’YGGDRASIL");
        int nw = Math.min(46, rw / 3), nh = 18, rows = 5, gy = (h - 30 - nh) / (rows - 1);
        int[] px = new int[10], py = new int[10];
        for (int i = 0; i < 10; i++) {
            int row = i / 2, side = (row % 2 == 0) ? (i % 2) : 1 - (i % 2);
            px[i] = rx + rw / 2 + (side == 0 ? -nw - 6 : 6);
            py[i] = bottom - 8 - nh - row * gy;
        }
        for (int i = 0; i < 9; i++) {
            int x1 = px[i] + nw / 2, y1 = py[i] + nh / 2, x2 = px[i + 1] + nw / 2, y2 = py[i + 1] + nh / 2;
            int c = Yggdrasil.cleared(guild, i) ? 0xFF7CE08A : 0xFF4A4060;
            g.fill(Math.min(x1, x2), y1 - 1, Math.max(x1, x2) + 1, y1 + 1, c);
            g.fill(x2 - 1, Math.min(y1, y2), x2 + 1, Math.max(y1, y2) + 1, c);
        }
        for (int i = 0; i < 10; i++) {
            final int index = i;
            boolean cl = Yggdrasil.cleared(guild, i), open = i < guild.level, on = i == boss, hov = hovered(px[i], py[i], nw, nh);
            int c = cl ? 0xFF7CE08A : on ? Ui.GOLD : open ? Ui.TEXT : 0xFF6E6486;
            Ui.rounded(g, px[i], py[i], nw, nh, 6, on ? 0xE0382550 : hov ? 0xC02C1F42 : open ? 0xB5221738 : 0x80150F22);
            Ui.roundedOutline(g, px[i], py[i], nw, nh, 6, on ? Ui.GOLD : Ui.withAlpha(c, 0xA0));
            if (cl) Ui.diamond(g, px[i] + 6, py[i] + nh / 2, 2, 0xFF7CE08A);
            g.centeredText(font, Component.literal("Niv. " + (i + 1)), px[i] + nw / 2 + (cl ? 3 : 0), py[i] + 5, c);
            click(px[i], py[i], nw, nh, () -> boss = index);
        }
        // niveau et actions
        int by = bottom + 6;
        long need = Yggdrasil.xpRequired(guild.level);
        float ratio = guild.level >= 10 ? 1f : need <= 0 ? 1f : Math.min(1f, guild.xp / (float) need);
        g.text(font, "Yggdrasil", x, by + 1, Ui.GOLD, false);
        Ui.bar(g, x + 52, by, w - 52, 10, ratio, 0xFF4CAF50, 0, guild.level >= 10 ? "Niveau max" : Ui.gold(guild.xp) + " / " + Ui.gold(need) + " XP");
        long remaining = Math.max(0, guild.bossCooldowns.getOrDefault(boss, 0L) - System.currentTimeMillis());
        String challenge = remaining > 0 ? String.format("Recharge %dh %02dmin", remaining / 3600000, (remaining / 60000) % 60) : "Défier le gardien";
        int bw = (w - 6) / 2, yb = by + 15;
        goldButton(g, x, yb, bw, 18, challenge, boss < guild.level && remaining == 0, 0xFFC04A3A, () -> send("boss", t -> t.putInt("tier", boss)));
        if (guild.level < 10)
            goldButton(g, x + bw + 6, yb, w - bw - 6, 18, "Niveau " + (guild.level + 1) + " · 10 000 or", officer() && Yggdrasil.cleared(guild, guild.level - 1) && guild.gold >= 10000 && guild.xp >= need, () -> send("upgrade"));
        else button(g, x + bw + 6, yb, w - bw - 6, 18, "Quitter l’épreuve", true, 0xFF6A5A9A, () -> send("raidLeave"));
    }

    private void buffs(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        Ui.inset(g, x, y0, w, bottom - y0);
        Ui.header(g, x + 6, y0 + 6, w - 12, "BUFFS DE GUILDE · 1 000 or · 1 heure · tous les membres");
        net.minecraft.world.item.Item[] icons = {Items.GLISTERING_MELON_SLICE, Items.BLAZE_POWDER, Items.IRON_CHESTPLATE, Items.EXPERIENCE_BOTTLE};
        int ch = Math.min(46, (bottom - y0 - 24) / GuildBuffs.Kind.values().length);
        for (var kind : GuildBuffs.Kind.values()) {
            int y = y0 + 20 + kind.ordinal() * ch;
            long remaining = Math.max(0, guild.buffs.getOrDefault(kind.name(), 0L) - System.currentTimeMillis());
            boolean unlocked = guild.level >= kind.requiredLevel, active = remaining > 0;
            int accent = active ? 0xFF7CE08A : unlocked ? Ui.GOLD : 0xFF4A4060;
            Ui.rounded(g, x + 4, y, w - 8, ch - 4, 6, unlocked ? 0x80221738 : 0x40150F22);
            Ui.roundedOutline(g, x + 4, y, w - 8, ch - 4, 6, Ui.withAlpha(accent, 0x90));
            Ui.itemBox(g, font, new ItemStack(icons[kind.ordinal() % icons.length]), x + 9, y + (ch - 4 - 26) / 2, 26);
            g.text(font, kind.label, x + 42, y + 6, unlocked ? Ui.GOLD_LIGHT : Ui.MUTED, false);
            g.text(font, kind.bonus(guild.level), x + 42 + font.width(kind.label) + 8, y + 6, unlocked ? 0xFF7CE08A : 0xFF6E6486, false);
            String info = unlocked ? (active ? "Actif pour toute la guilde" : "Disponible pour toute la guilde") : "Débloqué au niveau " + kind.requiredLevel;
            g.text(font, Ui.fit(info, w - 190), x + 42, y + 18, 0xFF8A7FA0, false);
            String label = active ? String.format("Actif %02d:%02d", remaining / 60000, remaining / 1000 % 60) : "Activer · 1 000 or";
            goldButton(g, x + w - 134, y + (ch - 4 - 18) / 2, 124, 18, label, unlocked && !active && officer() && guild.gold >= GuildBuffs.COST,
                    () -> send("buff", t -> t.putString("buff", kind.name())));
        }
    }

    private void identity(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        int cw = w - 112;
        card(g, x, y0, cw, 108, "BLASON · Hall " + guild.hallLevel + " / 3");
        int sw = Math.max(10, (cw - 16) / 12);
        g.text(font, "Fond", x + 8, y0 + 20, 0xFF8A7FA0, false);
        g.text(font, "Emblème", x + 8, y0 + 44, 0xFF8A7FA0, false);
        for (int i = 0; i < 12; i++) {
            String color = GuildCrest.COLORS.get(i);
            int sx = x + 8 + i * sw;
            swatch(g, sx, y0 + 29, sw - 3, color, guild.banner.equals(color), () -> send("banner", t -> t.putString("banner", color)));
            swatch(g, sx, y0 + 53, sw - 3, color, guild.banner2.equals(color), () -> send("banner2", t -> t.putString("banner", color)));
        }
        g.text(font, "Motif", x + 8, y0 + 68, 0xFF8A7FA0, false);
        int pw2 = (cw - 16) / 5;
        for (int i = 0; i < 10; i++) {
            String pattern = GuildCrest.PATTERNS.get(i);
            String label = pattern.substring(0, 1) + pattern.substring(1, Math.min(7, pattern.length())).toLowerCase();
            int bx = x + 8 + (i % 5) * pw2, byy = y0 + 77 + (i / 5) * 15;
            boolean on = guild.bannerPattern.equals(pattern), hov = officer() && hovered(bx, byy, pw2 - 3, 13);
            Ui.rounded(g, bx, byy, pw2 - 3, 13, 4, on ? 0xE0382550 : hov ? 0xC02C1F42 : 0x70221738);
            Ui.roundedOutline(g, bx, byy, pw2 - 3, 13, 4, on ? Ui.GOLD : 0xFF3B3350);
            g.centeredText(font, Component.literal(label), bx + (pw2 - 3) / 2, byy + 3, on ? Ui.GOLD_LIGHT : Ui.TEXT);
            if (officer()) click(bx, byy, pw2 - 3, 13, () -> send("bannerPattern", t -> t.putString("pattern", pattern)));
        }
        // apercu du blason
        int px = x + cw + 6, pwid = w - cw - 6;
        card(g, px, y0, pwid, 108, null);
        int cell = Math.min(12, (pwid - 16) / 7);
        crest(g, px + (pwid - 7 * cell) / 2, y0 + 14, cell);
        g.centeredText(font, Component.literal("Aperçu"), px + pwid / 2, y0 + 92, Ui.MUTED);
        // hall
        int hy = y0 + 114;
        card(g, x, hy, w, bottom - hy, "HALL DE GUILDE");
        long cost = 5000L * (guild.hallLevel + 1);
        int bw = (w - 22) / 2;
        goldButton(g, x + 8, hy + 20, bw, 18, "Entrer dans le hall", true, 0xFF3AA05A, () -> send("hall"));
        goldButton(g, x + 14 + bw, hy + 20, bw, 18, guild.hallLevel >= 3 ? "Hall au maximum" : "Améliorer · " + Ui.gold(cost) + " or", officer() && guild.hallLevel < 3 && guild.gold >= cost, () -> send("hallUpgrade"));
        Ui.recapLine(g, x + 8, hy + 46, w - 16, "Trophées", Integer.toString(guild.trophies.size()), Ui.TEXT);
        Ui.recapLine(g, x + 8, hy + 58, w - 16, "Coffre", data.getIntOr("vaultCount", 0) + " / 27", Ui.TEXT);
        if (hy + 84 < bottom) g.text(font, Ui.fit("Bibliothèque, atelier, galerie royale ; −5 % boutique par niveau.", w - 16), x + 8, hy + 72, 0xFF6E6486, false);
    }

    private void swatch(GuiGraphicsExtractor g, int x, int y, int s, String color, boolean on, Runnable action) {
        int h = 11;
        Ui.rounded(g, x, y, s, h, 3, GuildCrest.argb(color));
        Ui.roundedOutline(g, x, y, s, h, 3, on ? Ui.GOLD_LIGHT : 0x90000000);
        if (on) Ui.roundedOutline(g, x - 1, y - 1, s + 2, h + 2, 4, Ui.GOLD);
        if (officer()) click(x, y, s, h, action);
    }

    private void trophies(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        var all = GuildExtras.catalog();
        Ui.inset(g, x, y0, w, bottom - y0);
        String info = guild.trophies.size() + " / " + all.size();
        Ui.header(g, x + 6, y0 + 6, w - 20 - font.width(info), "SALLE DES TROPHÉES");
        g.text(font, info, x + w - 6 - font.width(info), y0 + 6, Ui.GOLD_LIGHT, false);
        int cols = 2, rows = (all.size() + 1) / 2, rh = Math.min(20, (bottom - y0 - 24) / Math.max(1, rows)), cw = (w - 12) / cols;
        for (int i = 0; i < all.size(); i++) {
            var t = all.get(i);
            boolean got = guild.trophies.contains(t.id());
            int tx = x + 4 + (i / rows) * (cw + 4), ty = y0 + 20 + (i % rows) * rh;
            Ui.rounded(g, tx, ty, cw - 2, rh - 2, 4, got ? 0x80382550 : 0x40150F22);
            Ui.diamond(g, tx + 8, ty + (rh - 2) / 2, 3, got ? (t.boss() ? 0xFFFF9C2A : Ui.GOLD) : 0xFF3A3346);
            g.text(font, Ui.fit(got ? t.label() : "??? · " + t.hint(), cw - 22), tx + 16, ty + (rh - 10) / 2, got ? Ui.TEXT : 0xFF6E6486, false);
        }
    }

    private void history(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        if (view == 1) { activity(g, x, y0, w, bottom); return; }
        Ui.inset(g, x, y0, w, bottom - y0);
        Ui.header(g, x + 6, y0 + 6, w - 120, "JOURNAL DE GUILDE");
        button(g, x + w - 108, y0 + 3, 102, 14, "Activité membres", true, 0xFFE2B85A, () -> { view = 1; page = 0; });
        int rows = Math.max(1, (bottom - y0 - 44) / 17);
        if (guild.history.isEmpty()) g.centeredText(font, Component.literal("Aucun évènement pour l’instant."), x + w / 2, y0 + 40, Ui.MUTED);
        for (int i = 0; i < rows && page * rows + i < guild.history.size(); i++) {
            String line = guild.history.get(page * rows + i);
            int ry = y0 + 20 + i * 17;
            Ui.rounded(g, x + 4, ry, w - 8, 15, 4, i % 2 == 0 ? 0x60221738 : 0x40221738);
            String[] parts = line.split(" · ", 2);
            if (parts.length == 2) {
                String when = parts[0].length() >= 16 ? parts[0].substring(8, 10) + "/" + parts[0].substring(5, 7) + " " + parts[0].substring(11, 16) : parts[0];
                g.text(font, when, x + 9, ry + 4, 0xFF8A7FA0, false);
                g.text(font, Ui.fit(parts[1], w - 90), x + 80, ry + 4, Ui.TEXT, false);
            } else g.text(font, Ui.fit(line, w - 18), x + 9, ry + 4, Ui.TEXT, false);
        }
        pager(g, x, w, bottom, (page + 1) * rows < guild.history.size());
    }

    private void pager(GuiGraphicsExtractor g, int x, int w, int bottom, boolean more) {
        button(g, x + 4, bottom - 20, 22, 14, "‹", page > 0, 0xFF6A5A9A, () -> page--);
        g.centeredText(font, Component.literal("Page " + (page + 1)), x + w / 2, bottom - 17, Ui.MUTED);
        button(g, x + w - 26, bottom - 20, 22, 14, "›", more, 0xFF6A5A9A, () -> page++);
    }

    private void activity(GuiGraphicsExtractor g, int x, int y0, int w, int bottom) {
        Ui.inset(g, x, y0, w, bottom - y0);
        Ui.header(g, x + 6, y0 + 6, w - 120, "ACTIVITÉ DES MEMBRES");
        button(g, x + w - 108, y0 + 3, 102, 14, "Journal", true, 0xFFE2B85A, () -> { view = 0; page = 0; });
        var list = new ArrayList<>(guild.members.values());
        list.sort(Comparator.comparingLong((GuildStore.Member m) -> -guild.activity.getOrDefault(m.id, new GuildStore.Activity()).lastSeen));
        int rows = Math.max(1, (bottom - y0 - 56) / 17);
        var fmt = java.time.format.DateTimeFormatter.ofPattern("dd/MM HH:mm").withZone(java.time.ZoneId.systemDefault());
        int c1 = x + 9, c2 = x + w * 34 / 100, c3 = x + w * 52 / 100, c4 = x + w * 68 / 100, c5 = x + w * 84 / 100;
        int hy = y0 + 20;
        for (var hdr : new Object[][]{{"MEMBRE", c1}, {"VU", c2}, {"DONS", c3}, {"MONSTRES", c4}, {"QUÊTES", c5}})
            g.text(font, (String) hdr[0], (int) hdr[1], hy, 0xFF8A7FA0, false);
        for (int i = 0; i < rows && page * rows + i < list.size(); i++) {
            var m = list.get(page * rows + i);
            var a = guild.activity.getOrDefault(m.id, new GuildStore.Activity());
            String seen = a.lastSeen == 0 ? "—" : fmt.format(java.time.Instant.ofEpochMilli(a.lastSeen));
            int ry = hy + 12 + i * 17;
            Ui.rounded(g, x + 4, ry, w - 8, 15, 4, i % 2 == 0 ? 0x60221738 : 0x40221738);
            g.text(font, Ui.fit(m.name, c2 - c1 - 6), c1, ry + 4, rankColor(m.rank), false);
            g.text(font, seen, c2, ry + 4, Ui.TEXT, false);
            g.text(font, Ui.gold(a.gold), c3, ry + 4, 0xFFFFD040, false);
            g.text(font, Ui.gold(a.kills), c4, ry + 4, Ui.TEXT, false);
            g.text(font, Integer.toString(a.quests), c5, ry + 4, Ui.TEXT, false);
        }
        pager(g, x, w, bottom, (page + 1) * rows < list.size());
    }
}
