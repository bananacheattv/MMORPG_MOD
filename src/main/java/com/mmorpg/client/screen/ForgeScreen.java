package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.crafting.ForgeRecipes;
import com.mmorpg.item.ItemTooltips;
import com.mmorpg.item.RpgEquipment;
import com.mmorpg.item.RpgMaterialItem;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.Rarity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Forge Arcanique : fabrication (recettes par categorie) et amelioration des equipements (+1 a +20). */
public class ForgeScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }
    @Override protected String backdrop() { return "forge_header"; }

    private static int tab = 0;
    private static boolean classOnly = true;
    private static String selectedRecipe;
    private final BlockPos pos;
    private EditBox search;
    private int scroll;
    private int detailScroll, detailMaxScroll;
    private String detailRecipe;
    private int upgradeSlot = -1;
    /** Utiliser le trefle du palier (reussite garantie) lors de la prochaine amelioration. */
    private static boolean useClover = true;

    /** Ouverture animee : une fois par session de jeu (toujours en vitrine de captures). */
    private static boolean introPlayed;
    private com.mmorpg.client.ui.ForgeCinematic.Intro intro;
    private com.mmorpg.client.ui.ForgeCinematic.Craft craft;
    private int[] craftButton;
    /** Commande de fabrication envoyee au serveur a l'explosion de l'animation (ou a la fermeture). */
    private Payloads.ForgeAction pendingCraft;

    public ForgeScreen(BlockPos pos) {
        super("Forge Arcanique");
        this.pos = pos;
        if (!introPlayed || !System.getProperty("mmorpg.showcase", "").isEmpty()) {
            introPlayed = true;
            intro = new com.mmorpg.client.ui.ForgeCinematic.Intro();
        }
    }

    private boolean animating() {
        return intro != null || craft != null;
    }

    @Override
    public void tick() {
        super.tick();
        if (intro != null) {
            intro.tick();
            if (intro.done()) intro = null;
        }
        if (craft != null) {
            craft.tick();
            if (craft.revealed()) flushCraft();
        }
    }

    private void flushCraft() {
        if (pendingCraft != null) ClientNet.send(pendingCraft);
        pendingCraft = null;
    }

    private void startCraft(ForgeRecipes.Recipe r, int times) {
        List<ItemStack> mats = new ArrayList<>();
        for (ForgeRecipes.Ingredient ing : r.ingredients()) mats.add(new ItemStack(ing.resolve(), ing.count()));
        if (r.gold() > 0) mats.add(new ItemStack(ModItems.PIECE_OR.get()));
        craft = new com.mmorpg.client.ui.ForgeCinematic.Craft(new ItemStack(r.resultItem(), r.count() * times), mats,
                rarityOf(r.resultItem()).color, times > 1);
        craftButton = null;
        pendingCraft = new Payloads.ForgeAction(Payloads.ForgeAction.CRAFT, r.id(), times, pos);
    }

    /** Vitrine de captures : joue l'animation de fabrication sans rien envoyer au serveur. */
    public void previewCraft(String recipeId) {
        if (System.getProperty("mmorpg.showcase", "").isEmpty()) throw new IllegalStateException("Private preview");
        intro = null;
        startCraft(ForgeRecipes.get(recipeId), 1);
        pendingCraft = null;
    }

    @Override
    public boolean mouseClicked(net.minecraft.client.input.MouseButtonEvent event, boolean doubleClick) {
        if (intro != null) {
            intro = null;
            return true;
        }
        if (craft != null) {
            if (!craft.revealed()) {
                craft.skip();
                flushCraft();
            } else if (craftButton != null && Ui.in(event.x(), event.y(), craftButton[0], craftButton[1], craftButton[2], craftButton[3])) {
                playClick();
                craft = null;
            }
            return true;
        }
        return super.mouseClicked(event, doubleClick);
    }

    @Override
    public boolean keyPressed(net.minecraft.client.input.KeyEvent event) {
        if (!animating()) return super.keyPressed(event);
        if (intro != null) intro = null;
        else if (!craft.revealed()) {
            craft.skip();
            flushCraft();
        } else if (event.isEscape() || event.isConfirmation()) craft = null;
        return true;
    }

    @Override
    public void removed() {
        flushCraft();
        super.removed();
    }

    @Override
    protected void renderOverlay(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (craft != null) craftButton = craft.render(g, font, left, top, pw, ph, a, mx, my);
        if (intro != null) intro.render(g, font, width, height, a);
    }

    @Override
    protected void init() {
        super.init();
        search = new EditBox(this.font, left + 10, top + 52, 150, 14, Component.literal("Recherche"));
        search.setHint(Component.literal("Rechercher...").withColor(0xFF807868));
        search.setMaxLength(40);
        search.setResponder(s -> scroll = 0);
        this.addRenderableWidget(search);
    }

    @Override
    public boolean mouseScrolled(double x, double y, double sx, double sy) {
        if (tab < ForgeRecipes.Category.values().length && x >= left + 232 && x < left + pw - 8
                && y >= top + 46 && y < top + ph - 30) {
            detailScroll = Math.clamp(detailScroll - (int) Math.signum(sy) * 18, 0, detailMaxScroll);
        } else scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }

    private static int count(Inventory inv, Item item) {
        int n = 0;
        for (ItemStack s : inv) {
            if (s.is(item) && RpgEquipment.upgrade(s) == 0) n += s.getCount();
        }
        return n;
    }

    private static Rarity rarityOf(Item item) {
        if (item instanceof RpgEquipment eq) return eq.rpgDef().rarity();
        if (item instanceof RpgMaterialItem m) return m.rarity();
        return Rarity.COMMUN;
    }

    private static boolean canCraft(Inventory inv, ForgeRecipes.Recipe r) {
        if (!com.mmorpg.crafting.ForgeProgression.unlocked(ClientData.DATA, r)) return false;
        if (ClientData.DATA.level < r.level()) return false;
        if (ClientData.DATA.gold < r.gold()) return false;
        for (ForgeRecipes.Ingredient ing : r.ingredients()) {
            if (count(inv, ing.resolve()) < ing.count()) return false;
        }
        return true;
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (animating()) {      // pas de survol ni d'infobulle sous l'animation
            mouseX = -10000;
            mouseY = -10000;
        }
        Ui.panel(g, left, top, pw, ph);
        Ui.title(g, left + pw / 2, top + 8, "FORGE ARCANIQUE", Ui.GOLD_LIGHT);
        ForgeRecipes.Category[] cats = ForgeRecipes.Category.values();
        int tabs = cats.length + 1;
        int tw = (pw - 16) / tabs;
        for (int i = 0; i < tabs; i++) {
            final int t = i;
            String label = i < cats.length ? cats[i].label : "Amélioration";
            button(g, left + 8 + i * tw, top + 24, tw - 3, 16, label, true, tab == i ? 0xFFE2B85A : 0xFF3B3350, () -> {
                tab = t;
                scroll = 0;
            });
        }
        Inventory inv = Minecraft.getInstance().player.getInventory();
        long gold = ClientData.DATA.gold;
        String goldTxt = "Or : " + gold;
        g.item(new ItemStack(ModItems.PIECE_OR.get()), left + pw - 24 - font.width(goldTxt), top + 4);
        g.text(font, goldTxt, left + pw - 8 - font.width(goldTxt), top + 9, 0xFFFFD040, true);
        search.visible = tab < cats.length && !animating();
        if (tab < cats.length) {
            renderRecipes(g, inv, cats[tab]);
        } else {
            renderUpgrade(g, inv);
        }
    }

    // ================================================================== fabrication

    private void renderRecipes(GuiGraphicsExtractor g, Inventory inv, ForgeRecipes.Category cat) {
        int x0 = left + 8;
        int listTop = top + 70;
        int lw = 156;
        String filterLabel = classOnly ? "Ma classe" : "Toutes";
        button(g, left + 166, top + 51, 54, 16, filterLabel, true, classOnly ? 0xFF3A5A2A : 0xFF3B3350, () -> classOnly = !classOnly);
        List<ForgeRecipes.Recipe> list = new ArrayList<>();
        String q = search.getValue().toLowerCase(Locale.ROOT).strip();
        PlayerClass cls = ClientData.DATA.playerClass;
        for (ForgeRecipes.Recipe r : ForgeRecipes.byCategory(cat)) {
            if (classOnly && r.playerClass() != PlayerClass.NONE && r.playerClass() != cls) continue;
            Item item = r.resultItem();
            String name = new ItemStack(item).getHoverName().getString().toLowerCase(Locale.ROOT);
            if (!q.isEmpty() && !name.contains(q)) continue;
            list.add(r);
        }
        list.sort(java.util.Comparator.<ForgeRecipes.Recipe>comparingInt(r -> r.id().equals("pioche_debutant") ? 0 : r.id().equals("houe_debutant") ? 1 : 2).thenComparingInt(ForgeRecipes.Recipe::level).thenComparing(ForgeRecipes.Recipe::id));
        int rowH = 30;
        int visible = (top + ph - 10 - listTop) / rowH;
        scroll = Math.min(scroll, Math.max(0, list.size() - visible));
        if (selectedRecipe == null || list.stream().noneMatch(r -> r.id().equals(selectedRecipe))) {
            selectedRecipe = list.isEmpty() ? null : list.get(0).id();
        }
        for (int i = 0; i < Math.min(visible, list.size() - scroll); i++) {
            ForgeRecipes.Recipe r = list.get(i + scroll);
            int ry = listTop + i * rowH;
            Item item = r.resultItem();
            Rarity rar = rarityOf(item);
            boolean sel = r.id().equals(selectedRecipe);
            Ui.frame(g, x0, ry, lw + 56, rowH - 2, rar.color, sel || hovered(x0, ry, lw + 56, rowH - 2));
            Ui.itemBox(g, font, new ItemStack(item, r.count()), x0 + 2, ry + 2, rowH - 6);
            String name = new ItemStack(item).getHoverName().getString();
            g.text(font, font.plainSubstrByWidth(name, lw + 20 - 10), x0 + rowH + 3, ry + 10, rar.color, false);
            boolean ok = canCraft(inv, r);
            Ui.diamond(g, x0 + lw + 50, ry + 13, 2, ok ? Ui.GREEN : 0xFF5A3A3A);
            String lv = String.valueOf(r.level());
            g.text(font, lv, x0 + lw + 44 - font.width(lv), ry + 10, ClientData.DATA.level >= r.level() ? Ui.MUTED : Ui.RED, false);
            final String id = r.id();
            click(x0, ry, lw + 56, rowH - 2, () -> selectedRecipe = id);
        }
        if (list.isEmpty()) {
            g.text(font, "Aucune recette.", x0 + 4, listTop + 4, Ui.MUTED, false);
        }

        // details
        int dx = left + 232;
        int dw = left + pw - 8 - dx;
        int dy = top + 46;
        int dh = ph - 46 - 8;
        Ui.inset(g, dx, dy, dw, dh);
        ForgeRecipes.Recipe r = ForgeRecipes.get(selectedRecipe);
        if (r == null) return;
        Item item = r.resultItem();
        ItemStack stack = new ItemStack(item, r.count());
        g.pose().pushMatrix();
        g.pose().translate(dx + 6, dy + 6);
        g.pose().scale(2f, 2f);
        g.item(stack, 0, 0);
        g.pose().popMatrix();
        if (hovered(dx + 6, dy + 6, 32, 32)) g.setTooltipForNextFrame(font, stack, mouseX, mouseY);
        Rarity rar = rarityOf(item);
        g.text(font, font.plainSubstrByWidth(stack.getHoverName().getString() + (r.count() > 1 ? " x" + r.count() : ""), dw - 48), dx + 42, dy + 8, rar.color, true);
        g.text(font, rar.label + " — Niveau " + r.level(), dx + 42, dy + 19, ClientData.DATA.level >= r.level() ? Ui.MUTED : Ui.RED, false);
        if (!r.id().equals(detailRecipe)) { detailRecipe = r.id(); detailScroll = 0; }
        int contentTop = dy + 40, contentBottom = dy + dh - 27;
        g.enableScissor(dx + 1, contentTop, dx + dw - 1, contentBottom);
        int ty = dy + 44 - detailScroll;
        if (!com.mmorpg.crafting.ForgeProgression.unlocked(ClientData.DATA, r)) {
            var gate = com.mmorpg.job.Job.gateFor(r.id());
            g.text(font, font.plainSubstrByWidth(gate != null ? "Métier requis : " + gate.job().label + " niveau " + gate.level() : "Parchemin : " + new ItemStack(item).getHoverName().getString(), dw - 12), dx + 6, ty, Ui.RED, false);
            ty += 12;
        }
        if (item instanceof RpgEquipment eq) {
            List<Component> stats = new ArrayList<>();
            ItemTooltips.statLines(eq.rpgDef().stats(), 1.0, stats::add);
            for (int i = 0; i < Math.min(5, stats.size()); i++) {
                g.text(font, stats.get(i), dx + 6, ty, 0xFFFFFFFF, false);
                ty += 9;
            }
            if (stats.size() > 5) {
                g.text(font, "…", dx + 6, ty, Ui.MUTED, false);
                ty += 9;
            }
            ty += 3;
        }
        Ui.header(g, dx + 6, ty, dw - 12, "MATÉRIAUX");
        ty += 14;
        for (ForgeRecipes.Ingredient ing : r.ingredients()) {
            Item it = ing.resolve();
            int have = count(inv, it);
            ItemStack is = new ItemStack(it);
            g.item(is, dx + 6, ty - 4);
            g.text(font, font.plainSubstrByWidth(is.getHoverName().getString(), dw - 70), dx + 26, ty, Ui.TEXT, false);
            String c = have + "/" + ing.count();
            g.text(font, c, dx + dw - 6 - font.width(c), ty, have >= ing.count() ? Ui.GREEN : Ui.RED, true);
            if (mouseY >= contentTop && mouseY < contentBottom && hovered(dx + 6, ty - 4, 16, 16)) g.setTooltipForNextFrame(font, is, mouseX, mouseY);
            ty += 17;
        }
        if (r.gold() > 0) {
            g.item(new ItemStack(ModItems.PIECE_OR.get()), dx + 6, ty - 4);
            g.text(font, "Pièces d'or", dx + 26, ty, Ui.TEXT, false);
            long have = ClientData.DATA.gold;
            String c = have + "/" + r.gold();
            g.text(font, c, dx + dw - 6 - font.width(c), ty, have >= r.gold() ? Ui.GREEN : Ui.RED, true);
        }
        detailMaxScroll = Math.max(0, ty + detailScroll + (r.gold() > 0 ? 16 : 0) - contentBottom);
        detailScroll = Math.min(detailScroll, detailMaxScroll);
        g.disableScissor();
        if (detailMaxScroll > 0) {
            int track = contentBottom - contentTop;
            int thumb = Math.max(14, track * track / (track + detailMaxScroll));
            int offset = (track - thumb) * detailScroll / detailMaxScroll;
            g.fill(dx + dw - 3, contentTop + offset, dx + dw - 1, contentTop + offset + thumb, Ui.GOLD);
        }
        boolean ok = canCraft(inv, r);
        int by = dy + dh - 22;
        button(g, dx + 6, by, dw - 62, 16, "Fabriquer", ok, 0xFF2A6A3A,
                () -> startCraft(r, 1));
        button(g, dx + dw - 52, by, 46, 16, "x5", ok, 0xFF2A5A4A,
                () -> startCraft(r, 5));
    }

    // ================================================================== amelioration

    private void renderUpgrade(GuiGraphicsExtractor g, Inventory inv) {
        int x0 = left + 8;
        int listTop = top + 48;
        int lw = 212;
        List<Integer> slots = new ArrayList<>();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (inv.getItem(i).getItem() instanceof RpgEquipment || com.mmorpg.mine.ToolRunes.tool(inv.getItem(i))) slots.add(i);
        }
        g.text(font, "Équipements de votre inventaire :", x0, listTop - 2, Ui.GOLD, false);
        int rowH = 30;
        int visible = (top + ph - 10 - listTop - 10) / rowH;
        scroll = Math.min(scroll, Math.max(0, slots.size() - visible));
        if (!slots.contains(upgradeSlot)) upgradeSlot = slots.isEmpty() ? -1 : slots.get(0);
        for (int i = 0; i < Math.min(visible, slots.size() - scroll); i++) {
            int slot = slots.get(i + scroll);
            ItemStack s = inv.getItem(slot);
            int color=s.getItem() instanceof RpgEquipment equipment?equipment.rpgDef().rarity().color:Ui.GOLD;
            int ry = listTop + 10 + i * rowH;
            Ui.frame(g, x0, ry, lw, rowH - 2, color, slot == upgradeSlot || hovered(x0, ry, lw, rowH - 2));
            Ui.itemBox(g, font, s, x0 + 2, ry + 2, rowH - 6);
            g.text(font, font.plainSubstrByWidth(s.getHoverName().getString(), lw - 40), x0 + rowH + 3, ry + 10, color, false);
            click(x0, ry, lw, rowH - 2, () -> upgradeSlot = slot);
        }
        if (slots.isEmpty()) g.text(font, "Aucun équipement RPG dans l'inventaire.", x0, listTop + 14, Ui.MUTED, false);

        int dx = left + 232;
        int dw = left + pw - 8 - dx;
        int dy = top + 46;
        int dh = ph - 46 - 8;
        Ui.inset(g, dx, dy, dw, dh);
        if (upgradeSlot < 0) return;
        ItemStack s = inv.getItem(upgradeSlot);
        if (com.mmorpg.mine.ToolRunes.tool(s)) {renderRunes(g,inv,s,dx,dy,dw,dh);return;}
        if (!(s.getItem() instanceof RpgEquipment eq)) return;
        button(g, dx + dw - 70, dy + 4, 66, 14, affixMode ? "◂ Amélior." : "Affixes ▸", true, 0xFF3A3A6A, () -> affixMode = !affixMode);
        if (affixMode) {renderAffixes(g, inv, s, eq, dx, dy, dw, dh);return;}
        int cur = RpgEquipment.upgrade(s);
        g.pose().pushMatrix();
        g.pose().translate(dx + 6, dy + 6);
        g.pose().scale(2f, 2f);
        g.item(s, 0, 0);
        g.pose().popMatrix();
        if (hovered(dx + 6, dy + 6, 32, 32)) g.setTooltipForNextFrame(font, s, mouseX, mouseY);
        g.text(font, font.plainSubstrByWidth(s.getHoverName().getString(), dw - 48), dx + 42, dy + 8, eq.rpgDef().rarity().color, true);
        int ty = dy + 44;
        if (cur >= RpgEquipment.MAX_UPGRADE) {
            g.text(font, "Amélioration maximale atteinte (+" + RpgEquipment.MAX_UPGRADE + ").", dx + 6, ty, Ui.GOLD, false);
            return;
        }
        int target = cur + 1;
        Ui.scaledText(g, "+" + cur + "  →  +" + target, dx + dw / 2f, dy + 22, 1.4f, 0xFFFFD040, true);
        g.text(font, "Statistiques : +" + Math.round(cur * RpgEquipment.UPGRADE_BONUS * 100) + " % → +" + Math.round(target * RpgEquipment.UPGRADE_BONUS * 100) + " %", dx + 6, ty, Ui.TEXT, false);
        ty += 12;
        // trefle du palier vise (+1 a +4, +5 a +8...) : s'il est utilise, la reussite est garantie
        Item cloverItem = ModItems.get(ForgeRecipes.cloverFor(target));
        int haveClover = count(inv, cloverItem);
        boolean withClover = useClover && haveClover > 0 && ForgeRecipes.UPGRADE_CHANCE[target - 1] < 100;   // inutile a 100 %
        String cloverId = withClover ? ForgeRecipes.cloverFor(target) : "";
        int chance = withClover ? 100 : ForgeRecipes.UPGRADE_CHANCE[target - 1];
        g.text(font, "Chance de réussite : " + chance + " %" + (withClover ? " (trèfle)" : ""), dx + 6, ty,
                chance >= 70 ? Ui.GREEN : chance >= 40 ? 0xFFFFC040 : Ui.RED, true);
        ty += 14;
        Item stone = ForgeRecipes.upgradeNeedsSuperior(target) ? ModItems.PIERRE_AMELIORATION_SUP.get() : ModItems.PIERRE_AMELIORATION.get();
        int haveStone = count(inv, stone);
        ItemStack stoneStack = new ItemStack(stone);
        g.item(stoneStack, dx + 6, ty - 4);
        g.text(font, font.plainSubstrByWidth(stoneStack.getHoverName().getString(), dw - 70), dx + 26, ty, Ui.TEXT, false);
        g.text(font, haveStone + "/1", dx + dw - 6 - font.width(haveStone + "/1"), ty, haveStone >= 1 ? Ui.GREEN : Ui.RED, true);
        ty += 18;
        int goldCost = ForgeRecipes.upgradeGold(target);
        long haveGold = ClientData.DATA.gold;
        g.item(new ItemStack(ModItems.PIECE_OR.get()), dx + 6, ty - 4);
        g.text(font, "Pièces d'or", dx + 26, ty, Ui.TEXT, false);
        String gc = haveGold + "/" + goldCost;
        g.text(font, gc, dx + dw - 6 - font.width(gc), ty, haveGold >= goldCost ? Ui.GREEN : Ui.RED, true);
        ty += 18;
        int[] range = ForgeRecipes.cloverRange(ForgeRecipes.cloverFor(target));
        ItemStack cloverStack = new ItemStack(cloverItem);
        g.item(cloverStack, dx + 6, ty - 4);
        String n = haveClover + "";
        g.text(font, font.plainSubstrByWidth(cloverStack.getHoverName().getString(), dw - 92 - font.width(n)), dx + 26, ty,
                withClover ? Ui.GREEN : Ui.MUTED, false);
        g.text(font, n, dx + dw - 56 - font.width(n), ty, haveClover > 0 ? Ui.TEXT : Ui.RED, true);
        button(g, dx + dw - 50, ty - 4, 44, 14, useClover ? "Utilisé" : "Non", haveClover > 0, useClover ? 0xFF3A6A2A : 0xFF4A3A2A,
                () -> useClover = !useClover);
        if (hovered(dx + 6, ty - 4, dw - 58, 16)) {
            g.setTooltipForNextFrame(font, Component.literal(cloverStack.getHoverName().getString() + " : réussite garantie de +" + range[0]
                    + " à +" + range[1] + " (consommé)."), mouseX, mouseY);
        }
        ty += 18;
        if (withClover) {
            Ui.wrap(g, "Réussite garantie par le trèfle (palier +" + range[0] + " à +" + range[1] + ").", dx + 6, ty, dw - 12, Ui.GREEN);
        } else if (cur >= 5) {
            Ui.wrap(g, "Attention : en cas d'échec, l'objet perd un niveau d'amélioration.", dx + 6, ty, dw - 12, 0xFFFF8060);
        } else {
            Ui.wrap(g, "En cas d'échec, seule la pierre est perdue.", dx + 6, ty, dw - 12, Ui.MUTED);
        }
        boolean ok = haveStone >= 1 && haveGold >= goldCost;
        final int slot = upgradeSlot;
        button(g, dx + 6, dy + dh - 22, dw - 12, 16, "Améliorer", ok, 0xFF7A5A1A,
                () -> ClientNet.send(new Payloads.ForgeAction(Payloads.ForgeAction.UPGRADE, cloverId, slot, pos)));
    }
    private boolean affixMode;
    private int rfFrom, rfTo = 1;

    private void renderAffixes(GuiGraphicsExtractor g, Inventory inv, ItemStack s, RpgEquipment eq, int dx, int dy, int dw, int dh) {
        var def = eq.rpgDef();
        g.item(s, dx + 6, dy + 6);
        g.text(font, font.plainSubstrByWidth(s.getHoverName().getString(), dw - 100), dx + 27, dy + 9, def.rarity().color, false);
        int ty = dy + 26;
        var aff = com.mmorpg.item.Affixes.affixes(s);
        g.text(font, "Affixes", dx + 6, ty, Ui.GOLD, false);
        ty += 11;
        if (aff.isEmpty()) {g.text(font, "Aucun", dx + 10, ty, Ui.MUTED, false);ty += 11;}
        for (var e : aff.entrySet()) {g.text(font, "✦ " + e.getKey().format(e.getValue(), true) + " " + e.getKey().label, dx + 10, ty, 0xFF000000 | com.mmorpg.item.Affixes.TIER_COLORS[com.mmorpg.item.Affixes.tier(e.getKey(), e.getValue(), def.level())], false);ty += 11;}
        Item stone = ModItems.PIERRE_AMELIORATION.get();
        int haveStone = count(inv, stone);
        long haveGold = ClientData.DATA.gold;
        final int slot = upgradeSlot;
        int by = dy + dh - 22;
        // reforge : choix des statistiques
        java.util.List<com.mmorpg.rpg.Stat> from = new java.util.ArrayList<>();
        for (var st : com.mmorpg.rpg.Stat.values()) if (def.stats().get(st) > 0) from.add(st);
        com.mmorpg.rpg.Stat[] all = com.mmorpg.rpg.Stat.values();
        if (!from.isEmpty()) {
            rfFrom = Math.floorMod(rfFrom, from.size());
            var f = from.get(rfFrom);
            rfTo = Math.floorMod(rfTo, all.length);
            if (all[rfTo] == f) rfTo = Math.floorMod(rfTo + 1, all.length);
            var t = all[rfTo];
            int rcost = 80 + def.level() * 15;
            int half = (dw - 18) / 2;
            button(g, dx + 6, by - 36, half, 14, "De : " + f.label, true, 0xFF4A3A2A, () -> rfFrom++);
            button(g, dx + 12 + half, by - 36, half, 14, "Vers : " + t.label, true, 0xFF4A3A2A, () -> rfTo++);
            var cur = com.mmorpg.item.Affixes.reforge(s);
            if (cur != null) g.text(font, "Reforgé : " + cur[0].label + " → " + cur[1].label, dx + 6, by - 52, 0xFFC7A6FF, false);
            if (cur != null) button(g, dx + dw - 76, by - 52 - 3, 70, 12, "Annuler", true, 0xFF7A3A3A,
                    () -> ClientNet.send(new Payloads.ForgeAction(Payloads.ForgeAction.REFORGE, "", slot, pos)));
            final String spec = f.name() + ">" + t.name();
            button(g, dx + 6, by - 18, dw - 12, 16, "Reforger 40 % · 1 pierre + " + rcost + " or", haveStone >= 1 && haveGold >= rcost, 0xFF5A3A7A,
                    () -> ClientNet.send(new Payloads.ForgeAction(Payloads.ForgeAction.REFORGE, spec, slot, pos)));
        }
        if (def.slot() == com.mmorpg.item.RpgItemDef.Slot.WEAPON && com.mmorpg.item.Affixes.count(def) > 0) {
            int cost = 50 + def.level() * 10;
            button(g, dx + 6, by, dw - 12, 16, "Relancer affixes · 1 pierre + " + cost + " or", haveStone >= 1 && haveGold >= cost, 0xFF1A5A7A,
                    () -> ClientNet.send(new Payloads.ForgeAction(Payloads.ForgeAction.REROLL, "", slot, pos)));
        }
    }

    private void renderRunes(GuiGraphicsExtractor g,Inventory inv,ItemStack tool,int x,int y,int w,int h){
        g.item(tool,x+6,y+6);g.text(font,font.plainSubstrByWidth(tool.getHoverName().getString(),w-32),x+27,y+9,Ui.GOLD,false);
        g.text(font,"Runes d’outil · 5 rangs par rune",x+6,y+28,Ui.TEXT,false);
        int rowHeight=Math.min(39,(h-45)/4);
        for(int i=0;i<com.mmorpg.mine.ToolRunes.IDS.length;i++){
            int rune=i,ry=y+45+i*rowHeight,rank=com.mmorpg.mine.ToolRunes.rank(tool,i);String id=com.mmorpg.mine.ToolRunes.IDS[i];
            g.item(new ItemStack(ModItems.get(id)),x+6,ry);g.text(font,font.plainSubstrByWidth(com.mmorpg.mine.ToolRunes.NAMES[i],w-108),x+26,ry+2,Ui.GOLD,false);
            int cost=com.mmorpg.mine.ToolRunes.cost(tool,i);boolean ok=rank<5&&(i!=1||tool.getItem() instanceof com.mmorpg.mine.MineTools.Pickaxe)&&count(inv,ModItems.get(id))>0&&ClientData.DATA.gold>=cost;
            button(g,x+w-76,ry,70,16,rank==5?"Maximum":cost+" or",ok,Ui.GREEN,()->ClientNet.send(new Payloads.ForgeAction(Payloads.ForgeAction.UPGRADE,"rune:"+id,upgradeSlot,pos)));
            String effect="Rang "+rank+"/5 · "+(i==3?"−":"+")+(rank*(i==0?10:15))+" % "+new String[]{"rendement","rares","vitesse","usure"}[i];Ui.scaledText(g,effect,x+w/2f,ry+20,Math.min(.85f,(w-12f)/font.width(effect)),Ui.MUTED,true);
            if(hovered(x+4,ry,w-8,rowHeight))g.setTooltipForNextFrame(font,Component.literal(com.mmorpg.mine.ToolRunes.EFFECTS[i]+(i==1?" · Pioche uniquement":i==2?" · Houe : zone +1 tous les 2 rangs":"")),mouseX,mouseY);
        }
    }

}
