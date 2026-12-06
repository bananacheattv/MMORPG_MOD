package com.mmorpg.cosmetic;

import com.mmorpg.item.ItemDefs.WeaponKind;
import com.mmorpg.item.RpgWeaponItem;
import net.minecraft.world.item.ItemStack;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;

/**
 * Apparences d'arme (cosmetiques de la categorie Armes) : chaque apparence s'applique a une famille d'armes.
 * Le modele 3D est celui de l'objet "skin_&lt;id&gt;" (assets/mmorpg/models/item, genere par
 * art/refonte_3d/outils/construire_skins_armes.py) ; seules l'image en main et la vue a la premiere personne changent.
 */
public final class WeaponSkins {
    private static final Map<Cosmetic, Set<WeaponKind>> KINDS = Map.ofEntries(
            Map.entry(Cosmetic.LAME_BRAISE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.BATON_GIVRE, EnumSet.of(WeaponKind.STAFF)),
            Map.entry(Cosmetic.MARTEAU_SOLAIRE, EnumSet.of(WeaponKind.HAMMER)),
            Map.entry(Cosmetic.FAUX_INFERNALE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE, WeaponKind.STAFF, WeaponKind.HAMMER)),
            Map.entry(Cosmetic.LAME_DEVOREUSE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.HACHE_DEVOREUSE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.MARTEAU_DEVOREUR, EnumSet.of(WeaponKind.HAMMER)),
            Map.entry(Cosmetic.FAUX_DEVOREUSE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE, WeaponKind.STAFF, WeaponKind.HAMMER)),
            Map.entry(Cosmetic.LANCE_DEVOREUSE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.BATON_DEVOREUR, EnumSet.of(WeaponKind.STAFF)),
            Map.entry(Cosmetic.LAME_DES_COEURS, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.HACHE_DES_COEURS, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.MARTEAU_DES_COEURS, EnumSet.of(WeaponKind.HAMMER)),
            Map.entry(Cosmetic.LANCE_DES_COEURS, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)),
            Map.entry(Cosmetic.BATON_DES_COEURS, EnumSet.of(WeaponKind.STAFF)),
            Map.entry(Cosmetic.LAME_BIFIDE, EnumSet.of(WeaponKind.SWORD, WeaponKind.AXE)));

    private WeaponSkins() {
    }

    /** Familles d'armes que couvre l'apparence (vide si ce n'est pas une apparence d'arme). */
    public static Set<WeaponKind> kinds(Cosmetic c) {
        return KINDS.getOrDefault(c, Set.of());
    }

    /** Vrai si l'apparence remplace le modele de cette arme. */
    public static boolean appliesTo(Cosmetic c, ItemStack stack) {
        return c != null && !stack.isEmpty() && stack.getItem() instanceof RpgWeaponItem w && kinds(c).contains(w.kind());
    }

    public static String itemId(Cosmetic c) {
        return "skin_" + c.id;
    }

    /** Familles couvertes, en clair (fiche du cosmetique). */
    public static String label(Cosmetic c) {
        var k = kinds(c);
        if (k.size() > 3) return "Toutes les armes sauf les arcs";
        if (k.contains(WeaponKind.SWORD)) return "Épées et haches";
        if (k.contains(WeaponKind.STAFF)) return "Bâtons";
        if (k.contains(WeaponKind.HAMMER)) return "Marteaux";
        return "";
    }
}
