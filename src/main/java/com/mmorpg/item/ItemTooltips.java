package com.mmorpg.item;

import com.mmorpg.rpg.ClientView;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.Rarity;
import com.mmorpg.rpg.Stat;
import com.mmorpg.rpg.StatBlock;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.item.ItemStack;

import java.util.function.Consumer;

/** Construction des infobulles RPG (rarete, prerequis, statistiques, bonus de set). */
public final class ItemTooltips {
    private static final int GOLD = 0xE8C060;
    private static final int GREY = 0x9A9488;
    private static final int RED = 0xFF5555;
    private static final int GREEN = 0x66E066;

    private ItemTooltips() {
    }

    public static MutableComponent rarityLine(Rarity rarity, String kind) {
        return Component.literal("◆ " + rarity.label + " ").withColor(rarity.rgb())
                .append(Component.literal("— " + kind).withColor(GREY));
    }

    /** Ligne de statistique structuree (valeur coloree, libelle) pour l'infobulle custom comme pour les lignes classiques. */
    /** Objet dont l'infobulle custom est une carte structuree. */
    public interface HasCard {
        Card tooltipCard(ItemStack stack);
    }

    public record Row(String value, int color, String label) {
    }

    /** Contenu structure d'un equipement : source unique des infobulles (carte du mod et lignes de texte classiques). */
    public static final class Card {
        public Rarity rarity;
        public String kind;
        public final java.util.List<Component> pvp = new java.util.ArrayList<>();
        public PlayerClass playerClass = PlayerClass.NONE;
        public boolean classOk;
        public int level;
        public boolean levelOk;
        public int upgrade;
        public int upgradePct;
        public final java.util.List<Row> stats = new java.util.ArrayList<>();
        public final java.util.List<Row> affixes = new java.util.ArrayList<>();
        public String reforge;
        public boolean bossLock;
        public String creator;
        public String setName;
        public int setCount;
        public String set2;
        public String set4;
        public String lore;
        public final java.util.List<Component> extras = new java.util.ArrayList<>();

        /** Lignes de texte classiques (info-bulles hors rendu du mod). */
        public void lines(Consumer<Component> out) {
            out.accept(rarityLine(rarity, kind));
            pvp.forEach(out);
            if (playerClass != PlayerClass.NONE) {
                out.accept(Component.literal("Classe : ").withColor(GREY)
                        .append(Component.literal(playerClass.label).withColor(classOk ? playerClass.color & 0xFFFFFF : RED)));
            } else {
                out.accept(Component.literal("Classe : ").withColor(GREY).append(Component.literal("Toutes").withColor(GREEN)));
            }
            out.accept(Component.literal("Niveau requis : ").withColor(GREY)
                    .append(Component.literal(String.valueOf(level)).withColor(levelOk ? GREEN : RED)));
            if (upgrade > 0) {
                out.accept(Component.literal("Amélioration : +" + upgrade + " (+" + upgradePct + " % de stats)").withColor(0xFFD040));
            }
            out.accept(Component.literal(" "));
            for (Row r : stats) {
                out.accept(Component.literal("  " + r.value() + " ").withColor(r.color()).append(Component.literal(r.label()).withColor(0xD8D0C0)));
            }
            for (Row r : affixes) {
                out.accept(Component.literal("  ✦ " + r.value() + " ").withColor(r.color()).append(Component.literal(r.label()).withColor(r.color())));
            }
            if (reforge != null) out.accept(Component.literal("  ⟳ " + reforge).withColor(0xC7A6FF));
            if (bossLock) out.accept(Component.literal("  ☠ Lié à un boss : trophée requis à la Forge").withColor(0xFF9C2A));
            if (creator != null) out.accept(Component.literal("  Forgé par " + creator).withColor(0x9A9488).withStyle(s -> s.withItalic(true)));
            if (setName != null) {
                out.accept(Component.literal(" "));
                out.accept(Component.literal("Set « " + setName + " » (" + setCount + "/4)").withColor(GOLD));
                out.accept(Component.literal("  (2) " + set2).withColor(setCount >= 2 ? GREEN : GREY));
                out.accept(Component.literal("  (4) " + set4).withColor(setCount >= 4 ? GREEN : GREY));
            }
            if (lore != null && !lore.isEmpty()) {
                out.accept(Component.literal(" "));
                out.accept(Component.literal("« " + lore + " »").withColor(0x8A8070).withStyle(s -> s.withItalic(true)));
            }
            extras.forEach(out);
        }
    }

