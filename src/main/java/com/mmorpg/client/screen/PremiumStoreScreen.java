package com.mmorpg.client.screen;
import com.mmorpg.client.ui.*;
import com.mmorpg.client.ClientNet;
import com.mmorpg.network.Payloads;
import net.minecraft.nbt.*;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;
import java.util.*;

public final class PremiumStoreScreen extends MmoScreen {
    @Override protected MenuScreen.Tab navActive() { return MenuScreen.Tab.BOUTIQUE; }

    @Override protected String backdrop() { return "shop_header"; }

 private final CompoundTag data;private final List<CompoundTag> products=new ArrayList<>();private String category="Clés";private int page;private String confirm="";private UUID request=UUID.randomUUID();private boolean busy;
 public PremiumStoreScreen(CompoundTag data){super("Boutique d’Aeloria");this.data=data;var list=data.getListOrEmpty("products");for(int i=0;i<list.size();i++)products.add(list.getCompoundOrEmpty(i));}
 public void previewCategory(String value){category=value;page=0;confirm="";}
 @Override protected int designHeight(){return 350;}
 private void send(String action,String product){var t=new CompoundTag();t.putString("action",action);t.putString("product",product);t.putString("request",request.toString());products.stream().filter(p->p.getStringOr("id","").equals(product)).findFirst().ifPresent(p->t.putLong("price",p.getLongOr("price",0)));ClientNet.send(new Payloads.SocialAction("store",t));busy=true;}
 private static final String[] CATEGORIES={"Clés","Charmes","Runes","Potions","Lucky Blocks","Alchimie","Grades"};
 private static final net.minecraft.world.item.Item[] CAT_ICONS={net.minecraft.world.item.Items.TRIPWIRE_HOOK,net.minecraft.world.item.Items.AMETHYST_SHARD,net.minecraft.world.item.Items.ECHO_SHARD,
         net.minecraft.world.item.Items.POTION,net.minecraft.world.item.Items.GOLD_BLOCK,net.minecraft.world.item.Items.BREWING_STAND,net.minecraft.world.item.Items.GOLDEN_HELMET};

