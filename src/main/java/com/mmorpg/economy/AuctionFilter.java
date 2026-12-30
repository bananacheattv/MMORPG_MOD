package com.mmorpg.economy;

import com.mmorpg.item.RpgConsumableItem;
import com.mmorpg.item.RpgEquipment;
import com.mmorpg.item.RpgItemDef;
import com.mmorpg.item.RpgMaterialItem;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.Rarity;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ProjectileWeaponItem;

/**
 * Filtres de l'hotel des ventes (communs client et serveur) : categorie, rarete minimale, tri et « utilisable par moi ».
 * Ils voyagent dans le champ {@code amount} de l'action de parcours (0 = tout, plus recentes : ancien comportement).
 */
public final class AuctionFilter {
    public enum Category {
        TOUT("Tout"), ARMES("Armes"), ARMURES("Armures"), CONSOMMABLES("Consommables"), MATERIAUX("Matériaux"), DIVERS("Divers");
        public final String label;

        Category(String label) {
            this.label = label;
        }
    }

    public static final String[] SORTS = {"Plus récentes", "Prix croissant", "Prix décroissant", "Fin proche"};

    public record Filter(int category, int sort, int minRarity, boolean usable) {
        public static final Filter ALL = new Filter(0, 0, 0, false);

        public long encode() {
            return category + 8L * sort + 64L * minRarity + (usable ? 1024L : 0L);
        }

        public static Filter decode(long v) {
            if (v < 0) v = 0;
            int c = (int) (v % 8), s = (int) ((v / 8) % 8), r = (int) ((v / 64) % 16);
            return new Filter(Math.min(c, Category.values().length - 1), Math.min(s, SORTS.length - 1), Math.min(r, Rarity.values().length), (v & 1024L) != 0);
        }

        public Filter withCategory(int c) { return new Filter(c, sort, minRarity, usable); }
        public Filter withSort(int s) { return new Filter(category, s, minRarity, usable); }
        public Filter withRarity(int r) { return new Filter(category, sort, r, usable); }
        public Filter withUsable(boolean u) { return new Filter(category, sort, minRarity, u); }
    }

    private AuctionFilter() {
    }

    public static Category category(ItemStack stack) {
        if (stack.isEmpty()) return Category.DIVERS;
        var item = stack.getItem();
        if (item instanceof RpgEquipment eq) return eq.rpgDef().slot() == RpgItemDef.Slot.WEAPON ? Category.ARMES : Category.ARMURES;
        if (item instanceof RpgConsumableItem) return Category.CONSOMMABLES;
        if (item instanceof RpgMaterialItem) return Category.MATERIAUX;
        if (stack.has(DataComponents.WEAPON) || item instanceof ProjectileWeaponItem) return Category.ARMES;
        var eq = stack.get(DataComponents.EQUIPPABLE);
        if (eq != null && eq.slot().getType() == EquipmentSlot.Type.HUMANOID_ARMOR) return Category.ARMURES;
        if (stack.has(DataComponents.FOOD) || stack.has(DataComponents.CONSUMABLE)) return Category.CONSOMMABLES;
        return Category.DIVERS;
    }

    public static Rarity rarity(ItemStack stack) {
        var item = stack.getItem();
        if (item instanceof RpgEquipment eq) return eq.rpgDef().rarity();
        if (item instanceof RpgMaterialItem m) return m.rarity();
        return switch (stack.getRarity()) {
            case UNCOMMON -> Rarity.PEU_COMMUN;
            case RARE -> Rarity.RARE;
            case EPIC -> Rarity.EPIQUE;
            default -> Rarity.COMMUN;
        };
    }

    /** Niveau requis (0 si aucun). */
    public static int level(ItemStack stack) {
        return stack.getItem() instanceof RpgEquipment eq ? eq.rpgDef().level() : 0;
    }

    public static PlayerClass playerClass(ItemStack stack) {
        return stack.getItem() instanceof RpgEquipment eq ? eq.rpgDef().playerClass() : PlayerClass.NONE;
    }

    public static boolean usableBy(ItemStack stack, PlayerClass cls, int level) {
        return !(stack.getItem() instanceof RpgEquipment eq) || eq.rpgDef().usableBy(cls, level);
    }

    public static boolean matches(Filter f, ItemStack stack, PlayerClass cls, int level) {
        if (f.category() != 0 && category(stack).ordinal() != f.category()) return false;
        if (f.minRarity() > 0 && rarity(stack).ordinal() < f.minRarity() - 1) return false;
        return !f.usable() || usableBy(stack, cls, level);
    }
}
