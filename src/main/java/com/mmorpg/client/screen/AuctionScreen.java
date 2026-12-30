package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ShowClock;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.RpgTooltip;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.economy.Auction;
import com.mmorpg.economy.AuctionFilter;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.rpg.Rarity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.RegistryOps;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.util.ArrayList;
import java.util.List;

/**
 * Hotel des ventes « comptoir d'Aeloria » : categories et filtres a gauche, annonces au centre, fiche de l'objet a droite ;
 * vente depuis l'inventaire avec recapitulatif (taxe, gain net) ; suivi de ses annonces et comptoir.
 */
public class AuctionScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected String backdrop() { return "auction_header"; }
    @Override protected int designHeight() { return 290; }

    private record Row(long id, String seller, long price, long left, ItemStack stack) {
    }

    private static final net.minecraft.world.item.Item[] CAT_ICONS = {Items.NETHER_STAR, Items.IRON_SWORD, Items.IRON_CHESTPLATE, Items.GOLDEN_APPLE, Items.IRON_INGOT, Items.BOOK};
    private static final int ROW_H = 26;

    private static int tab = 0;
    private static AuctionFilter.Filter filter = AuctionFilter.Filter.ALL;
    private BlockPos pos;
    private final List<Row> rows = new ArrayList<>();
    private final List<Row> mine = new ArrayList<>();
    private int page, pages = 1, total, maxListings = Auction.MAX_LISTINGS;
    private int[] counts = new int[AuctionFilter.Category.values().length];
    private String query = "";
    private long earnings, wallet;
    private int returns;
    private EditBox search, price;
    private int sellSlot = -1, inventoryPage, scroll;
    private long selectedId = -1, confirmId = -1, confirmUntil;
    private boolean sortOpen;
    private ItemStack cardStack = ItemStack.EMPTY;
    private RpgTooltip card;

    public AuctionScreen(CompoundTag data) {
        super("Hôtel des ventes");
        receive(data);
    }

    /** Vitrine : pas de survol (la souris de Xvfb reste au centre de la fenetre). */
    public static boolean previewNoHover;

    public void previewTab(int value) {
        tab = Math.clamp(value, 0, 2);
    }

    /** Vitrine : selectionne la n-ieme annonce et/ou l'emplacement d'inventaire a vendre. */
    public void previewSelect(int row, int slot, String priceText) {
        if (row >= 0 && row < rows.size()) selectedId = rows.get(row).id;
        if (slot >= 0) sellSlot = slot;
        if (priceText != null && price != null) price.setValue(priceText);
        pendingPrice = priceText;
    }

    private String pendingPrice;

    private static List<Row> decode(ListTag list) {
        List<Row> out = new ArrayList<>();
        var level = Minecraft.getInstance().level;
        if (level == null) return out;
        RegistryOps<Tag> ops = RegistryOps.create(NbtOps.INSTANCE, level.registryAccess());
        for (int i = 0; i < list.size(); i++) {
            CompoundTag e = list.getCompoundOrEmpty(i);
            ItemStack st = ItemStack.OPTIONAL_CODEC.parse(ops, e.get("stack")).result().orElse(ItemStack.EMPTY);
            out.add(new Row(e.getLongOr("id", 0), e.getStringOr("seller", "?"), e.getLongOr("price", 0), e.getLongOr("left", 0), st));
        }
        return out;
    }

    public void receive(CompoundTag data) {
        this.pos = BlockPos.of(data.getLongOr("pos", 0));
        this.page = data.getIntOr("page", 0);
        this.pages = data.getIntOr("pages", 1);
        this.total = data.getIntOr("total", 0);
        this.query = data.getStringOr("query", "");
        this.earnings = data.getLongOr("earnings", 0);
        this.returns = data.getIntOr("returns", 0);
        this.wallet = data.getLongOr("wallet", 0);
        this.maxListings = data.getIntOr("maxListings", Auction.MAX_LISTINGS);
        if (data.contains("filter")) filter = AuctionFilter.Filter.decode(data.getLongOr("filter", 0));
        int[] c = data.getIntArray("counts").orElse(new int[0]);
        counts = new int[AuctionFilter.Category.values().length];
        System.arraycopy(c, 0, counts, 0, Math.min(c.length, counts.length));
        if (c.length == 0) counts[0] = total;
        rows.clear();
        rows.addAll(decode(data.getListOrEmpty("listings")));
        mine.clear();
        mine.addAll(decode(data.getListOrEmpty("mine")));
        scroll = 0;
        if (rows.stream().noneMatch(r -> r.id == selectedId)) selectedId = rows.isEmpty() ? -1 : rows.get(0).id;
    }

    @Override
    protected void init() {
        super.init();
        search = new EditBox(this.font, left, top, 120, 10, Component.literal("Recherche"));
        search.setBordered(false);
        search.setHint(Component.literal("Rechercher un objet…").withColor(0xFF8A7FA0));
        search.setMaxLength(40);
        search.setValue(query);
        this.addRenderableWidget(search);
        price = new EditBox(this.font, left, top, 100, 10, Component.literal("Prix"));
        price.setBordered(false);
        price.setHint(Component.literal("Prix total").withColor(0xFF8A7FA0));
        price.setMaxLength(9);
        price.setTextColor(0xFFFFD040);
        price.setResponder(s -> {
            if (!s.matches("\\d*")) price.setValue(s.replaceAll("\\D", ""));
        });
        if (pendingPrice != null) price.setValue(pendingPrice);
        this.addRenderableWidget(price);
    }

    private void send(int action, long amount, String text, int pg) {
        ClientNet.send(new Payloads.ServiceAction(Payloads.ServiceAction.AUCTION, action, amount, text, pg, pos));
    }

    private void browse(AuctionFilter.Filter f, int pg) {
        filter = f;
        sortOpen = false;
        send(Auction.ACT_BROWSE, f.encode(), search.getValue(), pg);
    }

    private static String timeLeft(long ms) {
        long h = ms / 3_600_000L;
        return h >= 1 ? h + " h" : Math.max(1, ms / 60_000L) + " min";
    }

    /** 54475 -> « 54 475 ». */
    static String gold(long v) {
        String s = Long.toString(Math.abs(v));
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            if (i > 0 && (s.length() - i) % 3 == 0) b.append(' ');
            b.append(s.charAt(i));
        }
        return (v < 0 ? "-" : "") + b;
    }

    // ------------------------------------------------------------------ petites briques

    private void smallItem(GuiGraphicsExtractor g, ItemStack stack, int x, int y, float size) {
        g.pose().pushMatrix();
        g.pose().translate(x, y);
        g.pose().scale(size / 16f, size / 16f);
        g.item(stack, 0, 0);
        g.pose().popMatrix();
    }

    private void coin(GuiGraphicsExtractor g, int x, int y, float size) {
        smallItem(g, new ItemStack(ModItems.PIECE_OR.get()), x, y, size);
    }

    /** Prix aligne a droite (piece + montant) ; renvoie la largeur occupee. */
    private int priceTag(GuiGraphicsExtractor g, long value, int right, int y, int color) {
        String t = gold(value);
        int w = font.width(t);
        g.text(font, t, right - w, y, color, true);
        coin(g, right - w - 11, y - 1, 10);
        return w + 12;
    }

    private void rarityBox(GuiGraphicsExtractor g, ItemStack stack, int x, int y, int box) {
        Rarity r = AuctionFilter.rarity(stack);
        int rgb = 0xFF000000 | r.rgb();
        if (r.ordinal() >= Rarity.EPIQUE.ordinal()) {     // halo doux des objets epiques et plus
            float pulse = 0.5f + 0.5f * (float) Math.sin(ShowClock.nanos() / 4.0e8);
            Ui.rounded(g, x - 2, y - 2, box + 4, box + 4, 6, Ui.withAlpha(rgb, (int) (40 + 40 * pulse)));
        }
        Ui.itemBox(g, font, stack, x, y, box);
        Ui.border(g, x, y, box, box, Ui.withAlpha(rgb, 0xD0));
    }

    /** Bouton principal dore (meme style que « Entrer dans Aeloria »). */
    private boolean goldButton(GuiGraphicsExtractor g, int x, int y, int w, int h, String label, boolean enabled, int accent, Runnable action) {
        boolean hover = enabled && hovered(x, y, w, h);
        int base = enabled ? accent : 0xFF2A2536;
        Ui.rounded(g, x, y + 2, w, h, 6, 0x50050010);
        Ui.rounded(g, x, y, w, h, 6, hover ? Ui.lighter(base, 0.18f) : base);
        Ui.rounded(g, x + 2, y + 1, w - 4, h / 2 - 1, 5, enabled ? 0x30FFFFFF : 0x10FFFFFF);
        Ui.roundedOutline(g, x, y, w, h, 6, enabled ? Ui.lighter(base, 0.45f) : 0xFF3A3448);
        int col = enabled ? 0xFF2A1A08 : 0xFF8D829E;
        if (accent != Ui.GOLD && enabled) col = 0xFFFFFFFF;
        g.centeredText(font, Component.literal(label), x + w / 2, y + (h - 8) / 2, col);
        if (enabled) click(x, y, w, h, action);
        return hover;
    }

    private void sectionTitle(GuiGraphicsExtractor g, int x, int y, int w, String text) {
        Ui.diamond(g, x + 3, y + 3, 2, Ui.GOLD);
        g.text(font, text, x + 9, y, Ui.GOLD, false);
        int tx = x + 13 + font.width(text);
        if (tx < x + w) g.fill(tx, y + 3, x + w, y + 4, Ui.LINE);
    }

    private void miniBar(GuiGraphicsExtractor g, int x, int y, int w, float frac, int color) {
        frac = Math.max(0, Math.min(1, frac));
        Ui.rounded(g, x, y, w, 3, 1, 0x90100B20);
        int fw = Math.round(w * frac);
        if (fw > 0) Ui.rounded(g, x, y, fw, 3, 1, color);
    }

    private static int timeColor(long left) {
        return left < 6 * 3_600_000L ? 0xFFFF7A5A : left < 24 * 3_600_000L ? 0xFFFFC85A : 0xFF7CE08A;
    }

    // ------------------------------------------------------------------ cadre

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (previewNoHover) {
            mouseX = -10000;
            mouseY = -10000;
        }
        Ui.panel(g, left, top, pw, ph);
        // en-tete : titre orne, onglets a gauche, bourse et comptoir a droite
        Ui.rounded(g, left + 1, top + 1, pw - 2, 44, 9, 0x50120A24);
        g.fill(left + 8, top + 45, left + pw - 8, top + 46, Ui.LINE);
        int cx = left + pw / 2;
        Ui.scaledText(g, "HÔTEL DES VENTES", cx, top + 6, 1.15f, Ui.GOLD_LIGHT, true);
        int tw = Math.round(font.width("HÔTEL DES VENTES") * 1.15f) / 2;
        g.fill(cx - tw - 46, top + 10, cx - tw - 8, top + 11, Ui.GOLD);
        g.fill(cx + tw + 8, top + 10, cx + tw + 46, top + 11, Ui.GOLD);
        Ui.diamond(g, cx - tw - 48, top + 10, 2, Ui.GOLD);
        Ui.diamond(g, cx + tw + 48, top + 10, 2, Ui.GOLD);
        g.centeredText(font, Component.literal("Comptoir marchand d'Aeloria"), cx, top + 18, Ui.MUTED);

        String[] names = {"Acheter", "Vendre", "Mes annonces"};
        ItemStack[] icons = {new ItemStack(ModItems.PIECE_OR.get()), new ItemStack(Items.CHEST), new ItemStack(Items.WRITABLE_BOOK)};
        int tx = left + 8;
        for (int i = 0; i < 3; i++) {
            final int t = i;
            String label = i == 2 && !mine.isEmpty() ? names[i] + " (" + mine.size() + ")" : names[i];
            int w = font.width(label) + 28;
            boolean on = tab == i, hov = hovered(tx, top + 29, w, 15);
            Ui.rounded(g, tx, top + 29, w, 16, 5, on ? 0xE0382550 : hov ? 0xB0302040 : 0x80201832);
            Ui.roundedOutline(g, tx, top + 29, w, 16, 5, on ? Ui.GOLD : 0x887D659D);
            if (on) g.fill(tx + 6, top + 44, tx + w - 6, top + 46, Ui.GOLD);
            smallItem(g, icons[i], tx + 5, top + 32, 11);
            g.text(font, label, tx + 20, top + 33, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(tx, top + 29, w, 16, () -> { tab = t; sortOpen = false; });
            tx += w + 4;
        }
        // bourse
        String wl = gold(wallet);
        int ww = font.width(wl) + 26, wx = left + pw - 8 - ww;
        Ui.rounded(g, wx, top + 6, ww, 17, 6, 0xC02A2112);
        Ui.roundedOutline(g, wx, top + 6, ww, 17, 6, 0x90E2B85A);
        coin(g, wx + 4, top + 8, 13);
        g.text(font, wl, wx + 20, top + 11, 0xFFFFD040, true);
        // comptoir
        boolean waiting = earnings > 0 || returns > 0;
        String claim = waiting ? "Récupérer " + gold(earnings) + " or" + (returns > 0 ? " + " + returns + " obj." : "") : "Comptoir vide";
        int clw = font.width(claim) + 16, clx = left + pw - 8 - clw;
        if (waiting) {
            float pulse = 0.5f + 0.5f * (float) Math.sin(ShowClock.nanos() / 3.0e8);
            Ui.rounded(g, clx - 2, top + 27, clw + 4, 20, 7, Ui.withAlpha(0x7CE08A, (int) (30 + 50 * pulse)));
        }
        button(g, clx, top + 29, clw, 16, claim, waiting, 0xFF3AA05A, () -> send(Auction.ACT_CLAIM, 0, search.getValue(), page));

        search.visible = tab == 0;
        price.visible = tab == 1;
        if (tab == 0) renderBrowse(g);
        else if (tab == 1) renderSell(g);
        else renderMine(g);
    }

    // ------------------------------------------------------------------ acheter

    private int sidebarW() { return pw >= 560 ? 120 : 114; }
    private int detailW() { return pw >= 560 ? 162 : 146; }

    private void renderBrowse(GuiGraphicsExtractor g) {
        int y0 = top + 52, bottom = top + ph - 8;
        int sbW = sidebarW(), dW = detailW();
        int sx = left + 8, cx = sx + sbW + 6, cw = pw - 16 - sbW - dW - 12, dx = cx + cw + 6;
        renderSidebar(g, sx, y0, sbW, bottom - y0);

        // barre de recherche + tri
        int sortW = 74, sw = cw - sortW - 4;
        boolean focus = search.isFocused();
        Ui.rounded(g, cx, y0, sw, 18, 6, 0xC0120C1E);
        Ui.roundedOutline(g, cx, y0, sw, 18, 6, focus ? Ui.GOLD : 0xFF3B3350);
        drawLoupe(g, cx + 6, y0 + 5, focus ? Ui.GOLD : Ui.MUTED);
        search.setX(cx + 18);
        search.setY(y0 + 5);
        search.setWidth(sw - 38);
        click(cx, y0, sw - 18, 18, () -> setFocused(search));
        boolean goHov = hovered(cx + sw - 18, y0 + 2, 16, 14);
        Ui.rounded(g, cx + sw - 18, y0 + 2, 16, 14, 5, goHov ? 0xFF5A4A2A : 0xFF3A2E1A);
        g.centeredText(font, Component.literal("›"), cx + sw - 10, y0 + 5, Ui.GOLD_LIGHT);
        click(cx + sw - 18, y0 + 2, 16, 14, () -> browse(filter, 0));
        int sortX = cx + sw + 4;
        button(g, sortX, y0, sortW, 18, "⇅ " + shortSort(filter.sort()), true, 0xFF6A5A9A, () -> sortOpen = !sortOpen);

        // en-tetes de colonnes
        int hy = y0 + 23;
        g.text(font, "OBJET", cx + 6, hy, 0xFF8A7FA0, false);
        String pr = "PRIX";
        g.text(font, pr, cx + cw - 6 - font.width(pr), hy, 0xFF8A7FA0, false);
        String cnt = total + " annonce" + (total > 1 ? "s" : "");
        g.text(font, cnt, cx + cw / 2 - font.width(cnt) / 2 + 10, hy, 0xFF6E6486, false);

        // liste
        int ly = y0 + 34, lh = bottom - 22 - ly;
        Ui.inset(g, cx, ly - 2, cw, lh + 4);
        int fit = Math.max(1, lh / ROW_H);
        scroll = Math.max(0, Math.min(scroll, Math.max(0, rows.size() - fit)));
        if (rows.isEmpty()) {
            smallItem(g, new ItemStack(Items.COMPASS), cx + cw / 2 - 8, ly + lh / 2 - 22, 16);
            g.centeredText(font, Component.literal("Aucune annonce ne correspond."), cx + cw / 2, ly + lh / 2, Ui.MUTED);
            g.centeredText(font, Component.literal("Essayez une autre catégorie."), cx + cw / 2, ly + lh / 2 + 12, 0xFF6E6486);
        }
        var me = com.mmorpg.client.ClientData.DATA;
        for (int i = 0; i < fit && scroll + i < rows.size(); i++) {
            Row r = rows.get(scroll + i);
            int ry = ly + i * ROW_H, rx = cx + 3, rw = cw - 6 - (rows.size() > fit ? 4 : 0);
            boolean sel = r.id == selectedId, hov = hovered(rx, ry, rw, ROW_H - 2);
            Rarity rar = AuctionFilter.rarity(r.stack);
            int rgb = 0xFF000000 | rar.rgb();
            Ui.rounded(g, rx, ry, rw, ROW_H - 2, 5, sel ? 0xE0382550 : hov ? 0xC02C1F42 : (i % 2 == 0 ? 0x70221738 : 0x50221738));
            if (sel) Ui.roundedOutline(g, rx, ry, rw, ROW_H - 2, 5, Ui.GOLD);
            g.fill(rx + 1, ry + 4, rx + 3, ry + ROW_H - 6, rgb);
            rarityBox(g, r.stack, rx + 6, ry + 2, ROW_H - 6);
            int nx = rx + ROW_H + 4, priceW = font.width(gold(r.price)) + 14;
            int nameW = rw - (nx - rx) - priceW - 6;
            g.text(font, Ui.fit(r.stack.getHoverName().getString(), nameW), nx, ry + 3, rgb, false);
            int lvl = AuctionFilter.level(r.stack);
            String sub;
            int subCol = 0xFF8A7FA0;
            if (lvl > 0) {
                var cls = AuctionFilter.playerClass(r.stack);
                sub = "Niv. " + lvl + (cls != com.mmorpg.rpg.PlayerClass.NONE ? " · " + cls.label : "");
                if (!AuctionFilter.usableBy(r.stack, me.playerClass, me.level)) subCol = 0xFFD06A6A;
            } else sub = "×" + r.stack.getCount() + " · " + AuctionFilter.category(r.stack).label;
            g.text(font, Ui.fit(sub + "  ", nameW), nx, ry + 14, subCol, false);
            int sbx = nx + Math.min(nameW, font.width(Ui.fit(sub + "  ", nameW)));
            if (sbx + 20 < nx + nameW) g.text(font, Ui.fit("par " + r.seller, nx + nameW - sbx), sbx, ry + 14, 0xFF6E6486, false);
            boolean afford = wallet >= r.price;
            priceTag(g, r.price, rx + rw - 5, ry + 3, afford ? 0xFFFFD040 : Ui.RED);
            String tl = timeLeft(r.left);
            g.text(font, tl, rx + rw - 5 - font.width(tl), ry + 14, timeColor(r.left), false);
            final long id = r.id;
            click(rx, ry, rw, ROW_H - 2, () -> { selectedId = id; sortOpen = false; });
        }
        if (rows.size() > fit) {        // ascenseur
            int bx = cx + cw - 5, track = lh;
            g.fill(bx, ly, bx + 2, ly + track, 0x60100B20);
            int th = Math.max(12, track * fit / rows.size()), ty = ly + (track - th) * scroll / Math.max(1, rows.size() - fit);
            Ui.rounded(g, bx - 1, ty, 4, th, 2, Ui.GOLD);
        }

        // pagination
        int py = bottom - 15;
        button(g, cx, py, 22, 15, "‹", page > 0, 0xFF6A5A9A, () -> browse(filter, page - 1));
        button(g, cx + cw - 22, py, 22, 15, "›", page + 1 < pages, 0xFF6A5A9A, () -> browse(filter, page + 1));
        int dots = Math.min(pages, 9), dw = dots * 9;
        int ddx = cx + cw / 2 - dw / 2;
        if (pages > 1 && pages <= 9) {
            for (int i = 0; i < dots; i++) {
                final int pg = i;
                Ui.diamond(g, ddx + i * 9 + 4, py + 7, i == page ? 3 : 2, i == page ? Ui.GOLD : 0xFF5A5070);
                click(ddx + i * 9, py + 2, 9, 11, () -> browse(filter, pg));
            }
        } else g.centeredText(font, Component.literal("Page " + (page + 1) + " / " + pages), cx + cw / 2, py + 4, Ui.MUTED);

        renderDetail(g, dx, y0, dW, bottom - y0);
        if (sortOpen) renderSortMenu(g, sortX, y0 + 19, sortW + 30);
    }

    private static String shortSort(int s) {
        return switch (s) {
            case 1 -> "Prix ↑";
            case 2 -> "Prix ↓";
            case 3 -> "Fin proche";
            default -> "Récentes";
        };
    }

    private void drawLoupe(GuiGraphicsExtractor g, int x, int y, int color) {
        Ui.roundedOutline(g, x, y, 7, 7, 3, color);
        g.fill(x + 6, y + 6, x + 8, y + 8, color);
        g.fill(x + 7, y + 7, x + 9, y + 9, color);
    }

    private void renderSortMenu(GuiGraphicsExtractor g, int x, int y, int w) {
        int h = AuctionFilter.SORTS.length * 15 + 6;
        x = Math.min(x, left + pw - 8 - w);
        Ui.rounded(g, x, y + 2, w, h, 6, 0x60050010);
        Ui.rounded(g, x, y, w, h, 6, 0xF4191228);
        Ui.roundedOutline(g, x, y, w, h, 6, Ui.GOLD);
        for (int i = 0; i < AuctionFilter.SORTS.length; i++) {
            final int s = i;
            int ry = y + 3 + i * 15;
            boolean on = filter.sort() == i, hov = hovered(x + 2, ry, w - 4, 14);
            if (hov || on) Ui.rounded(g, x + 2, ry, w - 4, 14, 4, on ? 0xC0382550 : 0x902C1F42);
            if (on) Ui.diamond(g, x + 8, ry + 7, 2, Ui.GOLD);
            g.text(font, AuctionFilter.SORTS[i], x + 15, ry + 3, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            click(x + 2, ry, w - 4, 14, () -> browse(filter.withSort(s), 0));
        }
    }

    private void renderSidebar(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        Ui.inset(g, x, y, w, h);
        sectionTitle(g, x + 5, y + 6, w - 10, "CATÉGORIES");
        var cats = AuctionFilter.Category.values();
        int ry = y + 18;
        for (int i = 0; i < cats.length; i++) {
            final int c = i;
            boolean on = filter.category() == i, hov = hovered(x + 3, ry, w - 6, 16);
            if (on || hov) Ui.rounded(g, x + 3, ry, w - 6, 16, 5, on ? 0xD0382550 : 0x902C1F42);
            if (on) g.fill(x + 3, ry + 3, x + 5, ry + 13, Ui.GOLD);
            smallItem(g, new ItemStack(CAT_ICONS[i]), x + 8, ry + 2, 12);
            String n = Integer.toString(counts[i]);
            int nw = font.width(n) + 6;
            g.text(font, Ui.fit(cats[i].label, w - 34 - nw), x + 24, ry + 4, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
            Ui.rounded(g, x + w - 7 - nw, ry + 3, nw, 10, 4, counts[i] > 0 ? 0xC0120C1E : 0x60120C1E);
            g.text(font, n, x + w - 4 - nw, ry + 4, counts[i] > 0 ? Ui.MUTED : 0xFF5A5070, false);
            click(x + 3, ry, w - 6, 16, () -> browse(filter.withCategory(c), 0));
            ry += 17;
        }
        // rarete minimale
        ry += 6;
        sectionTitle(g, x + 5, ry, w - 10, "RARETÉ");
        ry += 13;
        var rs = Rarity.values();
        int cell = (w - 10) / 7;
        for (int i = 0; i <= rs.length; i++) {
            final int r = i;
            int bx = x + 5 + i * cell;
            boolean on = filter.minRarity() == i, hov = hovered(bx, ry, cell - 1, 13);
            Ui.rounded(g, bx, ry, cell - 1, 13, 4, on ? 0xD0382550 : hov ? 0x902C1F42 : 0x60201832);
            if (on) Ui.roundedOutline(g, bx, ry, cell - 1, 13, 4, Ui.GOLD);
            if (i == 0) {
                Ui.diamond(g, bx + (cell - 1) / 2, ry + 6, 3, Ui.MUTED);
                Ui.diamond(g, bx + (cell - 1) / 2, ry + 6, 1, 0xFF201832);
            }
            else Ui.diamond(g, bx + (cell - 1) / 2, ry + 6, 3, 0xFF000000 | rs[i - 1].rgb());
            click(bx, ry, cell - 1, 13, () -> browse(filter.withRarity(r), 0));
        }
        ry += 16;
        String lbl = filter.minRarity() == 0 ? "Toutes les raretés" : rs[filter.minRarity() - 1].label + " et +";
        g.text(font, Ui.fit(lbl, w - 10), x + 6, ry, filter.minRarity() == 0 ? 0xFF8A7FA0 : 0xFF000000 | rs[filter.minRarity() - 1].rgb(), false);
        // pour ma classe
        ry += 14;
        boolean on = filter.usable(), hov = hovered(x + 4, ry - 2, w - 8, 13);
        Ui.rounded(g, x + 6, ry - 1, 10, 10, 3, on ? Ui.GOLD : 0xC0120C1E);
        Ui.roundedOutline(g, x + 6, ry - 1, 10, 10, 3, hov ? Ui.GOLD_LIGHT : 0xFF5A5070);
        if (on) g.text(font, "✔", x + 7, ry, 0xFF2A1A08, false);
        g.text(font, Ui.fit("Pour ma classe", w - 26), x + 20, ry, on ? Ui.GOLD_LIGHT : Ui.TEXT, false);
        click(x + 4, ry - 2, w - 8, 13, () -> browse(filter.withUsable(!filter.usable()), 0));
        // rappel des regles en bas
        int by = y + h - 24;
        if (by > ry + 16) {
            g.fill(x + 6, by - 4, x + w - 6, by - 3, Ui.LINE);
            g.text(font, "Taxe vendeur " + Math.round(Auction.TAX * 100) + " %", x + 6, by, 0xFF6E6486, false);
            g.text(font, "Annonces 48 h", x + 6, by + 10, 0xFF6E6486, false);
        }
    }

    private Row selected() {
        for (Row r : rows) if (r.id == selectedId) return r;
        return null;
    }

    /** Fiche detaillee (infobulle RPG du mod) dessinee a l'echelle de la zone. */
    private int drawCard(GuiGraphicsExtractor g, ItemStack stack, int x, int y, int w, int maxH) {
        if (stack.isEmpty()) return 0;
        if (card == null || !ItemStack.isSameItemSameComponents(stack, cardStack)) {
            cardStack = stack.copy();
            card = new RpgTooltip(new RpgTooltip.Data(cardStack));
        }
        int cw = card.getWidth(font), ch = card.getHeight(font);
        float k = Math.min(1f, Math.min(w / (float) cw, maxH / (float) ch));
        g.pose().pushMatrix();
        g.pose().translate(x + (w - cw * k) / 2f, y);
        g.pose().scale(k, k);
        card.extractText(g, font, 0, 0);
        g.pose().popMatrix();
        return Math.round(ch * k);
    }

    private void renderDetail(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        Ui.inset(g, x, y, w, h);
        Row r = selected();
        if (r == null) {
            g.centeredText(font, Component.literal("Choisissez une annonce"), x + w / 2, y + h / 2 - 4, Ui.MUTED);
            return;
        }
        int foot = 64;
        drawCard(g, r.stack, x + 4, y + 4, w - 8, h - foot - 8);
        // pied : vendeur, temps, prix, action
        int fy = y + h - foot;
        g.fill(x + 6, fy - 2, x + w - 6, fy - 1, Ui.LINE);
        g.text(font, Ui.fit("Vendeur : " + r.seller, w - 12), x + 6, fy + 2, Ui.MUTED, false);
        String tl = "Expire dans " + timeLeft(r.left);
        g.text(font, tl, x + 6, fy + 12, timeColor(r.left), false);
        miniBar(g, x + 6, fy + 22, w - 12, r.left / (float) Auction.DURATION_MS, timeColor(r.left));
        boolean afford = wallet >= r.price;
        priceTag(g, r.price, x + w - 6, fy + 2, afford ? 0xFFFFD040 : Ui.RED);
        String rest = afford ? "Il vous restera " + gold(wallet - r.price) : "Il manque " + gold(r.price - wallet) + " or";
        g.text(font, Ui.fit(rest, w - 12), x + 6, fy + 28, afford ? 0xFF8A7FA0 : 0xFFD06A6A, false);
        boolean confirming = confirmId == r.id && ShowClock.nanos() / 1_000_000L < confirmUntil;
        String label = !afford ? "Or insuffisant" : confirming ? "Confirmer l'achat" : "Acheter";
        goldButton(g, x + 6, fy + 40, w - 12, 18, label, afford, confirming ? 0xFF3AA05A : Ui.GOLD, () -> {
            if (r.price >= 1000 && !(confirmId == r.id && ShowClock.nanos() / 1_000_000L < confirmUntil)) {
                confirmId = r.id;
                confirmUntil = ShowClock.nanos() / 1_000_000L + 3000;
                return;
            }
            confirmId = -1;
            send(Auction.ACT_BUY, r.id, search.getValue(), page);
        });
    }

    // ------------------------------------------------------------------ vendre

    private void renderSell(GuiGraphicsExtractor g) {
        var player = Minecraft.getInstance().player;
        if (sellSlot < 0) sellSlot = player.getInventory().getSelectedSlot();
        var bags = com.mmorpg.server.Backpacks.decode(com.mmorpg.client.ClientData.DATA.backpacks, player.level().registryAccess());
        int inventorySize = 36 + com.mmorpg.server.Backpacks.capacity(bags), invPages = (inventorySize + 35) / 36;
        inventoryPage = Math.clamp(inventoryPage, 0, invPages - 1);
        if (sellSlot >= inventorySize) sellSlot = 0;
        java.util.function.IntFunction<ItemStack> stackAt = slot -> slot < 36 ? player.getInventory().getItem(slot) : bags.getItem(slot - 34);
        ItemStack held = stackAt.apply(sellSlot);
        int y0 = top + 52, bottom = top + ph - 8;
        int x0 = left + 8, cell = Math.min(26, (pw / 2 - 26) / 9), gridW = 9 * cell + 12;
        // inventaire
        Ui.inset(g, x0, y0, gridW, bottom - y0);
        sectionTitle(g, x0 + 5, y0 + 6, gridW - 10, invPages > 1 ? "INVENTAIRE " + (inventoryPage + 1) + "/" + invPages : "INVENTAIRE");
        if (invPages > 1) {
            button(g, x0 + gridW - 38, y0 + 3, 15, 13, "‹", inventoryPage > 0, Ui.GOLD, () -> inventoryPage--);
            button(g, x0 + gridW - 21, y0 + 3, 15, 13, "›", inventoryPage + 1 < invPages, Ui.GOLD, () -> inventoryPage++);
        }
        int gy = y0 + 20;
        for (int i = 0; i < 36 && inventoryPage * 36 + i < inventorySize; i++) {
            int slot = inventoryPage == 0 ? (i < 27 ? i + 9 : i - 27) : inventoryPage * 36 + i;
            int sx = x0 + 6 + (i % 9) * cell, sy = gy + (i / 9) * cell + (i >= 27 && inventoryPage == 0 ? 4 : 0);
            ItemStack stack = stackAt.apply(slot);
            boolean sel = slot == sellSlot, hov = hovered(sx, sy, cell - 2, cell - 2);
            if (stack.isEmpty()) {
                Ui.rounded(g, sx, sy, cell - 2, cell - 2, 4, 0x80120C1E);
                Ui.roundedOutline(g, sx, sy, cell - 2, cell - 2, 4, 0xFF2A2438);
            } else {
                rarityBox(g, stack, sx, sy, cell - 2);
                click(sx, sy, cell - 2, cell - 2, () -> sellSlot = slot);
                if (hov) g.setTooltipForNextFrame(font, stack, mouseX, mouseY);
            }
            if (sel) {
                Ui.roundedOutline(g, sx - 1, sy - 1, cell, cell, 5, Ui.GOLD_LIGHT);
                Ui.roundedOutline(g, sx - 2, sy - 2, cell + 2, cell + 2, 6, Ui.withAlpha(0xE2B85A, 0x60));
            }
        }
        if (inventoryPage == 0) {
            int hy = gy + 3 * cell + 1;
            g.fill(x0 + 8, hy, x0 + gridW - 8, hy + 1, 0x60E2B85A);
        }
        int ty = gy + 4 * cell + 10;
        if (ty + 20 < bottom) {
            Ui.wrap(g, "Cliquez sur un objet pour le préparer. Toute la pile sera mise en vente.", x0 + 7, ty, gridW - 14, 0xFF6E6486);
        }

        // fiche de vente
        int dx = x0 + gridW + 6, dw = left + pw - 8 - dx;
        Ui.inset(g, dx, y0, dw, bottom - y0);
        sectionTitle(g, dx + 5, y0 + 6, dw - 10, "FICHE DE VENTE");
        int recapH = 96;
        boolean side = dw >= 230;      // fiche a gauche, prix et recapitulatif a droite
        int cw = side ? Math.min(180, (dw - 16) / 2) : dw - 10;
        int cardMax = side ? bottom - y0 - 54 : bottom - y0 - 20 - recapH - 40;
        int used;
        if (held.isEmpty()) {
            used = 30;
            g.centeredText(font, Component.literal("Aucun objet choisi"), dx + dw / 2, y0 + 30, Ui.MUTED);
        } else used = drawCard(g, held, dx + 5, y0 + 18, cw, cardMax);
        int rx = dx + 5 + cw + 6, rw = dx + dw - 5 - rx;
        long value = 0;
        try {
            value = price.getValue().isEmpty() ? 0 : Long.parseLong(price.getValue());
        } catch (NumberFormatException ignored) {
        }
        final long p = value;
        int ry;
        if (side) {
            ry = y0 + 18;
        } else {
            rx = dx + 5;
            rw = dw - 10;
            ry = y0 + 22 + used;
        }
        // champ de prix
        g.text(font, "PRIX TOTAL", rx, ry, Ui.GOLD, false);
        ry += 11;
        boolean focus = price.isFocused();
        Ui.rounded(g, rx, ry, rw, 18, 6, 0xC0120C1E);
        Ui.roundedOutline(g, rx, ry, rw, 18, 6, focus ? Ui.GOLD : 0xFF3B3350);
        coin(g, rx + 4, ry + 3, 12);
        price.setX(rx + 20);
        price.setY(ry + 5);
        price.setWidth(rw - 24);
        click(rx, ry, rw, 18, () -> setFocused(price));
        ry += 21;
        long[] steps = {10, 100, 1000, 10000};
        int bw = (rw - 3 * 3) / 4;
        for (int i = 0; i < steps.length; i++) {
            long st = steps[i];
            String lb = "+" + (st >= 1000 ? st / 1000 + "k" : st);
            button(g, rx + i * (bw + 3), ry, bw, 14, lb, true, 0xFF6A5A9A, () -> price.setValue(Long.toString(Math.min(Auction.MAX_PRICE, p + st))));
        }
        ry += 17;
        button(g, rx, ry, rw, 13, "Effacer", p > 0, 0xFF9A4A3A, () -> price.setValue(""));
        ry += 18;
        // recapitulatif
        long tax = p > 0 ? Math.round(p * Auction.TAX) : 0, net = p > 0 ? Math.max(1, p - tax) : 0;
        Ui.rounded(g, rx, ry, rw, 54, 6, 0x90221738);
        Ui.roundedOutline(g, rx, ry, rw, 54, 6, 0x887D659D);
        recapLine(g, rx + 5, ry + 4, rw - 10, "Prix", gold(p), Ui.TEXT);
        recapLine(g, rx + 5, ry + 15, rw - 10, "Taxe " + Math.round(Auction.TAX * 100) + " %", tax > 0 ? "-" + gold(tax) : "0", 0xFFD06A6A);
        g.fill(rx + 5, ry + 26, rx + rw - 5, ry + 27, Ui.LINE);
        recapLine(g, rx + 5, ry + 30, rw - 10, "Vous recevrez", gold(net), 0xFF7CE08A);
        String slots = "Durée 48 h · " + mine.size() + "/" + maxListings;
        g.text(font, Ui.fit(slots, rw - 10), rx + 5, ry + 41, 0xFF6E6486, false);

        boolean full = mine.size() >= maxListings;
        boolean can = !held.isEmpty() && p > 0 && p <= Auction.MAX_PRICE && !full;
        String label = full ? "Annonces pleines" : held.isEmpty() ? "Choisissez un objet" : p <= 0 ? "Indiquez un prix" : "Mettre en vente";
        goldButton(g, dx + 5, bottom - 26, dw - 10, 20, label, can, Ui.GOLD, () -> {
            send(Auction.ACT_SELL, p, "slot:" + sellSlot + ":" + Auction.saleFingerprint(held, player.level().registryAccess()), 0);
            price.setValue("");
        });
    }

    private void recapLine(GuiGraphicsExtractor g, int x, int y, int w, String label, String value, int color) {
        g.text(font, label, x, y, Ui.MUTED, false);
        g.text(font, value, x + w - font.width(value), y, color, false);
    }

    // ------------------------------------------------------------------ mes annonces

    private void renderMine(GuiGraphicsExtractor g) {
        int y0 = top + 52, bottom = top + ph - 8;
        int sideW = detailW(), lx = left + 8, lw = pw - 16 - sideW - 6;
        Ui.inset(g, lx, y0, lw, bottom - y0);
        sectionTitle(g, lx + 5, y0 + 6, lw - 10, "MES ANNONCES  " + mine.size() + " / " + maxListings);
        int ch = 30, ly = y0 + 20, fit = Math.max(1, (bottom - ly - 4) / ch);
        if (mine.isEmpty()) {
            smallItem(g, new ItemStack(Items.WRITABLE_BOOK), lx + lw / 2 - 8, y0 + 60, 16);
            g.centeredText(font, Component.literal("Vous n'avez aucune annonce en cours."), lx + lw / 2, y0 + 82, Ui.MUTED);
            button(g, lx + lw / 2 - 50, y0 + 96, 100, 16, "Vendre un objet", true, Ui.GOLD, () -> tab = 1);
        }
        for (int i = 0; i < mine.size() && i < fit; i++) {
            Row r = mine.get(i);
            int ry = ly + i * ch, rx = lx + 4, rw = lw - 8;
            Rarity rar = AuctionFilter.rarity(r.stack);
            int rgb = 0xFF000000 | rar.rgb();
            boolean hov = hovered(rx, ry, rw, ch - 3);
            Ui.rounded(g, rx, ry, rw, ch - 3, 5, hov ? 0xC02C1F42 : 0x70221738);
            g.fill(rx + 1, ry + 4, rx + 3, ry + ch - 7, rgb);
            rarityBox(g, r.stack, rx + 6, ry + 2, ch - 7);
            int nx = rx + ch + 2, bw = 56, nameW = rw - (nx - rx) - bw - 70;
            g.text(font, Ui.fit(r.stack.getHoverName().getString() + (r.stack.getCount() > 1 ? " ×" + r.stack.getCount() : ""), nameW), nx, ry + 4, rgb, false);
            String tl = "Reste " + timeLeft(r.left);
            g.text(font, tl, nx, ry + 15, timeColor(r.left), false);
            miniBar(g, nx + font.width(tl) + 6, ry + 18, Math.max(10, nameW - font.width(tl) - 6), r.left / (float) Auction.DURATION_MS, timeColor(r.left));
            priceTag(g, r.price, rx + rw - bw - 10, ry + 9, 0xFFFFD040);
            button(g, rx + rw - bw - 4, ry + 5, bw, 16, "Retirer", true, 0xFF9A4A3A, () -> send(Auction.ACT_CANCEL, r.id, "", 0));
            if (hov && !hovered(rx + rw - bw - 4, ry + 5, bw, 16)) g.setTooltipForNextFrame(font, r.stack, mouseX, mouseY);
        }
        // comptoir
        int sx = lx + lw + 6;
        Ui.inset(g, sx, y0, sideW, bottom - y0);
        sectionTitle(g, sx + 5, y0 + 6, sideW - 10, "COMPTOIR");
        int cy = y0 + 24;
        coin(g, sx + sideW / 2 - 12, cy, 24);
        cy += 30;
        Ui.scaledText(g, gold(earnings), sx + sideW / 2f, cy, 1.4f, earnings > 0 ? 0xFFFFD040 : 0xFF6E6486, true);
        cy += 15;
        g.centeredText(font, Component.literal("or en attente"), sx + sideW / 2, cy, Ui.MUTED);
        cy += 14;
        g.centeredText(font, Component.literal(returns > 0 ? returns + " objet(s) rendu(s)" : "Aucun objet rendu"), sx + sideW / 2, cy, returns > 0 ? Ui.TEXT : 0xFF6E6486);
        cy += 16;
        boolean waiting = earnings > 0 || returns > 0;
        goldButton(g, sx + 6, cy, sideW - 12, 18, waiting ? "Tout récupérer" : "Rien à récupérer", waiting, Ui.GOLD, () -> send(Auction.ACT_CLAIM, 0, "", 0));
        cy += 28;
        long value = 0;
        for (Row r : mine) value += r.price;
        g.fill(sx + 6, cy - 4, sx + sideW - 6, cy - 3, Ui.LINE);
        recapLine(g, sx + 6, cy + 2, sideW - 12, "En vente", Integer.toString(mine.size()), Ui.TEXT);
        recapLine(g, sx + 6, cy + 13, sideW - 12, "Valeur totale", gold(value), 0xFFFFD040);
        recapLine(g, sx + 6, cy + 24, sideW - 12, "Net après taxe", gold(value - Math.round(value * Auction.TAX)), 0xFF7CE08A);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        if (tab == 0 && !sortOpen) {
            scroll = Math.max(0, scroll - (int) Math.signum(sy));
            return true;
        }
        return super.mouseScrolled(x, y, sx, sy);
    }

    @Override
    public boolean keyPressed(net.minecraft.client.input.KeyEvent event) {
        if (tab == 0 && search.isFocused() && event.isConfirmation()) {      // Entree : lancer la recherche
            browse(filter, 0);
            return true;
        }
        return super.keyPressed(event);
    }
}