 @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
  if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; }
  Ui.panel(g, left, top, pw, ph);
  Ui.headerBand(g, left, top, pw, 34);
  Ui.title(g, left + pw / 2, top + 7, "BOUTIQUE D'AELORIA", Ui.GOLD_LIGHT);
  g.centeredText(font, Component.literal("Clés, charmes, runes et grades"), left + pw / 2, top + 20, Ui.MUTED);
  long credits = data.getLongOr("credits", 0);
  // credits (violet) et livraisons
  String ct = Ui.gold(credits) + " crédits";
  int cw = font.width(ct) + 26;
  int cx = left + pw - 10 - cw;
  Ui.rounded(g, cx, top + 9, cw, 16, 6, 0xC0281A40);
  Ui.roundedOutline(g, cx, top + 9, cw, 16, 6, 0xFFC8A2FF);
  Ui.diamond(g, cx + 10, top + 17, 4, 0xFFC8A2FF);
  g.text(font, ct, cx + 19, top + 13, 0xFFE4D0FF, false);
  int pend = data.getIntOr("pending", 0);
  String pt = pend + " livraison" + (pend > 1 ? "s" : "");
  int pw2 = font.width(pt) + 26;
  Ui.rounded(g, left + 10, top + 9, pw2, 16, 6, pend > 0 ? 0x60204A2A : 0x80201832);
  Ui.roundedOutline(g, left + 10, top + 9, pw2, 16, 6, pend > 0 ? Ui.GREEN : 0xFF4A4060);
  Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.CHEST), left + 14, top + 11, 11);
  g.text(font, pt, left + 29, top + 13, pend > 0 ? Ui.GREEN : Ui.MUTED, false);
  // categories
  int tx = left + 10, ty = top + 42;
  for (int i = 0; i < CATEGORIES.length; i++) {
   String c = CATEGORIES[i];
   int tw = font.width(c) + 28;
   if (tx + tw > left + pw - 10) break;
   int w = Ui.tabPill(g, tx, ty, c, new net.minecraft.world.item.ItemStack(CAT_ICONS[i]), c.equals(category), mouseX, mouseY);
   final int tx0 = tx;
   click(tx0, ty, w, 16, () -> { category = c; page = 0; confirm = ""; });
   tx += w + 4;
  }
  // produits : grille 2 colonnes
  var found = products.stream().filter(p -> p.getStringOr("category", "").equals(category)).toList();
  int gx = left + 8, gy = top + 64, gw = pw - 16, footer = 58;
  int gh = top + ph - footer - gy;
  int cols = 2, cardW = (gw - 6) / cols, cardH = 46;
  int rowsN = Math.max(1, (gh + 6) / (cardH + 6));
  int per = rowsN * cols;
  page = Math.clamp(page, 0, Math.max(0, (found.size() - 1) / per));
  for (int i = 0; i < per && page * per + i < found.size(); i++) {
   var p = found.get(page * per + i);
   String id = p.getStringOr("id", "");
   int x = gx + (i % cols) * (cardW + 6), y = gy + (i / cols) * (cardH + 6);
   boolean hov = hovered(x, y, cardW, cardH), sel = id.equals(confirm);
   Ui.rounded(g, x, y, cardW, cardH, 7, sel ? 0xD0382550 : hov ? 0xC0241A38 : 0xB01C1430);
   Ui.roundedOutline(g, x, y, cardW, cardH, 7, sel ? Ui.GOLD : hov ? 0xFFA080D0 : 0x887D659D);
   String item = p.getStringOr("item", "");
   var it = item.isEmpty() ? null : com.mmorpg.crafting.ForgeRecipes.resolveItem(item);
   var stack = it == null ? net.minecraft.world.item.ItemStack.EMPTY : new net.minecraft.world.item.ItemStack(it, Math.max(1, p.getIntOr("count", 1)));
   if (!stack.isEmpty()) {
    Ui.rarityBox(g, stack, x + 7, y + 9, 28);
    if (hovered(x + 7, y + 9, 28, 28)) g.setTooltipForNextFrame(font, stack, mx, my);
   } else Ui.emptySlot(g, x + 7, y + 9, 28);
   long price = p.getLongOr("price", 0);
   boolean owned = p.getBooleanOr("owned", false);
   int bw = 86;
   String title = p.getStringOr("label", id) + (p.getIntOr("count", 1) > 1 ? " ×" + p.getIntOr("count", 1) : "");
   g.text(font, Ui.fit(title, cardW - 52 - bw), x + 42, y + 9, Ui.GOLD_LIGHT, false);
   String ben = p.getStringOr("benefits", "Livraison sécurisée dans votre inventaire");
   var lines = font.split(net.minecraft.network.chat.FormattedText.of(ben), cardW - 52 - bw);
   for (int l = 0; l < Math.min(2, lines.size()); l++) g.text(font, lines.get(l), x + 42, y + 21 + l * 10, 0xFF8A7FA0, false);
   String label = owned ? "Acquis" : sel ? "Confirmer" : Ui.gold(price) + " cr.";
   goldButton(g, x + cardW - bw - 8, y + (cardH - 20) / 2, bw, 20, label, !busy && !owned && credits >= price, sel ? 0xFF3A8A4A : Ui.GOLD,
           () -> { if (id.equals(confirm)) send("buy", id); else { confirm = id; request = UUID.randomUUID(); } });
  }
  if (found.isEmpty()) g.centeredText(font, Component.literal("Aucun article dans cette catégorie."), left + pw / 2, gy + 30, Ui.MUTED);
  // pied
  int y = top + ph - footer + 6;
  g.fill(left + 10, y - 4, left + pw - 10, y - 3, Ui.LINE);
  int pages = Math.max(1, (found.size() + per - 1) / per);
  goldButton(g, left + 10, y, 22, 17, "‹", page > 0, 0xFF4A3A6A, () -> page--);
  g.centeredText(font, Component.literal((page + 1) + " / " + pages), left + 49, y + 5, Ui.MUTED);
  goldButton(g, left + 66, y, 22, 17, "›", page + 1 < pages, 0xFF4A3A6A, () -> page++);
  goldButton(g, left + 96, y, 140, 17, "Recevoir mes achats", !busy && pend > 0, 0xFF3A8A4A, () -> send("claim", ""));
  goldButton(g, left + pw - 100, y, 90, 17, "Fermer", true, 0xFF4A3A6A, this::onClose);
  String status = data.getStringOr("status", "");
  if (status.isBlank()) status = data.getBooleanOr("payments", false) ? "Les crédits s'achètent sur le site officiel." : "Site en préparation · achats en argent réel désactivés";
  g.centeredText(font, Component.literal(Ui.fit(status, pw - 24)), left + pw / 2, top + ph - 30, Ui.GOLD);
  g.centeredText(font, Component.literal(Ui.fit("Les crédits sont distincts de l'or. Cliquez deux fois pour confirmer un achat.", pw - 24)), left + pw / 2, top + ph - 18, Ui.MUTED);
 }
}
