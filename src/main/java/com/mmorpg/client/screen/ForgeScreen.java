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
    private int upgradeSlot = -1;
    /** Utiliser le trefle du palier (reussite garantie) lors de la prochaine amelioration. */
    private static boolean useClover = true;

    /** Ouverture animee : jouee a chaque ouverture de la forge (un clic la passe). */
    private com.mmorpg.client.ui.ForgeCinematic.Intro intro;
    private com.mmorpg.client.ui.ForgeCinematic.Craft craft;
    private int[] craftButton;
    /** Commande de fabrication envoyee au serveur a l'explosion de l'animation (ou a la fermeture). */
    private Payloads.ForgeAction pendingCraft;

    public ForgeScreen(BlockPos pos) {
        super("Forge Arcanique");
        this.pos = pos;
        intro = new com.mmorpg.client.ui.ForgeCinematic.Intro();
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
        if (craft != null) craftButton = craft.render(g, font, 0, 0, width, height, a, mx, my);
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
        if (tab < ForgeRecipes.Category.values().length && x >= left + SET_LIST_W + 12) return true;
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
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
            renderArcTab(g, inv, cats[tab]);
        } else {
            renderUpgrade(g, inv);
        }
    }

    // ================================================================== onglets de fabrication (losanges en arc)

    private static final int SET_LIST_W = 164;
    /** Groupe choisi et objet choisi, par onglet. */
    private static final String[] selectedGroup = new String[8];
    private static final int[] selectedPiece = {-1, 1, -1, -1, -1, -1, -1, -1};
    private static final String[] PIECE_LABELS = {"Casque", "Plastron", "Jambières", "Bottes"};
    private static final PlayerClass[] WEAPON_CLASSES = {PlayerClass.GUERRIER, PlayerClass.MAGE, PlayerClass.ARCHER, PlayerClass.TANK};

    /** Identifiant de panoplie d'une recette d'armure (resultat « set_piece »). */
    private static String setOf(ForgeRecipes.Recipe r) {
        for (String piece : com.mmorpg.item.ItemDefs.PIECES) {
            if (r.result().endsWith("_" + piece)) return r.result().substring(0, r.result().length() - piece.length() - 1);
        }
        return r.result();
    }

    private static String setName(String setId) {
        var set = com.mmorpg.item.ItemDefs.SETS.get(setId);
        return set != null ? set.name() : setId;
    }

    private static ForgeRecipes.Recipe first(ForgeRecipes.Recipe[] pieces) {
        return java.util.Arrays.stream(pieces).filter(java.util.Objects::nonNull).findFirst().orElseThrow();
    }

    private static Rarity bestRarity(ForgeRecipes.Recipe[] pieces) {
        Rarity best = null;
        for (ForgeRecipes.Recipe r : pieces) if (r != null && (best == null || rarityOf(r.resultItem()).ordinal() > best.ordinal())) best = rarityOf(r.resultItem());
        return best;
    }

    private static String levels(ForgeRecipes.Recipe[] pieces) {
        int lo = Integer.MAX_VALUE, hi = 0;
        for (ForgeRecipes.Recipe r : pieces) if (r != null) { lo = Math.min(lo, r.level()); hi = Math.max(hi, r.level()); }
        return lo == hi ? String.valueOf(lo) : lo + " – " + hi;
    }

    /**
     * Onglets de fabrication : groupes a gauche (panoplies, paliers d'armes avec une arme par classe, ou lots de quatre
     * recettes) ; au centre, les objets du groupe en arc (losanges) avec leurs prerequis juste dessous ; en bas, Forger.
     */
    private void renderArcTab(GuiGraphicsExtractor g, Inventory inv, ForgeRecipes.Category cat) {
        final int t = tab;
        boolean armor = cat == ForgeRecipes.Category.ARMURES, weapons = cat == ForgeRecipes.Category.ARMES;
        int x0 = left + 8, listTop = top + 70, lw = SET_LIST_W;
        PlayerClass cls = ClientData.DATA.playerClass;
        if (!armor) search.setWidth(lw);
        else {
            search.setWidth(lw - 58);
            button(g, x0 + lw - 54, top + 51, 54, 16, classOnly ? "Ma classe" : "Toutes", true, classOnly ? 0xFF3A5A2A : 0xFF3B3350, () -> classOnly = !classOnly);
        }
        String q = search.getValue().toLowerCase(Locale.ROOT).strip();
        java.util.function.Predicate<ForgeRecipes.Recipe> matches = r -> q.isEmpty()
                || new ItemStack(r.resultItem()).getHoverName().getString().toLowerCase(Locale.ROOT).contains(q);
        java.util.Map<String, ForgeRecipes.Recipe[]> groups = new java.util.LinkedHashMap<>();
        List<ForgeRecipes.Recipe> recipes = new ArrayList<>(ForgeRecipes.byCategory(cat));
        recipes.sort(java.util.Comparator.<ForgeRecipes.Recipe>comparingInt(r -> r.id().equals("pioche_debutant") ? 0 : r.id().equals("houe_debutant") ? 1 : 2)
                .thenComparingInt(ForgeRecipes.Recipe::level).thenComparing(ForgeRecipes.Recipe::id));
        if (weapons) {
            for (ForgeRecipes.Recipe r : recipes) {
                int slot = java.util.Arrays.asList(WEAPON_CLASSES).indexOf(r.playerClass());
                if (slot >= 0) groups.computeIfAbsent(String.valueOf(r.level()), k -> new ForgeRecipes.Recipe[4])[slot] = r;
            }
            if (!q.isEmpty()) groups.values().removeIf(v -> java.util.Arrays.stream(v).noneMatch(r -> r != null && matches.test(r)));
        } else if (armor) {
            for (ForgeRecipes.Recipe r : recipes) {
                if (classOnly && r.playerClass() != PlayerClass.NONE && r.playerClass() != cls) continue;
                String id = setOf(r);
                ForgeRecipes.Recipe[] pieces = groups.computeIfAbsent(id, k -> new ForgeRecipes.Recipe[4]);
                for (int i = 0; i < 4; i++) if (r.result().equals(id + "_" + com.mmorpg.item.ItemDefs.PIECES[i])) pieces[i] = r;
            }
            if (!q.isEmpty()) groups.entrySet().removeIf(e -> !setName(e.getKey()).toLowerCase(Locale.ROOT).contains(q)
                    && java.util.Arrays.stream(e.getValue()).noneMatch(r -> r != null && matches.test(r)));
        } else {
            List<ForgeRecipes.Recipe> list = recipes.stream().filter(matches).toList();
            for (int i = 0; i < list.size(); i++) groups.computeIfAbsent("lot" + i / 4, k -> new ForgeRecipes.Recipe[4])[i % 4] = list.get(i);
        }
        List<String> ids = new ArrayList<>(groups.keySet());
        if (selectedRecipe != null) {             // recette demandee (quete, vitrine) : ouvrir son groupe et la choisir
            for (var e : groups.entrySet()) for (int i = 0; i < 4; i++) if (e.getValue()[i] != null && e.getValue()[i].id().equals(selectedRecipe)) {
                selectedGroup[t] = e.getKey();
                selectedPiece[t] = i;
                scroll = Math.max(0, ids.indexOf(e.getKey()) - 2);
            }
            selectedRecipe = null;
        }
        int rowH = 42, visible = (top + ph - 10 - listTop) / rowH;
        scroll = Math.min(scroll, Math.max(0, ids.size() - visible));
        if (selectedGroup[t] == null || !groups.containsKey(selectedGroup[t])) {
            selectedGroup[t] = ids.isEmpty() ? null : ids.get(0);
            if (!armor) selectedPiece[t] = -1;
        }
        int own = java.util.Arrays.asList(WEAPON_CLASSES).indexOf(cls);
        for (int i = 0; i < Math.min(visible, ids.size() - scroll); i++) {
            String id = ids.get(i + scroll);
            ForgeRecipes.Recipe[] pieces = groups.get(id);
            ForgeRecipes.Recipe any = pieces[1] != null ? pieces[1] : first(pieces);
            int ry = listTop + i * rowH;
            Rarity rar = armor || weapons ? rarityOf(any.resultItem()) : bestRarity(pieces);
            boolean sel = id.equals(selectedGroup[t]);
            Ui.frame(g, x0, ry, lw, rowH - 2, rar.color, sel || hovered(x0, ry, lw, rowH - 2));
            // les quatre objets du groupe dans la case (2 x 2)
            int box = 38;
            g.fillGradient(x0 + 2, ry + 2, x0 + 2 + box, ry + 2 + box, 0xFF5E587A, 0xFF3C3756);
            Ui.border(g, x0 + 2, ry + 2, box, box, Ui.alpha(rar.color, .7f));
            for (int k = 0; k < 4; k++) {
                if (pieces[k] == null) continue;
                int ix = x0 + 4 + (k % 2) * 18, iy = ry + 4 + (k / 2) * 18;
                g.item(new ItemStack(pieces[k].resultItem()), ix + 1, iy + 1);
                if (Ui.in(mouseX, mouseY, ix, iy, 17, 17)) g.setTooltipForNextFrame(font, new ItemStack(pieces[k].resultItem()), mouseX, mouseY);
            }
            int tx = x0 + box + 7;
            String title = armor ? setName(id) : weapons ? rar.label : new ItemStack(first(pieces).resultItem()).getHoverName().getString();
            int n = (int) java.util.Arrays.stream(pieces).filter(java.util.Objects::nonNull).count();
            if (!armor && !weapons && n > 1) title = font.plainSubstrByWidth(title, lw - box - 30) + " +" + (n - 1);
            g.text(font, font.plainSubstrByWidth(title, lw - box - 12), tx, ry + 8, rar.color, false);
            int ready = 0;
            for (ForgeRecipes.Recipe p : pieces) if (p != null && canCraft(inv, p)) ready++;
            Ui.scaledText(g, "Niv. " + levels(pieces) + (ready > 0 ? "  ·  " + ready + " prête" + (ready > 1 ? "s" : "") : ""), tx, ry + 21, .75f,
                    ClientData.DATA.level >= any.level() ? (ready > 0 ? Ui.GREEN : Ui.MUTED) : Ui.RED, false);
            click(x0, ry, lw, rowH - 2, () -> {
                if (!id.equals(selectedGroup[t]) && !armor) selectedPiece[t] = -1;
                selectedGroup[t] = id;
            });
        }
        if (ids.isEmpty()) g.text(font, "Aucune recette.", x0 + 4, listTop + 4, Ui.MUTED, false);
        if (ids.size() > visible) {
            int track = visible * rowH - 2, thumb = Math.max(14, track * visible / ids.size());
            int off = (track - thumb) * scroll / Math.max(1, ids.size() - visible);
            g.fill(x0 + lw + 2, listTop + off, x0 + lw + 4, listTop + off + thumb, Ui.GOLD);
        }

        // ---- centre : les objets en arc
        int mx0 = x0 + lw + 10, mw = left + pw - 8 - mx0, my0 = top + 46, mh = top + ph - 8 - my0;
        Ui.inset(g, mx0, my0, mw, mh);
        if (selectedGroup[t] == null) return;
        ForgeRecipes.Recipe[] pieces = groups.get(selectedGroup[t]);
        Rarity groupRarity = bestRarity(pieces);
        var set = armor ? com.mmorpg.item.ItemDefs.SETS.get(selectedGroup[t]) : null;
        int setColor = set != null ? set.rarity().color : groupRarity.color;
        String heading = armor ? setName(selectedGroup[t]).toUpperCase(Locale.ROOT)
                : weapons ? "ARMES DE NIVEAU " + selectedGroup[t] : cat.label.toUpperCase(Locale.ROOT) + " · NIV. " + levels(pieces);
        Ui.scaledText(g, font.plainSubstrByWidth(heading, Math.round((mw - 12) / 1.3f)), mx0 + mw / 2f, my0 + 6, 1.3f, setColor, true);
        String sub = weapons ? groupRarity.label + " · Une arme par classe"
                : set != null ? set.rarity().label + " · Niveau " + set.level() + (set.bonus4Text() != null && !set.bonus4Text().isBlank() ? " · 4 pièces : " + set.bonus4Text() : "")
                : armor ? "" : "Choisis un objet, puis Forger";
        Ui.scaledText(g, font.plainSubstrByWidth(sub, Math.round((mw - 12) / .75f)), mx0 + mw / 2f, my0 + 20, .75f, Ui.MUTED, true);
        if (selectedPiece[t] < 0 || pieces[selectedPiece[t]] == null) {
            selectedPiece[t] = weapons && own >= 0 && pieces[own] != null ? own : -1;
            for (int i = 0; i < 4 && selectedPiece[t] < 0; i++) if (pieces[i] != null) selectedPiece[t] = i;
        }
        float colW = mw / 4f;
        int perRow = Math.max(1, Math.min(4, (int) ((colW - 4) / 22)));
        // mise en page verticale : le bloc des prerequis remonte sous les losanges et ne touche jamais le bouton Forger
        int by = my0 + mh - 24, maxRows = 0;
        for (ForgeRecipes.Recipe r : pieces) if (r != null) maxRows = Math.max(maxRows, (r.ingredients().size() + perRow - 1) / perRow);
        int blockH = maxRows * 26 + 10;
        int labelLimit = by - 6 - blockH - 12;
        int depth = 14;
        float f = Math.clamp((labelLimit - 3 - (my0 + 30) - depth) / 66f, .45f, 1f);
        if (f < .6f) {
            depth = 6;
            f = Math.clamp((labelLimit - 3 - (my0 + 30) - depth) / 66f, .45f, 1f);
        }
        int arcTop = Math.min(my0 + 74, Math.round(labelLimit - 3 - depth - 32 * f));
        int labelY = arcTop + depth + Math.round(32 * f) + 4;
        int py = labelY + 12;
        // arc decoratif qui relie les objets
        for (int k = 0; k <= 60; k++) {
            float u = k / 60f, px = mx0 + colW / 2 + u * colW * 3, d = (u - .5f) * 2;
            g.fill(Math.round(px), Math.round(arcTop + depth * d * d), Math.round(px) + 1, Math.round(arcTop + depth * d * d) + 1, Ui.alpha(setColor, k % 3 == 0 ? .55f : .2f));
        }
        for (int i = 0; i < 4; i++) {
            ForgeRecipes.Recipe r = pieces[i];
            if (r == null) continue;
            float d = (i - 1.5f) / 1.5f;
            int cx = Math.round(mx0 + colW * (i + .5f)), cy = Math.round(arcTop + depth * d * d);
            int hit = Math.round(28 * f);
            boolean sel = i == selectedPiece[t], over = Ui.in(mouseX, mouseY, cx - hit, cy - hit, hit * 2, hit * 2);
            int half = Math.round((sel ? 32 : 27) * f);
            Rarity rar = rarityOf(r.resultItem());
            if (sel) for (int k = 4; k >= 1; k--) Ui.diamond(g, cx, cy, half + 2 + k * 2, Ui.withAlpha(rar.color & 0xFFFFFF, 22));
            Ui.diamond(g, cx, cy, half + 2, sel ? rar.color : over ? 0xFFD8D0E8 : 0xFF8A8298);
            Ui.diamond(g, cx, cy, half, 0xFF16121E);
            Ui.diamond(g, cx, cy, half - 4, 0xFF221B2E);
            ItemStack stack = new ItemStack(r.resultItem(), r.count());
            float k = (sel ? 2f : 1.65f) * f;
            g.pose().pushMatrix();
            g.pose().translate(cx - 8 * k, cy - 8 * k);
            g.pose().scale(k, k);
            g.item(stack, 0, 0);
            if (r.count() > 1) g.itemDecorations(font, stack, 0, 0);
            g.pose().popMatrix();
            final int piece = i;
            click(cx - hit, cy - hit, hit * 2, hit * 2, () -> selectedPiece[t] = piece);
            if (over) g.setTooltipForNextFrame(font, stack, mouseX, mouseY);
            // nom puis prerequis juste dessous
            String label = armor ? PIECE_LABELS[i] : weapons ? WEAPON_CLASSES[i].label : stack.getHoverName().getString();
            int labelColor = sel ? rar.color : weapons && i == own ? Ui.GOLD : Ui.TEXT;
            Ui.scaledText(g, font.plainSubstrByWidth(label, Math.round((colW - 4) / .85f)), cx, labelY, .85f, labelColor, true);
            int nIng = r.ingredients().size();
            for (int n = 0; n < nIng; n++) {
                ForgeRecipes.Ingredient ing = r.ingredients().get(n);
                ItemStack need = new ItemStack(ing.resolve());
                int have = count(inv, ing.resolve());
                int inRow = Math.min(perRow, nIng - (n / perRow) * perRow);
                int ix = Math.round(cx - inRow * 22 / 2f) + (n % perRow) * 22 + 3, iy = py + (n / perRow) * 26;
                g.fill(ix - 2, iy - 2, ix + 18, iy + 18, 0x60000000);
                g.item(need, ix, iy);
                Ui.scaledText(g, have + "/" + ing.count(), ix + 8, iy + 19, .6f, have >= ing.count() ? Ui.GREEN : Ui.RED, true);
                if (Ui.in(mouseX, mouseY, ix, iy, 16, 16)) g.setTooltipForNextFrame(font, need, mouseX, mouseY);
            }
            // or et conditions sur une seule ligne
            int gy = py + ((nIng + perRow - 1) / perRow) * 26 + 1;
            boolean lvlOk = ClientData.DATA.level >= r.level(), unlocked = com.mmorpg.crafting.ForgeProgression.unlocked(ClientData.DATA, r);
            String req = (r.gold() > 0 ? r.gold() + " or" : "") + (!lvlOk ? (r.gold() > 0 ? " · " : "") + "Niv. " + r.level()
                    : !unlocked ? (r.gold() > 0 ? " · " : "") + "Parchemin" : "");
            if (!req.isEmpty()) {
                boolean okAll = lvlOk && unlocked && ClientData.DATA.gold >= r.gold();
                Ui.scaledText(g, font.plainSubstrByWidth(req, Math.round((colW - 4) / .75f)), cx, gy, .75f, okAll ? 0xFFFFD040 : Ui.RED, true);
            }
        }
        // ---- bas : Forger l'objet choisi
        ForgeRecipes.Recipe cur = pieces[selectedPiece[t]];
        if (cur == null) return;
        boolean stackable = !armor && !weapons;
        int bw = Math.min(200, mw - 80) - (stackable ? 36 : 0), bx = mx0 + (mw - bw - (stackable ? 36 : 0)) / 2;
        boolean ok = canCraft(inv, cur);
        button(g, bx - 26, by, 20, 18, "<", true, 0xFF3B3350, () -> stepPiece(pieces, t, -1));
        button(g, bx, by, bw, 18, font.plainSubstrByWidth("Forger : " + new ItemStack(cur.resultItem()).getHoverName().getString(), bw - 8), ok, 0xFFD0602A, () -> startCraft(cur, 1));
        if (stackable) button(g, bx + bw + 4, by, 32, 18, "x5", ok, 0xFF2A5A4A, () -> startCraft(cur, 5));
        button(g, bx + bw + (stackable ? 42 : 6), by, 20, 18, ">", true, 0xFF3B3350, () -> stepPiece(pieces, t, 1));
    }

    private static void stepPiece(ForgeRecipes.Recipe[] pieces, int t, int d) {
        for (int n = 1; n <= 4; n++) {
            int i = Math.floorMod(selectedPiece[t] + d * n, 4);
            if (pieces[i] != null) {
                selectedPiece[t] = i;
                return;
            }
        }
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