    public static Card card(ItemStack stack, RpgItemDef def, String kind) {
        Card c = new Card();
        c.rarity = def.rarity();
        c.kind = kind;
        if (def.id().startsWith("pvp_")) {
            c.pvp.add(Component.literal("ÉQUIPEMENT D’ARÈNE · Exclusivité PvP").withColor(0xEF6F91));
            c.pvp.add(Component.literal(def.slot() == RpgItemDef.Slot.WEAPON ? "Joueurs : +12 % dégâts · Monstres : −15 % dégâts" : "Par pièce : +3 % dégâts / −5 % dégâts subis en PvP").withColor(0x85C7FF));
            if (def.slot() != RpgItemDef.Slot.WEAPON) c.pvp.add(Component.literal("PvE : −2,5 % dégâts / +2,5 % dégâts subis par pièce").withColor(0xCF9A85));
        }
        c.playerClass = def.playerClass();
        c.classOk = def.playerClass() == ClientView.playerClass;
        c.level = def.level();
        c.levelOk = ClientView.level >= def.level();
        int up = RpgEquipment.upgrade(stack);
        if (up > 0) {
            c.upgrade = up;
            c.upgradePct = (int) Math.round(up * RpgEquipment.UPGRADE_BONUS * 100);
        }
        double mult = RpgEquipment.upgradeMult(stack);
        for (Stat s : Stat.values()) {
            double v = def.stats().get(s);
            if (v == 0) continue;
            double shown = s.kind == Stat.Kind.FLAT || s.kind == Stat.Kind.PRIMARY ? Math.round(v * mult) : v * mult;
            c.stats.add(new Row(s.format(shown, true), s.color & 0xFFFFFF, s.label));
        }
        for (var e : Affixes.affixes(stack).entrySet()) {
            int ti = Affixes.tier(e.getKey(), e.getValue(), def.level());
            c.affixes.add(new Row(e.getKey().format(e.getValue(), true), Affixes.TIER_COLORS[ti], e.getKey().label));
        }
        Stat[] rf = Affixes.reforge(stack);
        if (rf != null) c.reforge = "Reforgé : " + rf[0].label + " → " + rf[1].label + " (" + Math.round(Affixes.REFORGE_SHARE * 100) + " %)";
        c.bossLock = def.slot() == RpgItemDef.Slot.WEAPON && def.rarity().ordinal() >= Rarity.LEGENDAIRE.ordinal();
        c.creator = Affixes.creator(stack);
        if (def.setId() != null) {
            ItemDefs.ArmorSet set = ItemDefs.SETS.get(def.setId());
            if (set != null) {
                c.setName = set.name();
                c.setCount = ClientView.setPieceCounter.applyAsInt(set.id());
                StringBuilder sb = new StringBuilder();
                for (Stat s : Stat.values()) {
                    double v = set.bonus2().get(s);
                    if (v != 0) {
                        if (!sb.isEmpty()) sb.append(", ");
                        sb.append(s.format(v, true)).append(' ').append(s.label);
                    }
                }
                c.set2 = sb.toString();
                c.set4 = set.bonus4Text();
            }
        }
        c.lore = def.lore();
        return c;
    }

    public static void equipment(ItemStack stack, RpgItemDef def, String kind, Consumer<Component> out) {
        card(stack, def, kind).lines(out);
    }

    public static void statLines(StatBlock stats, double mult, Consumer<Component> out) {
        for (Stat s : Stat.values()) {
            double v = stats.get(s);
            if (v == 0) continue;
            double shown = s.kind == Stat.Kind.FLAT || s.kind == Stat.Kind.PRIMARY ? Math.round(v * mult) : v * mult;
            out.accept(Component.literal("  " + s.format(shown, true) + " ").withColor(s.color & 0xFFFFFF)
                    .append(Component.literal(s.label).withColor(0xD8D0C0)));
        }
    }

    public static void simple(Rarity rarity, String kind, String lore, Consumer<Component> out) {
        out.accept(rarityLine(rarity, kind));
        if (lore != null && !lore.isEmpty()) {
            for (String line : lore.split("\n")) {
                out.accept(Component.literal(line).withColor(0xB0A890));
            }
        }
    }
}
